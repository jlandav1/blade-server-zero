# app/models/taskgroup_task.py
from app.extensions import db

taskgroup_task = db.Table("taskgroup_task", db.Column("taskgroup_id", db.Integer, db.ForeignKey("task_groups.id"), primary_key=True), db.Column("task_id", db.Integer, db.ForeignKey("tasks.id"), primary_key=True))