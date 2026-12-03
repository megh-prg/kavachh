"""Telegram bot (long polling locally, webhook in production). Run: python -m kavach.bot

Language: what the user picked (/language), otherwise their Telegram app language if Kavach
speaks it, otherwise detected from each message. Country (/country) picks the helplines and
defaults to India. Choices are kept in memory, so they reset when the server restarts.
"""

from __future__ import annotations

import asyncio
import logging

from telegram import BotCommand, InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from . import regions
from .checker import Checker
from .config import load_settings
from .models import LANGS, Lang
from .replies import format_reply
from .scam_guide import guide_ids_for
from .speech import MAX_AUDIO_BYTES, Transcriber, TranscriptionError
from .store import Store, build_store
from .vision import MAX_IMAGE_BYTES, ImageReader, ImageReadError

log = logging.getLogger("kavach.bot")

MAX_TEXT_LENGTH = 4000
LANG_NAMES = {"en": "English", "hi": "हिंदी", "es": "Español", "pt": "Português", "fr": "Français"}

TEXT: dict[str, dict[str, str]] = {
    "welcome": {
        "en": "🛡️ Kavach: is this a scam?\n\nForward me any suspicious message, link, screenshot or voice note, "
        "and I'll tell you if it's a scam, why, and what to do.",
        "hi": "🛡️ Kavach: क्या यह ठगी है?\n\nकोई भी शक वाला मैसेज, लिंक, स्क्रीनशॉट या वॉइस नोट मुझे भेजें। मैं बताऊँगा कि यह "
        "ठगी है या नहीं, क्यों, और अब क्या करें।",
        "es": "🛡️ Kavach: ¿es una estafa?\n\nReenvíame cualquier mensaje, enlace, captura o nota de voz sospechosa y "
        "te diré si es una estafa, por qué y qué hacer.",
        "pt": "🛡️ Kavach: é golpe?\n\nEncaminhe qualquer mensagem, link, print ou áudio suspeito e eu digo se é golpe, "
        "por quê e o que fazer.",
        "fr": "🛡️ Kavach : est-ce une arnaque ?\n\nTransférez-moi un message, un lien, une capture ou un vocal suspect "
        "et je vous dirai si c'est une arnaque, pourquoi et quoi faire.",
    },
    "commands": {
        "en": "/language – change language\n/country – helplines for your country\n/help – how to use",
        "hi": "/language – भाषा बदलें\n/country – आपके देश की हेल्पलाइन\n/help – कैसे इस्तेमाल करें",
        "es": "/language – cambiar idioma\n/country – líneas de ayuda de tu país\n/help – cómo usarlo",
        "pt": "/language – mudar idioma\n/country – canais de ajuda do seu país\n/help – como usar",
        "fr": "/language – changer de langue\n/country – services d'aide de votre pays\n/help – mode d'emploi",
    },
    "how": {
        "en": "How to use:\n1. Long-press the suspicious message → Forward → Kavach\n2. Or paste the text or link "
        "here\n3. Or send a screenshot, or a voice note reading the message",
        "hi": "कैसे इस्तेमाल करें:\n1. शक वाले मैसेज पर लंबा दबाएँ → Forward → Kavach\n2. या टेक्स्ट/लिंक यहाँ चिपकाएँ\n"
        "3. या स्क्रीनशॉट भेजें, या मैसेज पढ़कर वॉइस नोट भेजें",
        "es": "Cómo usarlo:\n1. Mantén pulsado el mensaje sospechoso → Reenviar → Kavach\n2. O pega aquí el texto o "
        "enlace\n3. O envía una captura, o una nota de voz leyendo el mensaje",
        "pt": "Como usar:\n1. Segure a mensagem suspeita → Encaminhar → Kavach\n2. Ou cole aqui o texto ou link\n"
        "3. Ou envie um print, ou um áudio lendo a mensagem",
        "fr": "Mode d'emploi :\n1. Appuyez longuement sur le message suspect → Transférer → Kavach\n2. Ou collez ici "
        "le texte ou le lien\n3. Ou envoyez une capture, ou un vocal qui lit le message",
    },
    "help_title": {
        "en": "Need help? ({country})", "hi": "मदद चाहिए? ({country})", "es": "¿Necesitas ayuda? ({country})",
        "pt": "Precisa de ajuda? ({country})", "fr": "Besoin d'aide ? ({country})",
    },
    "pick_lang": {
        "en": "Choose your language:", "hi": "अपनी भाषा चुनें:", "es": "Elige tu idioma:",
        "pt": "Escolha seu idioma:", "fr": "Choisissez votre langue :",
    },
    "pick_country": {
        "en": "Where do you live? This picks the right helplines.",
        "hi": "आप कहाँ रहते हैं? इससे सही हेल्पलाइन दिखेंगी।",
        "es": "¿Dónde vives? Así te muestro las líneas de ayuda correctas.",
        "pt": "Onde você mora? Assim mostro os canais de ajuda certos.",
        "fr": "Où habitez-vous ? Cela permet d'afficher les bons services d'aide.",
    },
    "lang_set": {
        "en": "OK, I'll reply in English.", "hi": "ठीक है, अब मैं हिंदी में जवाब दूँगा।",
        "es": "De acuerdo, responderé en español.", "pt": "Certo, vou responder em português.",
        "fr": "D'accord, je répondrai en français.",
    },
    "country_set": {
        "en": "OK: {country}.", "hi": "ठीक है: {country}।", "es": "De acuerdo: {country}.",
        "pt": "Certo: {country}.", "fr": "D'accord : {country}.",
    },
    "unsupported": {
        "en": "Sorry, I can't read this. Please copy-paste the text of the message.",
        "hi": "माफ़ करें, मैं इसे नहीं पढ़ सकता। कृपया मैसेज का टेक्स्ट कॉपी करके भेजें।",
        "es": "Lo siento, no puedo leer esto. Copia y pega el texto del mensaje.",
        "pt": "Desculpe, não consigo ler isto. Copie e cole o texto da mensagem.",
        "fr": "Désolé, je ne peux pas lire ceci. Copiez-collez le texte du message.",
    },
    "could_not_read": {
        "en": "I couldn't read a message in that. Please try a clearer screenshot or paste the text.",
        "hi": "इसमें मैसेज पढ़ नहीं पाया। साफ़ स्क्रीनशॉट भेजें या टेक्स्ट चिपकाएँ।",
        "es": "No pude leer un mensaje ahí. Prueba con una captura más clara o pega el texto.",
        "pt": "Não consegui ler uma mensagem aí. Tente um print mais nítido ou cole o texto.",
        "fr": "Je n'ai pas pu lire de message. Essayez une capture plus nette ou collez le texte.",
    },
    "read_as": {"en": "I read this:", "hi": "मैंने यह पढ़ा:", "es": "Leí esto:", "pt": "Li isto:", "fr": "J'ai lu ceci :"},
}

