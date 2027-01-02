from uuid import UUID

from geoalchemy2 import Geometry
from geoalchemy2.elements import WKBElement
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Float,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.base import (
    Base,
    UUIDPrimaryKeyMixin,
    TimestampMixin,
)


class GeocodingResult(
    UUIDPrimaryKeyMixin,
    TimestampMixin,
    Base,
):
    __tablename__ = "geocoding_results"

    __table_args__ = (
        CheckConstraint(
            "confidence BETWEEN 0 AND 1",
            name="valid_confidence",
        ),
    )

    accident_id: Mapped[UUID] = mapped_column(
        ForeignKey("accident_records.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    original_location: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    formatted_address: Mapped[str | None] = mapped_column(Text)

    location: Mapped[WKBElement | None] = mapped_column(
        Geometry(
            geometry_type="POINT",
            srid=4326,
            spatial_index=True,
        )
    )

    provider: Mapped[str | None] = mapped_column(String(100))

    confidence: Mapped[float | None] = mapped_column(Float)

    status: Mapped[str] = mapped_column(
        String(30), default="pending", index=True
    )

    verified: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )