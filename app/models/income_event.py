from app.extensions import db
from datetime import date as dt_date
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey

# How gross income actually happens.
# gross_income cannot be inferred from gigs alone
# Partial payments, refunds, adjustments

class IncomeEvent(db.Model):
    __tablename__ = "income_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    corporation_id: Mapped[int] = mapped_column(ForeignKey("corporations.id"), nullable=False)
    gig_id: Mapped[int] = mapped_column(ForeignKey("gigs.id"), nullable=False)
    amount: Mapped[float] = mapped_column(nullable=False)
    date: Mapped[dt_date] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(db.String(255))

