from datetime import date, time
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Integer,
    String,
    Text,
    Time,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.base import (
    Base,
    UUIDPrimaryKeyMixin,
    TimestampMixin,
)


class AccidentRecord(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "accident_records"

    __table_args__ = (
        CheckConstraint(
            "deaths >= 0",
            name="nonnegative_deaths",
        ),
        CheckConstraint(
            "injuries >= 0",
            name="nonnegative_injuries",
        ),
        CheckConstraint(
            "victim_age BETWEEN 0 AND 120",
            name="valid_victim_age",
        ),
        CheckConstraint(
            "verification_status IN "
            "('pending', 'verified', 'rejected')",
            name="valid_verification_status",
        ),
    )

    fir_id: Mapped[UUID] = mapped_column(
        ForeignKey("fir_documents.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    fir_number: Mapped[str | None] = mapped_column(
        String(100), index=True
    )

    police_station: Mapped[str | None] = mapped_column(
        String(255)
    )

    accident_date: Mapped[date | None] = mapped_column(
        Date, index=True
    )

    accident_time: Mapped[time | None] = mapped_column(Time)

    accident_location: Mapped[str | None] = mapped_column(Text)

    vehicle_types: Mapped[list | None] = mapped_column(JSONB)

    victim_age: Mapped[int | None] = mapped_column(Integer)

    victim_gender: Mapped[str | None] = mapped_column(String(30))

    severity: Mapped[str | None] = mapped_column(
        String(30), index=True
    )

    deaths: Mapped[int | None] = mapped_column(Integer)

    injuries: Mapped[int | None] = mapped_column(Integer)

    legal_sections: Mapped[list | None] = mapped_column(JSONB)

    description: Mapped[str | None] = mapped_column(Text)

    verification_status: Mapped[str] = mapped_column(
        String(20),
        default="pending",
        index=True,
        nullable=False,
    )

    extraction_payload: Mapped[dict] = mapped_column(
        JSONB, default=dict, nullable=False
    )