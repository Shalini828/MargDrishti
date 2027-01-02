from sqlalchemy import CheckConstraint, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.base import (
    Base,
    UUIDPrimaryKeyMixin,
    TimestampMixin,
)


class FIRDocument(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "fir_documents"

    __table_args__ = (
        CheckConstraint(
            "total_pages >= 1",
            name="positive_pages",
        ),
        CheckConstraint(
            "processing_status IN "
            "('pending', 'processing', 'review_required', "
            "'non_accident', 'uncertain', 'incomplete', 'failed')",
            name="valid_processing_status",
        ),
    )

    filename: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    file_hash: Mapped[str] = mapped_column(
        String(64), unique=True, nullable=False
    )

    total_pages: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    language: Mapped[str | None] = mapped_column(
        String(20)
    )

    classification: Mapped[str | None] = mapped_column(
        String(30), index=True
    )

    processing_status: Mapped[str] = mapped_column(
        String(30), default="pending", index=True
    )

    processing_metadata: Mapped[dict] = mapped_column(
        JSONB, default=dict, nullable=False
    )

    warnings: Mapped[list] = mapped_column(
        JSONB, default=list, nullable=False
    )

    error_message: Mapped[str | None] = mapped_column(Text)