from datetime import datetime
from app.extensions import db
from typing import List, TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from .gig import Gig


class Corporation(db.Model):
    __tablename__ = "corporations"
    # ---------------- Primary ----------------
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(db.String(150), nullable=False, unique=True)
    # ---------------- Financial ----------------
    debt: Mapped[float] = mapped_column(db.Float, default=0.0)
    equity: Mapped[float] = mapped_column(db.Float, default=0.0)
    state_tax_rate: Mapped[float] = mapped_column(db.Float, default=0.05)
    # ---------------- Metadata ----------------
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow, nullable=False)
    # ---------------- Relationships ----------------
    # Use string "Gig" to avoid circular import issues
    gigs: Mapped[List["Gig"]] = relationship("Gig", back_populates="corporation", cascade="all, delete-orphan", passive_deletes=True)
    # ---------------- Convenience ----------------
    def __repr__(self) -> str:
        return f"<Corporation {self.name} | Debt={self.debt} | Equity={self.equity}>"
    


