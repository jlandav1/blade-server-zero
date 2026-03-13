from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import date
from app.extensions import db
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from .gig import Gig
    from .contractor import Contractor

class ContractorGig(db.Model):
    __tablename__ = 'contractor_gigs'

    contractor_id: Mapped[int] = mapped_column(db.ForeignKey('contractors.id'), primary_key=True)
    gig_id: Mapped[int] = mapped_column(db.ForeignKey('gigs.id'), primary_key=True)
    status: Mapped[str] = mapped_column(db.String(100), nullable=False)

    contractor: Mapped[Contractor] = relationship('Contractor', back_populates='gigs')
    gig: Mapped[Gig] = relationship('Gig', back_populates='contractors')

