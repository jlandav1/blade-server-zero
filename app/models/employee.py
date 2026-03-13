from __future__ import annotations
from typing import Optional, TYPE_CHECKING, List, Dict
from datetime import date
from app.extensions import db
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey

if TYPE_CHECKING:
    from .task import Task
    from .gig import Gig


class Employee(db.Model):
    __tablename__ = "employees"
    # ---------------- Primary ----------------
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[str] = mapped_column(db.String(20), unique=True, nullable=False)
    # ---------------- Personal ----------------
    first_name: Mapped[str] = mapped_column(db.String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(db.String(50), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(db.Date, nullable=False)
    gender: Mapped[str] = mapped_column(db.String(20), default="")
    marital_status: Mapped[str] = mapped_column(db.String(20), default="")
    nationality: Mapped[str] = mapped_column(db.String(50), default="")
    social_security_number: Mapped[str] = mapped_column(db.String(30), default="")
    # ---------------- Contact ----------------
    address: Mapped[str] = mapped_column(db.String(255), default="")
    phone_number: Mapped[str] = mapped_column(db.String(20), default="")
    email: Mapped[str] = mapped_column(db.String(120), default="")
    emergency_contact: Mapped[Dict[str, str]] = mapped_column(db.JSON, default=dict)
    # ---------------- Employment ----------------
    job_title: Mapped[str] = mapped_column(db.String(50), default="")
    department: Mapped[str] = mapped_column(db.String(50), default="")
    manager_id: Mapped[Optional[int]] = mapped_column(db.Integer, ForeignKey("employees.id"), nullable=True)
    
    employment_type: Mapped[str] = mapped_column(db.String(20), default="full-time")  # full-time, part-time, contract
    start_date: Mapped[Optional[date]] = mapped_column(db.Date)
    end_date: Mapped[Optional[date]] = mapped_column(db.Date)
    status: Mapped[str] = mapped_column(db.String(20), default="active")  # active, inactive, terminated
    # ---------------- Compensation ----------------
    salary: Mapped[float] = mapped_column(db.Float, default=0.0, nullable=False)
    fringe_benefits_rate: Mapped[float] = mapped_column(db.Float, default=0.25)
    # ---------------- Work / Performance ----------------
    work_hours: Mapped[int] = mapped_column(db.Integer, default=40)
    work_weeks: Mapped[int] = mapped_column(db.Integer, default=48)
    time_off_balance: Mapped[Dict[str, float]] = mapped_column(db.JSON, default=dict)
    certifications: Mapped[List[str]] = mapped_column(db.JSON, default=list)
    skills: Mapped[List[str]] = mapped_column(db.JSON, default=list)
    # ---------------- Relationships ----------------
    gigs: Mapped[List["Gig"]] = relationship("Gig", secondary="gig_employee", back_populates="persons")
    tasks: Mapped[List["Task"]] = relationship("Task", secondary="task_employee", back_populates="assigned_persons")
    



    # ---------------- Convenience Methods ----------------
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
    def age(self) -> int:
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day)
            < (self.date_of_birth.month, self.date_of_birth.day)
        )
    def is_active(self) -> bool:
        return self.status.lower() == "active"
    # ---------------- Cost Calculation ----------------
    def calculate_employee_cost(
        self,
        shift_hours: int = 8,
        weekly_shifts: int = 5,
        annual_work_weeks: int = 48,
        fringe_benefits_rate: Optional[float] = None,
    ) -> Dict[str, float]:

        rate = (
            fringe_benefits_rate
            if fringe_benefits_rate is not None
            else self.fringe_benefits_rate
        )

        days_per_year = weekly_shifts * annual_work_weeks
        annual_cost = self.salary + (self.salary * rate)
        daily_cost = annual_cost / days_per_year
        hourly_cost = daily_cost / shift_hours

        return {
            "annual_cost": annual_cost,
            "daily_cost": daily_cost,
            "hourly_cost": hourly_cost,
            "shift_cost": hourly_cost * shift_hours,
        }

    # ---------------- Action Methods ----------------
    def update_time_off(self, category: str, hours: float) -> None:
        self.time_off_balance[category] = (
            self.time_off_balance.get(category, 0.0) + hours
        )

    def assign_device(self, device_name: str) -> None:
        devices = self.__dict__.setdefault("devices", [])
        if device_name not in devices:
            devices.append(device_name)

    def assign_project(self, project_name: str) -> None:
        projects = self.__dict__.setdefault("projects", [])
        if project_name not in projects:
            projects.append(project_name)

    def __repr__(self) -> str:
        return f"<Employee {self.employee_id} | {self.full_name()}>"
    


