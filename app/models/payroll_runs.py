from datetime import date
from app.extensions import db
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, CheckConstraint
from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from .paychecks import Paycheck

# One payroll execution (weekly/biweekly/etc.)
class PayrollRun(db.Model):
    __tablename__ = "payroll_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    corporation_id: Mapped[int] = mapped_column(ForeignKey("corporations.id"), nullable=False)
    period_start: Mapped[date] = mapped_column(nullable=False)
    period_end: Mapped[date] = mapped_column(nullable=False)
    run_date: Mapped[date] = mapped_column(nullable=False)
    quarter: Mapped[int] = mapped_column(db.Integer, CheckConstraint("quarter BETWEEN 1 AND 4"), nullable=False)
    paychecks: Mapped[List["Paycheck"]] = relationship("Paycheck", back_populates="payroll_run", foreign_keys="[Paycheck.payroll_run_id]") # Correct relationship to Paycheck
