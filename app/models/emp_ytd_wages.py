from app.extensions import db
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey

class EmployeeYTDWages(db.Model):
    __tablename__ = "employee_ytd_wages"
    
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), primary_key=True)
    year: Mapped[int] = mapped_column(primary_key=True)
    ytd_wages: Mapped[float] = mapped_column(nullable=False)
