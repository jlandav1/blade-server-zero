from typing import TYPE_CHECKING
from app.extensions import db
from sqlalchemy.orm import Session, Mapped, mapped_column, relationship
from datetime import datetime, timezone

if TYPE_CHECKING:
    from .gig import Gig
    from .contractor import Contractor

class GigAssignment(db.Model):
    __tablename__ = 'gig_assignments'

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    gig_id: Mapped[int] = mapped_column(db.Integer, db.ForeignKey('gigs.id'), nullable=False)
    contractor_id: Mapped[int] = mapped_column(db.Integer, db.ForeignKey('contractors.id'), nullable=False)
    assigned_at: Mapped[datetime] = mapped_column(db.DateTime, nullable=False)
    status: Mapped[str] = mapped_column(db.String(50), nullable=False)

    gig: Mapped[Gig] = relationship('Gig', back_populates='contractors')
    contractor: Mapped[Contractor] = relationship('Contractor', back_populates='gigs')


def create_gig_assignment(session: Session, gig_id: int, contractor_id: int, status: str) -> GigAssignment:
    assignment = GigAssignment(gig_id=gig_id, contractor_id=contractor_id, assigned_at=datetime.now(timezone.utc), status=status) # type: ignore
    session.add(assignment)
    session.commit()
    return assignment

def get_gig_assignment_by_id(session: Session, assignment_id: int) -> GigAssignment | None:
    return session.query(GigAssignment).filter_by(id=assignment_id).first()

def update_gig_assignment(session: Session, assignment_id: int, status: str | None = None) -> GigAssignment | None:
    assignment = get_gig_assignment_by_id(session, assignment_id)
    if assignment:
        if status:
            assignment.status = status
        session.commit()
    return assignment

def delete_gig_assignment(session: Session, assignment_id: int) -> bool:
    assignment = get_gig_assignment_by_id(session, assignment_id)
    if assignment:
        session.delete(assignment)
        session.commit()
        return True
    return False
