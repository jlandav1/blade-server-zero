from typing import List, Optional
from basic_conversions import HelperClass
from class_entities.Employee import Employee
from class_entities.Supply import Supply
from class_entities.Tool import Tool

class Task:
    """
    Represents a single task in a Gig.
    """
    def __init__(
        self,
        name: str,
        duration_minutes: int,
        task_type: str = "general",
        assigned_persons: Optional[List[Employee]] = None,
        tools: Optional[List[Tool]] = None,
        supplies: Optional[List[Supply]] = None
    ):
        self.name = name
        self.duration_minutes = duration_minutes
        self.task_type = task_type.lower()

        self.assigned_persons: List[Employee] = assigned_persons or []
        self.tools: List[Tool] = tools or []
        self.supplies: List[Supply] = supplies or []

    # ---------- Time ----------
    def duration_hours(self, multiplier: float = 1.0) -> float:
        """
        Convert minutes to hours using HelperClass and apply optional multiplier.
        """
        hours = HelperClass.minutes_to_hours(self.duration_minutes)[0]
        return hours * multiplier

    # ---------- Supplies ----------
    def add_supply(self, supply: Supply) -> None:
        self.supplies.append(supply)

    def supplies_cost(self) -> float:
        """
        Cost of supplies assigned to this task (non-destructive).
        """
        return sum(s.quantity * s.cost_per_unit for s in self.supplies)

    def consume_supplies(self) -> float:
        """
        Consume supplies when task is executed.
        """
        cost = 0.0
        for supply in self.supplies:
            cost += supply.consume(supply.quantity)
        return cost

    # ---------- Tools ----------
    def tools_cost(self, fraction_per_task: float = 1.0) -> float:
        """
        Sum up cost of tools used in this task.
        Fraction can represent prorated usage of the tool per task.
        """
        return sum(tool.allocate_cost(fraction_per_task) for tool in self.tools)