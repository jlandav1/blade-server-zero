from app.extensions import db
from datetime import date as dt_date
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, CheckConstraint

# Actual hours worked per gig.
class EmployeeGigHours(db.Model):
    __tablename__ = "employee_gig_hours"
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), primary_key=True)
    gig_id: Mapped[int] = mapped_column(ForeignKey("gigs.id"), primary_key=True)
    date: Mapped[dt_date] = mapped_column(primary_key=True)
    hours_worked: Mapped[float] = mapped_column(nullable=False)

