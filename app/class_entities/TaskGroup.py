from typing import List, Dict
from class_entities.Task import Task
from class_entities.Employee import Employee


class TaskGroup:
    """
    Represents a reusable bundle of tasks.
    """
    def __init__(self, name: str, tasks: List[Task]):
        self.name = name
        self.tasks = tasks

    # ---------- Time ----------
    def total_hours(self) -> float:
        return sum(task.duration_hours() for task in self.tasks)

    # ---------- Supplies ----------
    def total_supplies_cost(self) -> float:
        return sum(task.supplies_cost() for task in self.tasks)

    # ---------- Labor ----------
    def hours_per_employee(self) -> Dict[str, float]:
        hours: Dict[str, float] = {}

        for task in self.tasks:
            task_hours = task.duration_hours()
            for emp in task.assigned_persons:
                key = emp.full_name()
                hours[key] = hours.get(key, 0.0) + task_hours

        return hours