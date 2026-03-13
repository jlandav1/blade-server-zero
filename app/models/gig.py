# app/models/gig.py
from __future__ import annotations
from app.extensions import db
from typing import Optional, List, Dict, TYPE_CHECKING
from sqlalchemy.orm import Session, Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from datetime import date

if TYPE_CHECKING:
    from .task import Task
    from .employee import Employee
    from .tool import Tool
    from .corporation import Corporation

class Gig(db.Model):
    __tablename__ = "gigs"
    # ---------------- Primary ----------------
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True, autoincrement=True)
    # ---------------- Core Info ----------------
    name: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.String(255))
    organization: Mapped[str] = mapped_column(db.String(50), nullable=False)
    environment: Mapped[str] = mapped_column(db.String(50), nullable=False)
    # ---------------- Financial ----------------
    revenue: Mapped[float] = mapped_column(db.Float, default=0.0, nullable=False)

    pay_rate: Mapped[float] = mapped_column(nullable=False)
    start_date: Mapped[date] = mapped_column(nullable=False)
    end_date: Mapped[date] = mapped_column(nullable=False)

    # ---------------- Foreign Key ----------------
    corporation_id: Mapped[int] = mapped_column(db.Integer, ForeignKey("corporations.id", ondelete="CASCADE"), nullable=False)
    # ---------------- Relationships ----------------
    corporation: Mapped["Corporation"] = relationship("Corporation", back_populates="gigs", passive_deletes=True)  # Ensures cascading deletes work correctly
    tasks: Mapped[List["Task"]] = relationship("Task", back_populates="gig", cascade="all, delete-orphan", passive_deletes=True)
    tools: Mapped[List["Tool"]] = relationship("Tool", secondary="gig_tool", back_populates="gigs", passive_deletes=True)
    persons: Mapped[List["Employee"]] = relationship("Employee", secondary="gig_employee", back_populates="gigs", passive_deletes=True)
    # ---------------- Convenience ----------------
    def __repr__(self) -> str:
        return f"<Gig {self.name} | Revenue={self.revenue}>"


def create_gig(session: Session, name: str, description: str, pay_rate: float) -> Gig:
    gig = Gig(name=name, description=description, pay_rate=pay_rate) # type: ignore
    session.add(gig)
    session.commit()
    return gig

def get_gig_by_id(session: Session, gig_id: int) -> Gig | None:
    return session.query(Gig).filter_by(id=gig_id).first()

def update_gig(session: Session, gig_id: int, name: str | None = None, description: str | None = None, pay_rate: float | None = None) -> Gig | None:
    gig = get_gig_by_id(session, gig_id)
    if gig:
        if name:
            gig.name = name
        if description:
            gig.description = description
        if pay_rate is not None:
            gig.pay_rate = pay_rate
        session.commit()
    return gig

def delete_gig(session: Session, gig_id: int) -> bool:
    gig = get_gig_by_id(session, gig_id)
    if gig:
        session.delete(gig)
        session.commit()
        return True
    return False
