from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.base import (
    Base,
    UUIDPrimaryKeyMixin,
    TimestampMixin,
)


class VerificationHistory(
    UUIDPrimaryKeyMixin,
    TimestampMixin,
    Base,
):
    __tablename__ = "verification_history"

    __table_args__ = (
        CheckConstraint(
            "action IN ('confirmed', 'corrected', "
            "'cleared', 'approved', 'rejected')",
            name="valid_action",
        ),
    )

    accident_id: Mapped[UUID] = mapped_column(
        ForeignKey("accident_records.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    field_name: Mapped[str | None] = mapped_column(
        String(100)
    )

    previous_value: Mapped[dict | list | str | int | None] = (
        mapped_column(JSONB(none_as_null=True))
    )

    corrected_value: Mapped[dict | list | str | int | None] = (
        mapped_column(JSONB(none_as_null=True))
    )

    action: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    reviewer_id: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    reason: Mapped[str] = mapped_column(
        Text, nullable=False
    )