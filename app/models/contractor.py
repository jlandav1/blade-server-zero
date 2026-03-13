from __future__ import annotations
from typing import TYPE_CHECKING
from app.extensions import db
from sqlalchemy.orm import Session, Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from .gig import Gig

class Contractor(db.Model):
    __tablename__ = 'contractors'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(db.String(100), nullable=False)
    email: Mapped[str] = mapped_column(db.String(150), nullable=False, unique=True)
    phone: Mapped[str] = mapped_column(db.String(20), nullable=False)

    gigs: Mapped[list["Gig"]] = relationship(
        'Gig',
        secondary='contractor_gigs',
        back_populates='contractors'
    )

def create_contractor(session: Session, name: str, email: str) -> Contractor: 
    contractor = Contractor(name=name, email=email) # type: ignore
    session.add(contractor)
    session.commit()
    return contractor

def get_contractor_by_id(session: Session, contractor_id: int) -> Contractor | None:
    return session.query(Contractor).filter_by(id=contractor_id).first()

def update_contractor(session: Session, contractor_id: int, name: str | None = None, email: str | None = None) -> Contractor | None:
    contractor = get_contractor_by_id(session, contractor_id)
    if contractor:
        if name:
            contractor.name = name
        if email:
            contractor.email = email
        session.commit()
    return contractor

def delete_contractor(session: Session, contractor_id: int) -> bool:
    contractor = get_contractor_by_id(session, contractor_id)
    if contractor:
        session.delete(contractor)
        session.commit()
        return True
    return False
