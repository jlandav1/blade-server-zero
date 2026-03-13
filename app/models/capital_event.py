from app.extensions import db
from datetime import date as dt_date
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, CheckConstraint

# Tracks debt/equity changes over time.
class CapitalEvent(db.Model):
    __tablename__ = "capital_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    corporation_id: Mapped[int] = mapped_column(ForeignKey("corporations.id"), nullable=False)
    type: Mapped[str] = mapped_column(db.String(10), CheckConstraint("type IN ('debt','equity')"), nullable=False,)
    amount: Mapped[float] = mapped_column(nullable=False)
    date: Mapped[dt_date] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(db.String(255))