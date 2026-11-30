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

log = logging.getLogger("kavach.bot")

WELCOME = (
    "🛡️ Kavach – Is this a scam?\n\n"
    "Forward me any suspicious message, link or UPI request, and I'll tell you if it's a scam "
    "and why.\n\n"
    "कोई भी शक वाला मैसेज, लिंक या UPI रिक्वेस्ट मुझे फ़ॉरवर्ड करें, मैं बताऊँगा कि यह ठगी है या नहीं।\n\n"
    "/hindi – हिंदी में जवाब\n"
    "/english – replies in English\n"
    "/help – examples and helpline"
)

HELP = (
    "How to use / कैसे इस्तेमाल करें:\n"
    "1. Long-press the suspicious message → Forward → Kavach\n"
    "2. Or copy-paste the text or link here\n\n"
    "Lost money? / पैसे चले गए?\n"
    "📞 Call 1930 (National Cyber Crime Helpline)\n"
    "🌐 cybercrime.gov.in\n"
    "📵 Report fraud calls/SMS: sancharsaathi.gov.in (Chakshu)"
)

NOT_SUPPORTED_YET = {
    "en": "Sorry, I can't read photos or voice notes yet. Please copy-paste the text of the message.",
    "hi": "माफ़ करें, अभी मैं फ़ोटो या वॉइस नोट नहीं पढ़ सकता। कृपया मैसेज का टेक्स्ट कॉपी करके भेजें।",
}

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


async def check_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    text = (message.text or message.caption or "").strip()
    lang = context.user_data.get("lang")
    if not text:
        await message.reply_text(NOT_SUPPORTED_YET[lang or "en"])
        return

    checker: Checker = context.application.bot_data["checker"]
    await context.bot.send_chat_action(message.chat_id, "typing")
    # check() is blocking (it may call the LLM)
    result = await asyncio.to_thread(checker.check, text[:MAX_TEXT_LENGTH], lang)
    await message.reply_text(format_reply(result), disable_web_page_preview=True)


async def unsupported_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = context.user_data.get("lang") or "en"
    await update.effective_message.reply_text(NOT_SUPPORTED_YET[lang])


def build_application(token: str, checker: Checker, webhook: bool = False) -> Application:
    builder = Application.builder().token(token)
    if webhook:
        # updates are pushed to api.py instead of polled
        builder = builder.updater(None)
    app = builder.build()
    app.bot_data["checker"] = checker
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("hindi", set_hindi))
    app.add_handler(CommandHandler("english", set_english))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_text))
    app.add_handler(MessageHandler(filters.CAPTION, check_text))
    app.add_handler(MessageHandler(filters.PHOTO | filters.VOICE | filters.AUDIO, unsupported_media))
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
    build_application(settings.telegram_bot_token, checker).run_polling()


if __name__ == "__main__":
    main()
