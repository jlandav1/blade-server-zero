# app/models/task_group.py
from __future__ import annotations
from typing import TYPE_CHECKING, List
from app.extensions import db
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from .task import Task

from .taskgroup_task import taskgroup_task

class TaskGroup(db.Model):
    __tablename__ = "task_groups"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(db.String(255), nullable=False)
    tasks: Mapped[List[Task]] = relationship("Task", secondary=taskgroup_task, back_populates="task_groups")


    def __init__(self, name: str, tasks: List[Task] | None = None):
        self.name = name
        if tasks:
            self.tasks = tasks

    def add_task(self, task: Task):
        if task not in self.tasks:
            self.tasks.append(task)

    def remove_task(self, task: Task):
        if task in self.tasks:
            self.tasks.remove(task)

    def total_duration_minutes(self) -> int:
        return sum(task.duration_minutes or 0 for task in self.tasks)

    def total_supplies_cost(self) -> float:
        return sum(task.supplies_cost() or 0.0 for task in self.tasks)

    def __repr__(self) -> str:
        return f"<TaskGroup(name='{self.name}', tasks={len(self.tasks)})>"