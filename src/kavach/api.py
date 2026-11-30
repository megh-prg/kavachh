"""HTTP API. Run: uvicorn kavach.api:app --reload"""

from __future__ import annotations

from functools import lru_cache

from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

from . import __version__
from .checker import Checker
from .models import CheckResult, Lang
from .replies import format_reply

app = FastAPI(title="Kavach", version=__version__, description="Is this message a scam?")


class CheckRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    lang: Lang | None = None


class CheckResponse(CheckResult):
    verdict_label: str
    reply_text: str


@lru_cache
def get_checker() -> Checker:
    return Checker.from_settings()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.post("/check", response_model=CheckResponse)
def check(req: CheckRequest, checker: Checker = Depends(get_checker)) -> CheckResponse:
    result = checker.check(req.text, req.lang)
    return CheckResponse(
        **result.model_dump(),
        verdict_label=result.verdict.label,
        reply_text=format_reply(result),
    )
