"""Telegram bot (long polling). Run: python -m kavach.bot"""

from __future__ import annotations

import asyncio
import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from .checker import Checker
from .config import load_settings
from .replies import format_reply
from .scam_guide import guide_ids_for
from .speech import MAX_AUDIO_BYTES, Transcriber, TranscriptionError
from .store import Store, build_store
from .vision import MAX_IMAGE_BYTES, ImageReader, ImageReadError

log = logging.getLogger("kavach.bot")

WELCOME = (
    "🛡️ Kavach – Is this a scam?\n\n"
    "Forward me any suspicious message, link, screenshot or voice note, and I'll tell you if it's "
    "a scam and why.\n\n"
    "कोई भी शक वाला मैसेज, लिंक, स्क्रीनशॉट या वॉइस नोट मुझे भेजें, मैं बताऊँगा कि यह ठगी है या नहीं।\n\n"
    "/hindi – हिंदी में जवाब\n"
    "/english – replies in English\n"
    "/help – examples and helpline"
)

HELP = (
    "How to use / कैसे इस्तेमाल करें:\n"
    "1. Long-press the suspicious message → Forward → Kavach\n"
    "2. Or copy-paste the text or link here\n"
    "3. Or send a screenshot, or a voice note reading the message\n\n"
    "Lost money? / पैसे चले गए?\n"
    "📞 Call 1930 (National Cyber Crime Helpline)\n"
    "🌐 cybercrime.gov.in\n"
    "📵 Report fraud calls/SMS: sancharsaathi.gov.in (Chakshu)"
)

NOT_SUPPORTED_YET = {
    "en": "Sorry, I can't read this. Please copy-paste the text of the message.",
    "hi": "माफ़ करें, मैं इसे नहीं पढ़ सकता। कृपया मैसेज का टेक्स्ट कॉपी करके भेजें।",
}
COULD_NOT_READ = {
    "en": "I couldn't read a message in that. Please try a clearer screenshot or paste the text.",
    "hi": "इसमें मैसेज पढ़ नहीं पाया। साफ़ स्क्रीनशॉट भेजें या टेक्स्ट चिपकाएँ।",
}
READ_AS = {"en": "I read this:", "hi": "मैंने यह पढ़ा:"}

MAX_TEXT_LENGTH = 4000


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(WELCOME)


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(HELP)


async def set_hindi(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["lang"] = "hi"
    await update.effective_message.reply_text("ठीक है, अब मैं हिंदी में जवाब दूँगा।")


async def set_english(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["lang"] = "en"
    await update.effective_message.reply_text("OK, I'll reply in English now.")


async def _check_and_reply(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str, prefix: str = "") -> None:
    message = update.effective_message
    lang = context.user_data.get("lang")
    checker: Checker = context.application.bot_data["checker"]
    # check() is blocking (it may call the LLM and look up links)
    result = await asyncio.to_thread(checker.check, text[:MAX_TEXT_LENGTH], lang)
    store: Store | None = context.application.bot_data.get("store")
    if store is not None:
        guide_ids = guide_ids_for([s.id for s in result.signals])
        await asyncio.to_thread(store.record, result, "telegram", guide_ids[0] if guide_ids else None)
    await message.reply_text(prefix + format_reply(result), disable_web_page_preview=True)


async def check_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    text = (message.text or message.caption or "").strip()
    if not text:
        await message.reply_text(NOT_SUPPORTED_YET[context.user_data.get("lang") or "en"])
        return
    await context.bot.send_chat_action(message.chat_id, "typing")
    await _check_and_reply(update, context, text)


def _quote(text: str, lang: str) -> str:
    short = text if len(text) <= 300 else text[:300] + "…"
    return f"{READ_AS[lang]}\n“{short}”\n\n"


async def check_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    lang = context.user_data.get("lang") or "en"
    reader: ImageReader | None = context.application.bot_data.get("image_reader")
    if reader is None:
        await message.reply_text(NOT_SUPPORTED_YET[lang])
        return
    await context.bot.send_chat_action(message.chat_id, "typing")
    photo = message.photo[-1]  # largest size
    if photo.file_size and photo.file_size > MAX_IMAGE_BYTES:
        await message.reply_text(COULD_NOT_READ[lang])
        return
    data = bytes(await (await photo.get_file()).download_as_bytearray())
    try:
        text = await asyncio.to_thread(reader.read, data)
    except ImageReadError:
        await message.reply_text(COULD_NOT_READ[lang])
        return
    if message.caption:
        text = message.caption.strip() + "\n" + text
    await _check_and_reply(update, context, text, _quote(text, lang))


async def check_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    lang = context.user_data.get("lang")
    transcriber: Transcriber | None = context.application.bot_data.get("transcriber")
    media = message.voice or message.audio
    if transcriber is None or media is None or (media.file_size or 0) > MAX_AUDIO_BYTES:
        await message.reply_text(NOT_SUPPORTED_YET[lang or "en"])
        return
    await context.bot.send_chat_action(message.chat_id, "typing")
    data = bytes(await (await media.get_file()).download_as_bytearray())
    try:
        text = await asyncio.to_thread(transcriber.transcribe, data, "voice.ogg", lang)
    except TranscriptionError:
        text = ""
    if not text:
        await message.reply_text(COULD_NOT_READ[lang or "en"])
        return
    await _check_and_reply(update, context, text, _quote(text, lang or "en"))


async def unsupported_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = context.user_data.get("lang") or "en"
    await update.effective_message.reply_text(NOT_SUPPORTED_YET[lang])


def build_application(
    token: str,
    checker: Checker,
    webhook: bool = False,
    image_reader: ImageReader | None = None,
    transcriber: Transcriber | None = None,
    store: Store | None = None,
) -> Application:
    builder = Application.builder().token(token)
    if webhook:
        # updates are pushed to api.py instead of polled
        builder = builder.updater(None)
    app = builder.build()
    app.bot_data["checker"] = checker
    app.bot_data["image_reader"] = image_reader
    app.bot_data["transcriber"] = transcriber
    app.bot_data["store"] = store
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("hindi", set_hindi))
    app.add_handler(CommandHandler("english", set_english))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_text))
    app.add_handler(MessageHandler(filters.PHOTO, check_photo))
    app.add_handler(MessageHandler(filters.VOICE | filters.AUDIO, check_voice))
    app.add_handler(MessageHandler(filters.CAPTION, check_text))
    app.add_handler(MessageHandler(filters.VIDEO | filters.Document.ALL | filters.Sticker.ALL, unsupported_media))
    return app


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    # httpx logs request URLs, which include the bot token
    logging.getLogger("httpx").setLevel(logging.WARNING)

    settings = load_settings()
    if not settings.telegram_bot_token:
        raise SystemExit("TELEGRAM_BOT_TOKEN is not set. Copy .env.example to .env and fill it in.")

    checker = Checker.from_settings(settings)
    log.info("Starting Kavach bot (AI explanations: %s)", "on" if settings.ai_enabled else "off")
    groq_key = settings.groq_api_key
    build_application(
        settings.telegram_bot_token,
        checker,
        image_reader=ImageReader(groq_key, settings.vision_model) if groq_key else None,
        transcriber=Transcriber(groq_key, settings.whisper_model) if groq_key else None,
        store=build_store(settings.database_url),
    ).run_polling()


if __name__ == "__main__":
    main()
