from app.extensions import db
from datetime import date
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey

# Normalization given expenses repeat monthly.
class MonthlyExpense(db.Model):
    __tablename__ = "monthly_expenses"
    
    corporation_id: Mapped[int] = mapped_column(ForeignKey("corporations.id"), primary_key=True)
    month: Mapped[date] = mapped_column(primary_key=True)
    rent: Mapped[float] = mapped_column(default=0.0)
    utilities: Mapped[float] = mapped_column(default=0.0)
    insurance: Mapped[float] = mapped_column(default=0.0)
