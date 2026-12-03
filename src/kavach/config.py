"""Settings from environment variables / .env."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

from dotenv import load_dotenv

load_dotenv()

Provider = Literal["none", "groq", "claude"]


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str | None
    ai_provider: Provider
    groq_api_key: str | None
    groq_model: str
    anthropic_api_key: str | None
    claude_model: str
    claude_effort: str
    ai_timeout_seconds: float
    scam_threshold: int
    suspicious_threshold: int
    whisper_model: str = "whisper-large-v3-turbo"
    vision_model: str = "qwen/qwen3.8-27b"
    public_url: str | None = None
    webhook_secret: str | None = None
    # Look up domain age and expand short links over the network.
    online_link_checks: bool = False
    # sqlite:///path or postgresql://... ; empty means stats and feedback are off.
    database_url: str | None = None
    # Use the trained text classifier (model.json) as an extra signal.
    use_model: bool = False
    # Used when the main Groq model hits its free-tier limit; empty = no fallback.
    groq_fallback_model: str = ""
    # Reuse LLM answers for identical messages for this long; 0 = off.
    ai_cache_hours: float = 0.0

    @property
    def ai_enabled(self) -> bool:
        return self.ai_provider != "none"


def _pick_provider(groq_key: str | None, anthropic_key: str | None) -> Provider:
    """KAVACH_AI_PROVIDER if set, otherwise based on which key is present."""
    chosen = os.getenv("KAVACH_AI_PROVIDER", "").strip().lower()
    if chosen in ("none", "groq", "claude"):
        if chosen == "groq" and not groq_key:
            raise SystemExit("KAVACH_AI_PROVIDER=groq but GROQ_API_KEY is empty.")
        if chosen == "claude" and not anthropic_key:
            raise SystemExit("KAVACH_AI_PROVIDER=claude but ANTHROPIC_API_KEY is empty.")
        return chosen  # type: ignore[return-value]
    if chosen:
        raise SystemExit(f"Unknown KAVACH_AI_PROVIDER '{chosen}'. Use none, groq or claude.")
    if groq_key:
        return "groq"
    if anthropic_key:
        return "claude"
    return "none"


def _env(name: str) -> str | None:
    # Pasted secrets often carry stray spaces or quotes.
    value = (os.getenv(name) or "").strip().strip("'\"").strip()
    return value or None


def load_settings() -> Settings:
    groq_key = _env("GROQ_API_KEY")
    anthropic_key = _env("ANTHROPIC_API_KEY")
    return Settings(
        telegram_bot_token=_env("TELEGRAM_BOT_TOKEN"),
        ai_provider=_pick_provider(groq_key, anthropic_key),
        groq_api_key=groq_key,
        groq_model=os.getenv("KAVACH_GROQ_MODEL", "openai/gpt-oss-120b"),
        whisper_model=os.getenv("KAVACH_WHISPER_MODEL", "whisper-large-v3-turbo"),
        vision_model=os.getenv("KAVACH_VISION_MODEL", "qwen/qwen3.8-27b"),
        anthropic_api_key=anthropic_key,
        claude_model=os.getenv("KAVACH_CLAUDE_MODEL", "claude-opus-5-5"),
        claude_effort=os.getenv("KAVACH_CLAUDE_EFFORT", "low"),
        ai_timeout_seconds=float(os.getenv("KAVACH_AI_TIMEOUT", "20")),
        scam_threshold=int(os.getenv("KAVACH_SCAM_THRESHOLD", "6")),
        suspicious_threshold=int(os.getenv("KAVACH_SUSPICIOUS_THRESHOLD", "3")),
        # Render sets RENDER_EXTERNAL_URL automatically.
        public_url=_env("PUBLIC_URL") or _env("RENDER_EXTERNAL_URL"),
        webhook_secret=_env("TELEGRAM_WEBHOOK_SECRET"),
        online_link_checks=os.getenv("KAVACH_ONLINE_LINK_CHECKS", "1").strip().lower() not in ("0", "false", "no"),
        database_url=_env("DATABASE_URL"),
        use_model=os.getenv("KAVACH_MODEL", "1").strip().lower() not in ("0", "false", "no"),
        groq_fallback_model=os.getenv("KAVACH_GROQ_FALLBACK_MODEL", "openai/gpt-oss-20b").strip(),
        ai_cache_hours=float(os.getenv("KAVACH_AI_CACHE_HOURS", "12")),
    )
