# app/models/task_tool.py
from app.extensions import db

task_tool = db.Table("task_tool", db.Column("task_id", db.ForeignKey("tasks.id"), primary_key=True), db.Column("tool_id", db.ForeignKey("tools.id"), primary_key=True))
