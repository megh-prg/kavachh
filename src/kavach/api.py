"""HTTP API. Run: uvicorn kavach.api:app --reload

If PUBLIC_URL (or Render's RENDER_EXTERNAL_URL) and TELEGRAM_BOT_TOKEN are set, the
Telegram bot runs inside this app in webhook mode: Telegram POSTs updates to /telegram.
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import re
from contextlib import asynccontextmanager
from functools import lru_cache
from typing import Literal
from urllib.parse import urlencode

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field

from . import __version__
from .checker import Checker
from .config import load_settings
from .explainer import CachedExplainer
from .explainer_groq import GroqExplainer
from .models import CheckResult, Lang
from .ratelimit import RateLimiter, limit
from .regions import listing as region_listing
from .replies import format_reply, help_links, if_responded
from .scam_guide import guide_ids_for
from .speech import MAX_AUDIO_BYTES, Transcriber, TranscriptionError
from .store import Source, Store, build_store
from .vision import MAX_IMAGE_BYTES, ImageReader, ImageReadError
from .web import router as web_router

log = logging.getLogger("kavach.api")


@lru_cache
def get_checker() -> Checker:
    return Checker.from_settings()


@lru_cache
def get_transcriber() -> Transcriber | None:
    settings = load_settings()
    if not settings.groq_api_key:
        return None
    return Transcriber(settings.groq_api_key, settings.whisper_model)


@lru_cache
def get_image_reader() -> ImageReader | None:
    settings = load_settings()
    if not settings.groq_api_key:
        return None
    return ImageReader(settings.groq_api_key, settings.vision_model)


@lru_cache
def get_store() -> Store | None:
    return build_store(load_settings().database_url)


check_limiter = RateLimiter(limit=30, window_seconds=60)
transcribe_limiter = RateLimiter(limit=10, window_seconds=60)
image_limiter = RateLimiter(limit=10, window_seconds=60)
feedback_limiter = RateLimiter(limit=30, window_seconds=60)


_SECRET_OK = re.compile(r"[A-Za-z0-9_-]{1,256}")


def webhook_secret(token: str, configured: str | None) -> str:
    # Telegram only allows A-Z, a-z, 0-9, _ and - (Render's generated values can contain + / =).
    if configured and _SECRET_OK.fullmatch(configured):
        return configured
    return hashlib.sha256((configured or token).encode()).hexdigest()[:48]


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = load_settings()
    app.state.tg_app = None
    app.state.telegram_status = "off"
    if settings.telegram_bot_token and settings.public_url:
        await _start_telegram(app, settings)
    yield
    tg_app = app.state.tg_app
    if tg_app is not None:
        await tg_app.stop()
        await tg_app.shutdown()


async def _start_telegram(app: FastAPI, settings) -> None:
    # A Telegram problem (bad token, network) must not take the API down with it.
    from telegram import Update
    from telegram.error import InvalidToken, TelegramError

    from .bot import build_application, set_commands

    logging.getLogger("httpx").setLevel(logging.WARNING)
    tg_app = build_application(
        settings.telegram_bot_token,
        get_checker(),
        webhook=True,
        image_reader=get_image_reader(),
        transcriber=get_transcriber(),
        store=get_store(),
    )
    secret = webhook_secret(settings.telegram_bot_token, settings.webhook_secret)
    try:
        await tg_app.initialize()
        await tg_app.start()
        await tg_app.bot.set_webhook(
            url=f"{settings.public_url.rstrip('/')}/telegram",
            secret_token=secret,
            allowed_updates=Update.ALL_TYPES,
        )
        await set_commands(tg_app)
    except InvalidToken:
        log.error("Telegram: TELEGRAM_BOT_TOKEN was rejected. Check the value in your environment.")
        app.state.telegram_status = "error: invalid token"
        return
    except TelegramError as e:
        # Telegram's error messages don't contain the token.
        log.error("Telegram: could not set up the webhook: %s", e.message)
        app.state.telegram_status = f"error: {type(e).__name__}: {e.message}"
        return
    except OSError as e:
        log.error("Telegram: network error during setup (%s)", type(e).__name__)
        app.state.telegram_status = f"error: {type(e).__name__}"
        return
    app.state.tg_app = tg_app
    app.state.webhook_secret = secret
    app.state.telegram_status = "on"
    log.info("Telegram webhook mode on (AI explanations: %s)", settings.ai_provider)


app = FastAPI(title="Kavach", version=__version__, description="Is this message a scam?", lifespan=lifespan)
app.include_router(web_router)


class CheckRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    lang: Lang | None = None
    # ISO country code (IN, US, GB, ...); picks the helplines. Defaults to IN.
    country: str | None = Field(default=None, max_length=8)
    # How the text was entered; only used for anonymous stats.
    source: Literal["web", "voice", "api"] = "api"


class CheckResponse(CheckResult):
    verdict_label: str
    reply_text: str
    if_responded: list[str]
    # Helplines and reporting sites for the user's country: {kind, label, href}.
    help: list[dict]
    guide_ids: list[str]
    # Set when stats are on; send it back to /feedback.
    check_id: str | None = None
    # For screenshots: the text that was read from the image.
    extracted_text: str | None = None


def respond(result: CheckResult, source: Source, store: Store | None, extracted: str | None = None) -> CheckResponse:
    guide_ids = guide_ids_for([s.id for s in result.signals])
    check_id = store.record(result, source, guide_ids[0] if guide_ids else None) if store else None
    return CheckResponse(
        **result.model_dump(),
        verdict_label=result.verdict.label,
        reply_text=format_reply(result),
        if_responded=if_responded(result),
        help=help_links(result),
        guide_ids=guide_ids,
        check_id=check_id,
        extracted_text=extracted,
    )


@app.get("/health")
def health(request: Request) -> dict[str, str]:
    checker = get_checker()
    info = {
        "status": "ok",
        "version": __version__,
        "telegram": getattr(request.app.state, "telegram_status", "off"),
        "ai": checker.settings.ai_provider,
        "link_checks": "online" if checker.inspector else "offline",
        "stats": "on" if get_store() else "off",
    }
    explainer = checker.explainer
    if isinstance(explainer, CachedExplainer):
        info["ai_cache"] = f"{explainer.hits} hits, {explainer.misses} misses"
        explainer = explainer.inner
    if isinstance(explainer, GroqExplainer):
        # Models not currently rate-limited; empty means the rules answer alone for now.
        info["ai_models"] = ", ".join(explainer.available()) or "all rate-limited"
    return info


@app.post("/check", response_model=CheckResponse, dependencies=[Depends(limit(check_limiter))])
def check(
    req: CheckRequest,
    checker: Checker = Depends(get_checker),
    store: Store | None = Depends(get_store),
) -> CheckResponse:
    return respond(checker.check(req.text, req.lang, req.country), req.source, store)


@app.post("/check-image", response_model=CheckResponse, dependencies=[Depends(limit(image_limiter))])
def check_image(
    image: UploadFile = File(...),
    lang: Lang | None = Form(default=None),
    country: str | None = Form(default=None, max_length=8),
    reader: ImageReader | None = Depends(get_image_reader),
    checker: Checker = Depends(get_checker),
    store: Store | None = Depends(get_store),
) -> CheckResponse:
    if reader is None:
        raise HTTPException(status_code=503, detail="Screenshot checking is not configured on this server.")
    data = image.file.read(MAX_IMAGE_BYTES + 1)
    try:
        text = reader.read(data)
    except ImageReadError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    text = text[:4000]
    return respond(checker.check(text, lang, country), "image", store, extracted=text)


class FeedbackRequest(BaseModel):
    check_id: str = Field(min_length=36, max_length=36)
    helpful: bool


@app.post("/feedback", dependencies=[Depends(limit(feedback_limiter))])
def feedback(req: FeedbackRequest, store: Store | None = Depends(get_store)) -> dict[str, bool]:
    if store is None:
        raise HTTPException(status_code=503, detail="Feedback is not enabled on this server.")
    return {"saved": store.vote(req.check_id, req.helpful)}


@app.get("/api/stats")
def stats(days: int = 30, store: Store | None = Depends(get_store)) -> dict:
    if store is None:
        return {"enabled": False}
    return {"enabled": True, **store.stats(max(1, min(days, 365)))}


@app.get("/api/regions")
def regions_list() -> list[dict]:
    return region_listing()


@app.post("/share", include_in_schema=False)
async def share_fallback(request: Request) -> RedirectResponse:
    # The service worker normally handles shares. If it isn't running yet, keep the text
    # and open the app; a shared image can't be passed along this way.
    form = await request.form()
    params = {k: str(form[k])[:4000] for k in ("title", "text", "url") if isinstance(form.get(k), str) and form[k]}
    return RedirectResponse("/?" + urlencode(params) if params else "/", status_code=303)


class TranscribeResponse(BaseModel):
    text: str


@app.post("/transcribe", response_model=TranscribeResponse, dependencies=[Depends(limit(transcribe_limiter))])
def transcribe(
    audio: UploadFile = File(...),
    lang: Lang | None = Form(default=None),
    transcriber: Transcriber | None = Depends(get_transcriber),
) -> TranscribeResponse:
    if transcriber is None:
        raise HTTPException(status_code=503, detail="Voice input is not configured on this server.")
    data = audio.file.read(MAX_AUDIO_BYTES + 1)
    try:
        text = transcriber.transcribe(data, audio.filename or "audio.webm", lang)
    except TranscriptionError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    return TranscribeResponse(text=text)


@app.post("/telegram", include_in_schema=False)
async def telegram_webhook(
    request: Request,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
) -> dict[str, bool]:
    tg_app = getattr(request.app.state, "tg_app", None)
    if tg_app is None:
        raise HTTPException(status_code=404)
    expected = request.app.state.webhook_secret
    if not x_telegram_bot_api_secret_token or not hmac.compare_digest(
        x_telegram_bot_api_secret_token, expected
    ):
        raise HTTPException(status_code=403)

    from telegram import Update

    update = Update.de_json(await request.json(), tg_app.bot)
    # Queue it and answer right away; the update is handled in the background.
    await tg_app.update_queue.put(update)
    return {"ok": True}