# Shown in Telegram's command menu.
COMMANDS = [
    BotCommand("language", "Language / भाषा / Idioma / Langue"),
    BotCommand("country", "Helplines for your country / देश"),
    BotCommand("help", "How to use and where to get help"),
]


def text(key: str, lang: str, **values: str) -> str:
    table = TEXT[key]
    return (table.get(lang) or table["en"]).format(**values)


def telegram_lang(code: str | None) -> Lang | None:
    """Telegram app language ('pt-br', 'hi', ...) if Kavach speaks it; English means 'detect'."""
    base = (code or "").split("-")[0].lower()
    return base if base in LANGS and base != "en" else None  # type: ignore[return-value]


def user_lang(update: Update, context: ContextTypes.DEFAULT_TYPE) -> Lang | None:
    """Chosen language, else the app language; None lets the checker detect it from the message."""
    chosen = context.user_data.get("lang")
    if chosen:
        return chosen
    user = update.effective_user
    return telegram_lang(user.language_code if user else None)


def ui_lang(update: Update, context: ContextTypes.DEFAULT_TYPE) -> str:
    return user_lang(update, context) or "en"


def user_country(context: ContextTypes.DEFAULT_TYPE) -> str:
    return context.user_data.get("country", "IN")


def help_text(country: str, lang: str) -> str:
    region = regions.region(country)
    lines = [text("how", lang), "", text("help_title", lang, country=f"{region.flag} {region.name}")]
    for item in regions.help_links(country, lang, ["money", "credentials", "identity", "device"]):
        icon = {"call": "📞", "web": "🌐", "tip": "💡"}[item["kind"]]
        lines.append(f"{icon} {item['label']}")
    return "\n".join(lines)


def language_keyboard() -> InlineKeyboardMarkup:
    buttons = [InlineKeyboardButton(name, callback_data=f"lang:{code}") for code, name in LANG_NAMES.items()]
    return InlineKeyboardMarkup([buttons[:3], buttons[3:]])


def country_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton(f"{r['flag']} {r['name']}", callback_data=f"country:{r['code']}")
        for r in regions.listing()
    ]
    return InlineKeyboardMarkup([buttons[i:i + 2] for i in range(0, len(buttons), 2)])


# ---- commands ----


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = ui_lang(update, context)
    await update.effective_message.reply_text(text("welcome", lang) + "\n\n" + text("commands", lang))


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        help_text(user_country(context), ui_lang(update, context)), disable_web_page_preview=True
    )


async def language_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(text("pick_lang", ui_lang(update, context)),
                                              reply_markup=language_keyboard())


