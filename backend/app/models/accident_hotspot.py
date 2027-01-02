from datetime import date

from geoalchemy2 import Geometry
from geoalchemy2.elements import WKBElement
from sqlalchemy import (
    CheckConstraint,
    Date,
    Float,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.base import (
    Base,
    UUIDPrimaryKeyMixin,
    TimestampMixin,
)


class AccidentHotspot(
    UUIDPrimaryKeyMixin,
    TimestampMixin,
    Base,
):
    __tablename__ = "accident_hotspots"

    __table_args__ = (
        CheckConstraint(
            "accident_count >= 1",
            name="positive_accident_count",
        ),
        CheckConstraint(
            "risk_score BETWEEN 0 AND 100",
            name="valid_risk_score",
        ),
        CheckConstraint(
            "period_end >= period_start",
            name="valid_analysis_period",
        ),
        CheckConstraint(
            "radius_meters >= 0",
            name="valid_radius",
        ),
    )

    name: Mapped[str | None] = mapped_column(String(255))

    center: Mapped[WKBElement] = mapped_column(
        Geometry(
            geometry_type="POINT",
            srid=4326,
            spatial_index=True,
        ),
        nullable=False,
    )

    accident_count: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    risk_score: Mapped[float | None] = mapped_column(Float)

    risk_level: Mapped[str | None] = mapped_column(
        String(30), index=True
    )

    radius_meters: Mapped[float | None] = mapped_column(Float)

    period_start: Mapped[date] = mapped_column(
        Date, nullable=False
    )

    period_end: Mapped[date] = mapped_column(
        Date, nullable=False
    )

    algorithm: Mapped[str] = mapped_column(
        String(50), default="DBSCAN"
    )