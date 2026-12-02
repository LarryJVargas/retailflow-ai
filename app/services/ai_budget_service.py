
"""Persistent daily Gemini request budget."""

import logging
from datetime import date, datetime, timezone

from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.ai_usage import AIUsage


logger = logging.getLogger(__name__)


def get_current_usage_date() -> date:
    """Return the current UTC date."""
    return datetime.now(timezone.utc).date()


def reserve_ai_request(db: Session) -> bool:
    """Atomically reserve one Gemini request in demo mode."""
    settings = get_settings()

    if not settings.demo_mode:
        return True

    daily_limit = settings.demo_ai_daily_limit

    if daily_limit <= 0:
        return False

    try:
        dialect = db.get_bind().dialect.name

        if dialect == "postgresql":
            insert_fn = pg_insert
        elif dialect == "sqlite":
            insert_fn = sqlite_insert
        else:
            logger.warning(
                "Unsupported database for AI budget."
            )
            return False

        statement = insert_fn(AIUsage).values(
            usage_date=get_current_usage_date(),
            request_count=1,
        )

        statement = statement.on_conflict_do_update(
            index_elements=[AIUsage.usage_date],
            set_={
                "request_count": AIUsage.request_count + 1,
            },
            where=AIUsage.request_count < daily_limit,
        ).returning(AIUsage.request_count)

        result = db.execute(statement).scalar_one_or_none()

        # Persist the reservation before calling Gemini.
        db.commit()

        if result is None:
            logger.info("Daily Gemini budget exhausted.")
            return False

        return True

    except SQLAlchemyError as exc:
        db.rollback()

        logger.warning(
            "AI budget reservation failed (%s).",
            type(exc).__name__,
        )

        return False
