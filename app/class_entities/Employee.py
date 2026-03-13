from datetime import date
from typing import List, Dict, Optional
from basic_conversions import HelperClass


class Employee:
    """
    Represents an employee record with safe defaults for all attributes.
    """

    def __init__(
        self,
        employee_id: str,
        first_name: str,
        last_name: str,
        date_of_birth: date,
        salary: float = 0.0,  # Always a float, never None
        gender: str = "",
        marital_status: str = "",
        nationality: str = "",
        social_security_number: str = "",
        address: str = "",
        phone_number: str = "",
        email: str = "",
        emergency_contact: Optional[Dict[str, str]] = None,
        job_title: str = "",
        department: str = "",
        manager_id: str = "",
        employment_type: str = "full-time",
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        status: str = "active",
        work_hours: int = 40,
        work_weeks: int = 48,
        time_off_balance: Optional[Dict[str, float]] = None,
        certifications: Optional[List[str]] = None,
        skills: Optional[List[str]] = None,
        fringe_benefits_rate: float = 0.25,  # e.g., 25% benefits
    ):
        # ---------------- Personal ----------------
        self.employee_id = employee_id
        self.first_name = first_name
        self.last_name = last_name
        self.date_of_birth = date_of_birth
        self.gender = gender
        self.marital_status = marital_status
        self.nationality = nationality
        self.social_security_number = social_security_number

        # ---------------- Contact ----------------
        self.address = address
        self.phone_number = phone_number
        self.email = email
        self.emergency_contact: Dict[str, str] = emergency_contact or {}

        # ---------------- Employment ----------------
        self.job_title = job_title
        self.department = department
        self.manager_id = manager_id
        self.employment_type = employment_type
        self.start_date = start_date
        self.end_date = end_date
        self.status = status or "inactive"

        # ---------------- Compensation ----------------
        self.salary = salary
        self.fringe_benefits_rate = fringe_benefits_rate

        # ---------------- Work / Performance ----------------
        self.work_hours = work_hours
        self.work_weeks =work_weeks
        self.time_off_balance: Dict[str, float] = time_off_balance or {}
        self.certifications: List[str] = certifications or []
        self.skills: List[str] = skills or []

    # ---------------- Convenience Methods ----------------
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def age(self) -> int:
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )

    def is_active(self) -> bool:
        return (self.status or "").lower() == "active"

    def calculate_employee_cost(
        self,
        shift_hours: int = 8,
        weekly_shifts: int = 5,
        annual_work_weeks: int = 48,
        fringe_benefits_rate: Optional[float] = None  # Optional override
    ) -> Dict[str, float]:
        """
        Calculate employee costs: daily, per shift, annual.
        Can override the instance fringe_benefits_rate temporarily.
        """
        rate = fringe_benefits_rate if fringe_benefits_rate is not None else self.fringe_benefits_rate

        days_per_year = weekly_shifts * annual_work_weeks
        annual_cost = (self.salary * rate) + self.salary
        daily_cost = annual_cost / days_per_year
        cost_per_hour = daily_cost / shift_hours
        cost_per_shift = cost_per_hour * shift_hours

        return {
            "annual_cost": annual_cost,
            "daily_cost": daily_cost,
            "hourly_cost": cost_per_hour,
            "shift_cost": cost_per_shift
        }
    # ---------------- Action Methods ----------------
    def update_time_off(self, category: str, hours: float) -> None:
        """
        Add or subtract hours from a specific time-off category.
        """
        if category in self.time_off_balance:
            self.time_off_balance[category] += hours
        else:
            self.time_off_balance[category] = hours

    def assign_device(self, device_name: str) -> None:
        """
        Assign a device or tool to this employee.
        """
        if not hasattr(self, "devices"):
            self.devices: List[str] = []
        if device_name not in self.devices:
            self.devices.append(device_name)

    def assign_project(self, project_name: str) -> None:
        """
        Assign a project or gig to this employee.
        """
        if not hasattr(self, "projects"):
            self.projects: List[str] = []
        if project_name not in self.projects:
            self.projects.append(project_name)