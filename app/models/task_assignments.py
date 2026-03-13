# app/models/task_assignments.py
from datetime import date
from app.extensions import db

# Many-to-Many Employee ↔ Task
task_assignments = db.Table("task_assignments", db.Model.metadata, db.Column("task_id", db.Integer, db.ForeignKey("tasks.id"), primary_key=True), db.Column("employee_id", db.String(20), db.ForeignKey("employees.employee_id"), primary_key=True))
