from datetime import date
from app.extensions import db
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .payroll_runs import PayrollRun

# IRS audit trail
# FUTA wage base tracking
# Quarterly summaries
# COGS labor calculation over time

class Paycheck(db.Model):
    __tablename__ = "paychecks"

    id: Mapped[int] = mapped_column(primary_key=True)
    payroll_run_id: Mapped[int] = mapped_column(ForeignKey("payroll_runs.id"), nullable=False)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), nullable=False)
    wages: Mapped[float] = mapped_column(nullable=False)
    futa_tax: Mapped[float] = mapped_column(nullable=False)
    social_security_tax: Mapped[float] = mapped_column(nullable=False)
    medicare_tax: Mapped[float] = mapped_column(nullable=False)
    additional_medicare_tax: Mapped[float] = mapped_column(nullable=False)
    total_fica_tax: Mapped[float] = mapped_column(nullable=False)
    ytd_wages_after: Mapped[float] = mapped_column(nullable=False)
    quarter: Mapped[int] = mapped_column(nullable=False)
    payroll_run: Mapped["PayrollRun"] = relationship("PayrollRun", back_populates="paychecks",foreign_keys=[payroll_run_id]) # Relationship to PayrollRun