async def country_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(text("pick_country", ui_lang(update, context)),
                                              reply_markup=country_keyboard())


async def set_hindi(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["lang"] = "hi"
    await update.effective_message.reply_text(text("lang_set", "hi"))


async def set_english(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["lang"] = "en"
    await update.effective_message.reply_text(text("lang_set", "en"))


async def on_choice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """A tap on a /language or /country button."""
    query = update.callback_query
    kind, _, value = (query.data or "").partition(":")
    if kind == "lang" and value in LANG_NAMES:
        context.user_data["lang"] = value
        reply = text("lang_set", value)
    elif kind == "country" and value in regions.REGIONS:
        context.user_data["country"] = value
        region = regions.region(value)
        reply = text("country_set", ui_lang(update, context), country=f"{region.flag} {region.name}")
        reply += "\n\n" + help_text(value, ui_lang(update, context))
    else:
        await query.answer()
        return
    await query.answer()
    await query.edit_message_text(reply, disable_web_page_preview=True)


# ---- checking ----


async def _check_and_reply(update: Update, context: ContextTypes.DEFAULT_TYPE, msg: str, prefix: str = "") -> None:
    message = update.effective_message
    checker: Checker = context.application.bot_data["checker"]
    # check() is blocking (it may call the LLM and look up links)
    result = await asyncio.to_thread(
        checker.check, msg[:MAX_TEXT_LENGTH], user_lang(update, context), user_country(context)
    )
    store: Store | None = context.application.bot_data.get("store")
    if store is not None:
        guide_ids = guide_ids_for([s.id for s in result.signals])
        await asyncio.to_thread(store.record, result, "telegram", guide_ids[0] if guide_ids else None)
    await message.reply_text(prefix + format_reply(result), disable_web_page_preview=True)


async def check_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    msg = (message.text or message.caption or "").strip()
    if not msg:
        await message.reply_text(text("unsupported", ui_lang(update, context)))
        return
    await context.bot.send_chat_action(message.chat_id, "typing")
    await _check_and_reply(update, context, msg)


def _quote(msg: str, lang: str) -> str:
    short = msg if len(msg) <= 300 else msg[:300] + "…"
    return f"{text('read_as', lang)}\n“{short}”\n\n"


async def check_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    lang = ui_lang(update, context)
    reader: ImageReader | None = context.application.bot_data.get("image_reader")
    if reader is None:
        await message.reply_text(text("unsupported", lang))
        return
    await context.bot.send_chat_action(message.chat_id, "typing")
    photo = message.photo[-1]  # largest size
    if photo.file_size and photo.file_size > MAX_IMAGE_BYTES:
        await message.reply_text(text("could_not_read", lang))
        return
    data = bytes(await (await photo.get_file()).download_as_bytearray())
    try:
        msg = await asyncio.to_thread(reader.read, data)
    except ImageReadError:
        await message.reply_text(text("could_not_read", lang))
        return
    if message.caption:
        msg = message.caption.strip() + "\n" + msg
    await _check_and_reply(update, context, msg, _quote(msg, lang))


async def check_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    lang = ui_lang(update, context)
    transcriber: Transcriber | None = context.application.bot_data.get("transcriber")
    media = message.voice or message.audio
    if transcriber is None or media is None or (media.file_size or 0) > MAX_AUDIO_BYTES:
        await message.reply_text(text("unsupported", lang))
        return
    await context.bot.send_chat_action(message.chat_id, "typing")
    data = bytes(await (await media.get_file()).download_as_bytearray())
    try:
        msg = await asyncio.to_thread(transcriber.transcribe, data, "voice.ogg", user_lang(update, context))
    except TranscriptionError:
        msg = ""
    if not msg:
        await message.reply_text(text("could_not_read", lang))
        return
    await _check_and_reply(update, context, msg, _quote(msg, lang))


async def unsupported_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(text("unsupported", ui_lang(update, context)))


async def set_commands(app: Application) -> None:
    """Fill Telegram's "/" menu. Runs on start in polling mode; api.py calls it for webhooks."""
    await app.bot.set_my_commands(COMMANDS)


def build_application(
    token: str,
    checker: Checker,
    webhook: bool = False,
    image_reader: ImageReader | None = None,
    transcriber: Transcriber | None = None,
    store: Store | None = None,
) -> Application:
    builder = Application.builder().token(token).post_init(set_commands)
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
    app.add_handler(CommandHandler("language", language_cmd))
    app.add_handler(CommandHandler("country", country_cmd))
    app.add_handler(CommandHandler("hindi", set_hindi))
    app.add_handler(CommandHandler("english", set_english))
    app.add_handler(CallbackQueryHandler(on_choice, pattern=r"^(lang|country):"))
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
