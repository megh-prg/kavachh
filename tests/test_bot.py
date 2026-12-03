"""Telegram bot handlers, driven with fake updates (no network)."""

import asyncio
from types import SimpleNamespace

import pytest

from kavach import bot
from kavach.checker import Checker
from kavach.models import LANGS

from .test_checker import SETTINGS

SCAM = "Your SBI KYC expires today. Share the OTP sent to you now or your account will be blocked."


class Message:
    def __init__(self, text=None):
        self.text = text
        self.caption = None
        self.chat_id = 1
        self.replies = []

    async def reply_text(self, text, **kwargs):
        self.replies.append((text, kwargs))


class Query:
    def __init__(self, data):
        self.data = data
        self.edited = None

    async def answer(self):
        pass

    async def edit_message_text(self, text, **kwargs):
        self.edited = text


def make(text=None, language_code="en", data=None, user_data=None):
    async def chat_action(*args):
        pass

    message = Message(text)
    update = SimpleNamespace(
        effective_message=message,
        effective_user=SimpleNamespace(language_code=language_code),
        callback_query=Query(data) if data else None,
    )
    context = SimpleNamespace(
        user_data={} if user_data is None else user_data,
        application=SimpleNamespace(bot_data={"checker": Checker(SETTINGS)}),
        bot=SimpleNamespace(send_chat_action=chat_action),
    )
    return update, context, message


def run(handler, update, context):
    asyncio.run(handler(update, context))


@pytest.mark.parametrize("key", list(bot.TEXT))
def test_every_bot_text_exists_in_every_language(key):
    for lang in LANGS:
        assert bot.TEXT[key][lang].strip()


@pytest.mark.parametrize(
    ("code", "lang"), [("hi", "hi"), ("pt-br", "pt"), ("es", "es"), ("en", None), ("de", None), (None, None)]
)
def test_telegram_app_language(code, lang):
    assert bot.telegram_lang(code) == lang


def test_app_language_is_used_for_the_answer():
    update, context, message = make(SCAM, language_code="es")
    run(bot.check_text, update, context)
    reply = message.replies[0][0]
    assert reply.startswith("🔴 Esto es una ESTAFA")


def test_chosen_country_changes_the_helplines():
    data = {}
    update, context, message = make(SCAM, user_data=data)
    run(bot.check_text, update, context)
    assert "1930" in message.replies[0][0]  # India by default

    choice, context2, _ = make(data="country:GB", user_data=data)
    run(bot.on_choice, choice, context2)
    assert data["country"] == "GB" and "0300 123 2040" in choice.callback_query.edited

    update, context, message = make(SCAM, user_data=data)
    run(bot.check_text, update, context)
    assert "0300 123 2040" in message.replies[0][0] and "1930" not in message.replies[0][0]


def test_language_button_and_unknown_choices():
    data = {}
    choice, context, _ = make(data="lang:fr", user_data=data)
    run(bot.on_choice, choice, context)
    assert data["lang"] == "fr" and choice.callback_query.edited.startswith("D'accord")

    bad, context, _ = make(data="country:XX", user_data=data)
    run(bot.on_choice, bad, context)
    assert "country" not in data and bad.callback_query.edited is None


def test_help_shows_the_country_helplines():
    assert "1930" in bot.help_text("IN", "hi")
    us = bot.help_text("US", "en")
    assert "ReportFraud.ftc.gov" in us and "7726" in us and "1930" not in us
    assert "banco" in bot.help_text("OTHER", "es")


def test_keyboards():
    langs = [b.callback_data for row in bot.language_keyboard().inline_keyboard for b in row]
    countries = [b.callback_data for row in bot.country_keyboard().inline_keyboard for b in row]
    assert langs == [f"lang:{code}" for code in bot.LANG_NAMES]
    assert "country:IN" in countries and "country:OTHER" in countries


def test_start_uses_the_app_language():
    update, context, message = make(language_code="hi")
    run(bot.start, update, context)
    assert "ठगी" in message.replies[0][0] and "/country" in message.replies[0][0]
