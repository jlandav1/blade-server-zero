# app/models/tasksupplies.py
from app.extensions import db
from sqlalchemy.orm import relationship

# An association object model instead of a bare association table
class TaskSupply(db.Model):
    __tablename__ = "task_supplies"
    
    task_id = db.Column(db.ForeignKey("tasks.id"), primary_key=True)
    supply_id = db.Column(db.ForeignKey("supplies.id"), primary_key=True)
    quantity_used = db.Column(db.Float, nullable=False)
    task = relationship("Task", back_populates="task_supplies")
    supply = relationship("Supply", back_populates="task_usages")
