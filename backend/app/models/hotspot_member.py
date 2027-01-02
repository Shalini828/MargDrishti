from uuid import UUID

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.base import Base, TimestampMixin


class HotspotMember(TimestampMixin, Base):
    __tablename__ = "hotspot_members"

    hotspot_id: Mapped[UUID] = mapped_column(
        ForeignKey("accident_hotspots.id", ondelete="CASCADE"),
        primary_key=True,
    )

    accident_id: Mapped[UUID] = mapped_column(
        ForeignKey("accident_records.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )