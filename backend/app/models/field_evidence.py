from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.base import (
    Base,
    UUIDPrimaryKeyMixin,
    TimestampMixin,
)


class FieldEvidence(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "field_evidence"

    __table_args__ = (
        CheckConstraint(
            "page_number >= 1",
            name="positive_page_number",
        ),
        CheckConstraint(
            "confidence IN ('high', 'medium', 'low', 'unknown')",
            name="valid_confidence",
        ),
    )

    accident_id: Mapped[UUID] = mapped_column(
        ForeignKey("accident_records.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )

    field_name: Mapped[str] = mapped_column(
        String(100), index=True, nullable=False
    )

    page_number: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    source_text: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    extraction_method: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    confidence: Mapped[str] = mapped_column(
        String(20), default="unknown"
    )

    verified: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )