# app/models/task.py
from __future__ import annotations
from typing import Optional
from typing import TYPE_CHECKING, List
from app.extensions import db
from sqlalchemy.orm import Mapped, mapped_column, relationship


if TYPE_CHECKING:
    from .task_group import TaskGroup
    from .employee import Employee
    from .tool import Tool
    from .supply import Supply
    from .task_supplies import TaskSupply
    from .gig import Gig

from .taskgroup_task import taskgroup_task

class Task(db.Model):
    __tablename__ = "tasks"
    # ---------------- Primary ----------------
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True, autoincrement=True)
    # ---------------- Core ----------------
    name: Mapped[str] = mapped_column(db.String(100), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(db.Integer, nullable=False)
    task_type: Mapped[str] = mapped_column(db.String(50), nullable=False, default="general")
    # ---------------- Relationships ----------------
    # Employees
    assigned_persons: Mapped[List["Employee"]] = relationship("Employee", secondary="task_employee", back_populates="tasks")
    # Task groups
    task_groups: Mapped[List["TaskGroup"]] = relationship("TaskGroup", secondary=taskgroup_task, back_populates="tasks")
    # Tools
    tools: Mapped[List["Tool"]] = relationship("Tool", secondary="task_tool", back_populates="tasks")
    # Task Supplies Used
    task_supplies: Mapped[List["TaskSupply"]] = relationship("TaskSupply", back_populates="task", cascade="all, delete-orphan")
    gig_id: Mapped[int] = mapped_column(db.Integer, db.ForeignKey("gigs.id", ondelete="CASCADE"), nullable=False)
    # Relationship back to Gig
    gig: Mapped["Gig"] = relationship("Gig", back_populates="tasks", passive_deletes=True)
    # ---------------- Constraints ----------------
    __table_args__ = (db.CheckConstraint("duration_minutes >= 0", name="ck_task_duration_non_negative"),)


    # ---------------- Time ----------------
    def duration_hours(self, multiplier: float = 1.0) -> float:
        """
        Convert minutes to hours and apply optional multiplier.
        """
        return (self.duration_minutes / 60.0) * multiplier

    # ---------------- Supplies ----------------
    def supplies_cost(self) -> float:
        return sum(
            ts.quantity_used * ts.supply.cost_per_unit
            for ts in self.task_supplies
        )
    
    def consume_supplies(self) -> float:
        """
        Consume supplies when task is executed.
        """
        cost = 0.0
        for ts in self.task_supplies:  # ts is a TaskSupply
            cost += ts.supply.consume(ts.quantity_used)
        return cost
    
    # ---------------- Tools ----------------
    def tools_cost(self, fraction_per_task: float = 1.0) -> float:
        """
        Sum up cost of tools used in this task.
        """
        return sum(tool.allocate_cost(fraction_per_task) for tool in self.tools)

    # ---------------- Convenience ----------------
    def __repr__(self) -> str:
        return f"<Task {self.name} ({self.task_type})>"
    
    
