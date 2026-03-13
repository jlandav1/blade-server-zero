# app/models/gig_employee.py
from app.extensions import db

gig_employee = db.Table("gig_employee", db.metadata, db.Column("gig_id", db.Integer, db.ForeignKey("gigs.id", ondelete="CASCADE"), primary_key=True), db.Column("employee_id", db.Integer, db.ForeignKey("employees.id", ondelete="CASCADE"), primary_key=True))