from app.extensions import db
from datetime import date
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, CheckConstraint

# Quarterly estimated payments.
class TaxInstallment(db.Model):
    __tablename__ = "tax_installments"

    tax_estimate_id: Mapped[int] = mapped_column(ForeignKey("tax_estimates.id"), primary_key=True)
    quarter: Mapped[int] = mapped_column(CheckConstraint("quarter BETWEEN 1 AND 4"), primary_key=True) # Positional first and keywords last)
    amount_due: Mapped[float] = mapped_column(nullable=False)
    amount_paid: Mapped[float] = mapped_column(default=0.0)
    paid_date: Mapped[Optional[date]]

