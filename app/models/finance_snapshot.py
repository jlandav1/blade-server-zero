from app.extensions import db
from sqlalchemy.orm import Mapped, mapped_column, relationship, foreign
from datetime import datetime
from sqlalchemy import ForeignKey, and_, extract

from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from .paychecks import Paycheck
    from .payroll_runs import PayrollRun

# Immutable historical financial state.
class FinancialSnapshot(db.Model):
    __tablename__ = "financial_snapshots"

    corporation_id: Mapped[int] = mapped_column(ForeignKey("corporations.id"), primary_key=True)
    period: Mapped[str] = mapped_column(db.String(20), primary_key=True)
    # Financial facts
    gross_income: Mapped[float] = mapped_column(nullable=False)
    cogs: Mapped[float] = mapped_column(nullable=False)
    salaries: Mapped[float] = mapped_column(nullable=False)  # payroll/wages
    operating_expenses: Mapped[float] = mapped_column(nullable=False)
    taxable_income: Mapped[float] = mapped_column(nullable=False)
    net_income: Mapped[float] = mapped_column(nullable=False)
    # Audit & provenance
    computed_at: Mapped[datetime] = mapped_column(db.DateTime, nullable=False, server_default=db.func.now())
    computed_by: Mapped[str] = mapped_column(db.String(64), nullable=False)
    source_row_counts: Mapped[dict] = mapped_column(db.JSON, nullable=False)
    paychecks: Mapped[List["Paycheck"]] = relationship("Paycheck", primaryjoin="and_(FinancialSnapshot.corporation_id == foreign(Paycheck.payroll_run_id), " "extract('quarter', FinancialSnapshot.period) == foreign(Paycheck.quarter))", viewonly=True)
    
    __table_args__ = (
        db.CheckConstraint("gross_income >= 0", name="chk_financial_snapshots_gross_income_non_negative"),
        db.CheckConstraint("salaries >= 0", name="chk_financial_snapshots_salaries_non_negative")
    )