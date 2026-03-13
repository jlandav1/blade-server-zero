from app.extensions import db
from datetime import date
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey

# Overhead & Operating Expenses
class OverheadEntry(db.Model):
    __tablename__ = "overhead_entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    corporation_id: Mapped[int] = mapped_column(ForeignKey("corporations.id"), nullable=False)
    period_start: Mapped[date] = mapped_column(nullable=False)
    period_end: Mapped[date] = mapped_column(nullable=False)
    rent_mortgage: Mapped[float] = mapped_column(default=0.0)
    salaries: Mapped[float] = mapped_column(default=0.0)
    utilities: Mapped[float] = mapped_column(default=0.0)
    insurance: Mapped[float] = mapped_column(default=0.0)
    marketing: Mapped[float] = mapped_column(default=0.0)
    professional_fees: Mapped[float] = mapped_column(default=0.0)
    office_supplies: Mapped[float] = mapped_column(default=0.0)
