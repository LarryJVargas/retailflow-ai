
from datetime import date

from sqlalchemy import CheckConstraint, Date, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AIUsage(Base):
    """Persistent global daily Gemini usage counter."""

    __tablename__ = "ai_usage"

    __table_args__ = (
        CheckConstraint(
            "request_count >= 0",
            name="ck_ai_usage_request_count",
        ),
    )

    usage_date: Mapped[date] = mapped_column(
        Date,
        primary_key=True,
    )

    request_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
