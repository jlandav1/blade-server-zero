# app/models/supply.py
from __future__ import annotations
from typing import List, TYPE_CHECKING, Optional
from app.extensions import db
from sqlalchemy.orm import Mapped, mapped_column, relationship



if TYPE_CHECKING:
    from .task_supplies import TaskSupply


class Supply(db.Model):
    __tablename__ = "supplies"

    # ---------------- Primary ----------------
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True, autoincrement=True)
    # ---------------- Core ----------------
    name: Mapped[str] = mapped_column(db.String(50), nullable=False)
    quantity: Mapped[float] = mapped_column(db.Float, nullable=False, default=0.0)
    unit: Mapped[str] = mapped_column(db.String(20), nullable=False, default="unit")
    cost_per_unit: Mapped[float] = mapped_column(db.Float, nullable=False, default=0.0)
    # ---------------- Relationships ----------------
    task_usages: Mapped[List["TaskSupply"]] = relationship("TaskSupply", back_populates="supply", cascade="all, delete-orphan")
    # ---------------- Constraints ----------------
    __table_args__ = (db.CheckConstraint("quantity >= 0", name="ck_supply_quantity_non_negative"), db.CheckConstraint("cost_per_unit >= 0", name="ck_supply_cost_non_negative"))


    # ---------------- Convenience ----------------
    def total_cost(self) -> float:
        return self.quantity * self.cost_per_unit

    def consume(self, amount: float) -> float:
        """
        Consume inventory and return cost of consumed amount.
        """
        if amount > self.quantity:
            raise ValueError(f"Not enough {self.name} in inventory")

        self.quantity -= amount
        return amount * self.cost_per_unit

    def __repr__(self) -> str:
        return f"<Supply {self.name} ({self.quantity} {self.unit})>"
    