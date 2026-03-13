from app.extensions import db
from datetime import date
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, UniqueConstraint

# 1120-W compatible storage.
class TaxEstimate(db.Model):
    __tablename__ = "tax_estimates"

    id: Mapped[int] = mapped_column(primary_key=True)
    corporation_id: Mapped[int] = mapped_column(ForeignKey("corporations.id"), nullable=False)
    year: Mapped[int] = mapped_column(nullable=False)
    taxable_income: Mapped[float] = mapped_column(nullable=False)
    federal_tax: Mapped[float] = mapped_column(nullable=False)
    state_tax: Mapped[float] = mapped_column(nullable=False)
    credits_applied: Mapped[float] = mapped_column(default=0.0)
    total_tax: Mapped[float] = mapped_column(nullable=False)
    __table_args__ = (UniqueConstraint("corporation_id", "year", name="uq_tax_estimate_year"),)

