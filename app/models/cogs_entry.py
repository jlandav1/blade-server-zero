from app.extensions import db
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, CheckConstraint

# Tracks each component contributing to COGS.
class COGSEntry(db.Model):
    __tablename__ = "cogs_entries"
    id: Mapped[int] = mapped_column(primary_key=True)
    corporation_id: Mapped[int] = mapped_column(ForeignKey("corporations.id"), nullable=False)
    gig_id: Mapped[Optional[int]] = mapped_column(ForeignKey("gigs.id"), nullable=True)
    period: Mapped[str] = mapped_column(db.String(20), CheckConstraint("period IN ('monthly','quarterly','annual')"), nullable=False)
    raw_materials: Mapped[float] = mapped_column(default=0.0)
    labor_costs: Mapped[float] = mapped_column(default=0.0)
    overhead: Mapped[float] = mapped_column(default=0.0)
    other_costs: Mapped[float] = mapped_column(default=0.0)
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow, nullable=False)

