# app/models/tool.py
from __future__ import annotations
from typing import Optional, TYPE_CHECKING, List
from app.extensions import db
from sqlalchemy.orm import Mapped, mapped_column, MappedColumn, relationship


if TYPE_CHECKING:
    from .task import Task
    from .gig import Gig
    from .task_supplies import TaskSupply

class Tool(db.Model):
    __tablename__ = "tools"

    # ---------------- Primary ----------------
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True, autoincrement=True)
    # ---------------- Core ----------------
    name: Mapped[str] = mapped_column(db.String(50), nullable=False)
    quantity: Mapped[int] = mapped_column(db.Integer, nullable=False, default=1)  # type: ignore
    cost_per_unit: Mapped[float] = mapped_column(db.Float, nullable=False, default=0.0)  # type: ignore
    useful_life_years: Mapped[float] = mapped_column(db.Float, nullable=False, default=1.0)  # type: ignore
    # ---------------- Relationships ----------------
    # Tasks where the tool is used (cost allocation)
    tasks: Mapped[List["Task"]] = relationship("Task", secondary="task_tool", back_populates="tools")
    # Gigs that own / include this tool
    gigs: Mapped[List["Gig"]] = relationship("Gig", secondary="gig_tool", back_populates="tools")
    # ---------------- Constraints ----------------
    __table_args__ = (db.CheckConstraint("quantity > 0", name="ck_tool_quantity_positive"), db.CheckConstraint("cost_per_unit >= 0", name="ck_tool_cost_non_negative"), db.CheckConstraint("useful_life_years > 0", name="ck_tool_life_positive"))


    # ---------------- Cost Logic ----------------
    def annual_depreciation(self) -> float:
        """
        Straight-line depreciation.
        """
        assert self.cost_per_unit is not None
        assert self.quantity is not None
        assert self.useful_life_years is not None

        total_cost = self.cost_per_unit * self.quantity
        return total_cost / self.useful_life_years

    def allocate_cost(self, fraction: float = 1.0) -> float:
        """
        Allocate a fraction of the annual depreciation cost.
        Useful for per-task or per-gig costing.
        """
        return self.annual_depreciation() * fraction

    # ---------------- Convenience ----------------
    def __repr__(self) -> str:
        return f"<Tool {self.name} (qty={self.quantity}, cost/unit={self.cost_per_unit})>"
    

# class Tool(db.Model):
    __tablename__ = "tools"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(db.String(50))
    quantity: Mapped[Optional[int]]= mapped_column(db.Integer)
    cost_per_unit: Mapped[Optional[float]] = mapped_column(db.Float)
    useful_life_years: Mapped[Optional[float]] = mapped_column(db.Float)