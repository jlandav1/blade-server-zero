from typing import List, Dict, Set
from basic_conversions import HelperClass
from class_entities.Employee import Employee
from class_entities.Task import Task
from class_entities.TaskGroup import TaskGroup
from class_entities.Tool import Tool

# Tasks assign people
# TaskGroups bundle tasks
# Gig aggregates everything
# Corporation rolls up gigs

class Gig:
    """
    Represents a gig/project with multiple tasks and employees.
    """

    def __init__(self, name: str, organization: str, environment: str, revenue: float = 0.0):
        self.name = name
        self.organization = organization
        self.environment = environment
        self.revenue = revenue

        self.tasks: List[Task] = []
        self.persons: Set[Employee] = set()   # use set to prevent duplicates
        self.tools: Set[Tool] = set()

    # ---------------- People ----------------
    def add_person(self, employee: Employee) -> None:
        self.persons.add(employee)

    # ---------------- Tasks ----------------
    def add_task(self, task: Task) -> None:
        self.tasks.append(task)

        # Automatically infer people & tools from task
        for emp in task.assigned_persons:
            self.add_person(emp)

        for tool in task.tools:
            self.tools.add(tool)

    def add_task_group(self, task_group: TaskGroup) -> None:
        for task in task_group.tasks:
            self.add_task(task)

    # ---------------- Time ----------------
    def total_hours(self) -> float:
        """
        Total hours of all tasks, applying multipliers for 'load' or 'commute'.
        """
        total = 0.0
        for task in self.tasks:
            multiplier = 2.0 if task.task_type in {"load", "commute"} else 1.0
            total += task.duration_hours(multiplier)
        return total

    def hours_per_employee(self) -> Dict[str, float]:
        """
        Calculate total hours per employee based on assigned tasks.
        """
        employee_hours: Dict[str, float] = {}

        for task in self.tasks:
            multiplier = 2.0 if task.task_type in {"load", "commute"} else 1.0
            hours = task.duration_hours(multiplier)

            for emp in task.assigned_persons:
                key = emp.full_name()
                employee_hours[key] = employee_hours.get(key, 0.0) + hours

        return employee_hours

    # ---------------- Costs ----------------
    def labor_cost_per_employee(self) -> Dict[str, float]:
        costs: Dict[str, float] = {}
        hours = self.hours_per_employee()

        for emp in self.persons:
            hourly_rate = emp.calculate_employee_cost()["hourly_cost"]
            emp_hours = hours.get(emp.full_name(), 0.0)
            costs[emp.full_name()] = emp_hours * hourly_rate

        return costs

    def total_labor_cost(self) -> float:
        return sum(self.labor_cost_per_employee().values())

    # ---------------- Supplies ----------------
    def execute(self) -> None:
        for task in self.tasks:
            task.consume_supplies()

    def total_supplies_cost(self) -> float:
        return sum(task.supplies_cost() for task in self.tasks)

    # ---------------- Tools ---------------- 
    def total_tools_cost(self, fraction_per_task: float = 0.0) -> float:
        return sum(
            sum(tool.allocate_fraction(fraction_per_task) for tool in task.tools)
            for task in self.tasks
        )
    
    def total_gig_cost(self, include_tools: bool = True) -> float:
        """
        Total cost = labor + optional tools + supplies
        """
        labor_cost = sum(self.labor_cost_per_employee().values())
        supply_cost = sum(task.supplies_cost() for task in self.tasks)
        tool_cost = self.total_tools_cost() if include_tools else 0
        return labor_cost + supply_cost + tool_cost
    
    
    # ---------------- Profit & Margin ----------------
    def cogs(self, tool_fraction: float = 0.0) -> float:
        """
        Cost of Goods Sold for this gig.
        """
        return (
            self.total_labor_cost()
            + self.total_supplies_cost()
            + self.total_tools_cost(tool_fraction)
        )

    def profit(self, tool_fraction: float = 0.0) -> float:
        return self.revenue - self.cogs(tool_fraction)

    def margin(self, tool_fraction: float = 0.0) -> float:
        if self.revenue == 0:
            return 0.0
        return (self.profit(tool_fraction) / self.revenue) * 100
    
    def financial_summary(self) -> Dict[str, float]:
        """
        Returns a complete financial breakdown for the gig.
        """
        return {
            "Revenue": self.revenue,
            "Labor cost": self.total_labor_cost(),
            "Supplies cost": self.total_supplies_cost(),
            "Total cost": self.total_gig_cost(),
            "Profit": self.profit(),
            "Margin percent": round(self.margin(), 2)
        }