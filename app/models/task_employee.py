# app/models/task_employee.py
from app.extensions import db

# Employee ↔ Task (alternate)
task_employee = db.Table("task_employee", db.Column("task_id", db.Integer, db.ForeignKey("tasks.id"), primary_key=True), db.Column("employee_id", db.Integer, db.ForeignKey("employees.id"), primary_key=True))