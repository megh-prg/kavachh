"""Anonymous stats and feedback.

What is stored per check: a random id, time, verdict, score, which rules fired, the matching
scam-guide entry, where it came from (web, voice, screenshot, telegram), language, country, and later
the user's thumbs up/down. The message text, links, numbers and IP addresses are NOT stored.

Works with SQLite (local) or PostgreSQL (e.g. a free Neon database) via DATABASE_URL.
"""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime, timedelta
from typing import Literal

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    func,
    inspect,
    select,
    text,
    update,
)
from sqlalchemy.exc import SQLAlchemyError

from .models import CheckResult

log = logging.getLogger(__name__)

Source = Literal["web", "voice", "image", "telegram", "api"]

metadata = MetaData()
checks = Table(
    "checks",
    metadata,
    Column("id", String(36), primary_key=True),
    Column("created_at", DateTime(timezone=True), nullable=False, index=True),
    Column("verdict", String(16), nullable=False),
    Column("score", Integer, nullable=False),
    Column("rules", String(500), nullable=False, default=""),
    Column("scam_type", String(40)),
    Column("source", String(16), nullable=False),
    Column("lang", String(2), nullable=False),
    Column("country", String(8)),
    Column("ai_used", Boolean, nullable=False, default=False),
    # +1 helpful, -1 wrong, NULL no answer
    Column("vote", Integer),
)


def _engine_url(url: str) -> str:
    # Neon/Heroku style URLs -> SQLAlchemy with the psycopg 3 driver.
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


class Store:
    def __init__(self, url: str):
        self.engine = create_engine(_engine_url(url), pool_pre_ping=True)
        metadata.create_all(self.engine)
        self._add_missing_columns()

    def _add_missing_columns(self) -> None:
        # create_all doesn't change existing tables; add columns introduced after v0.2.
        have = {c["name"] for c in inspect(self.engine).get_columns("checks")}
        with self.engine.begin() as conn:
            if "country" not in have:
                conn.execute(text("ALTER TABLE checks ADD COLUMN country VARCHAR(8)"))

    def record(self, result: CheckResult, source: Source, scam_type: str | None) -> str | None:
        check_id = str(uuid.uuid4())
        rule_ids = sorted({s.id.split(":")[0] for s in result.signals})
        try:
            with self.engine.begin() as conn:
                conn.execute(checks.insert().values(
                    id=check_id,
                    created_at=datetime.now(UTC),
                    verdict=result.verdict.label,
                    score=result.score,
                    rules=",".join(rule_ids)[:500],
                    scam_type=scam_type,
                    source=source,
                    lang=result.language,
                    country=result.country,
                    ai_used=result.ai_used,
                ))
        except SQLAlchemyError as e:
            log.warning("store: could not record check (%s)", type(e).__name__)
            return None
        return check_id

    def vote(self, check_id: str, helpful: bool) -> bool:
        """Saves the first vote for a check. Returns False if the id is unknown or already voted."""
        try:
            with self.engine.begin() as conn:
                res = conn.execute(
                    update(checks)
                    .where(checks.c.id == check_id, checks.c.vote.is_(None))
                    .values(vote=1 if helpful else -1)
                )
                return res.rowcount == 1
        except SQLAlchemyError as e:
            log.warning("store: could not save vote (%s)", type(e).__name__)
            return False

    def stats(self, days: int = 30) -> dict:
        since = datetime.now(UTC) - timedelta(days=days)
        recent = checks.c.created_at >= since
        with self.engine.connect() as conn:
            def grouped(col):
                rows = conn.execute(
                    select(col, func.count()).where(recent).group_by(col).order_by(func.count().desc())
                )
                return {str(k): n for k, n in rows if k is not None}

            day = func.date(checks.c.created_at)
            day_counts = {
                str(d): n for d, n in conn.execute(select(day, func.count()).where(recent).group_by(day))
            }

            return {
                "days": days,
                "total": sum(grouped(checks.c.verdict).values()),
                "by_verdict": grouped(checks.c.verdict),
                "by_scam_type": grouped(checks.c.scam_type),
                "by_source": grouped(checks.c.source),
                "by_country": grouped(checks.c.country),
                "feedback": {
                    "helpful": conn.scalar(select(func.count()).where(recent, checks.c.vote == 1)) or 0,
                    "wrong": conn.scalar(select(func.count()).where(recent, checks.c.vote == -1)) or 0,
                },
                "per_day": dict(sorted(day_counts.items())),
            }


def build_store(url: str | None) -> Store | None:
    if not url:
        return None
    try:
        return Store(url)
    except SQLAlchemyError as e:
        # A database problem must not take the checker down.
        log.error("store: database unavailable (%s); stats and feedback are off", type(e).__name__)
        return None
