from typing import Optional
from datetime import date


class Tool:
    """
    Represents a depreciable tool or asset.
    """

    def __init__(
        self,
        name: str,
        quantity: int = 1,
        cost_per_unit: float = 0.0,
        useful_life_years: Optional[int] = None,
        placed_in_service: Optional[date] = None
    ):
        self.name = name
        self.quantity = quantity
        self.cost_per_unit = cost_per_unit
        self.useful_life_years = useful_life_years
        self.placed_in_service = placed_in_service or date.today()

    @property
    def total_cost(self) -> float:
        return self.quantity * self.cost_per_unit

    def allocate_cost(self, fraction: float) -> float:
        """
        Allocate a fraction of total cost to a job or task.
        Fraction should be between 0.0 and 1.0
        """
        if not (0 <= fraction <= 1):
            raise ValueError("Fraction must be between 0 and 1.")
        return self.total_cost * fraction
    
    def annual_depreciation(self) -> float:
        if not self.useful_life_years:
            return 0.0
        return self.total_cost / self.useful_life_years

    def depreciation_for_period(self, start: date, end: date) -> float:
        """
        Straight-line depreciation for a date range.
        """
        if not self.useful_life_years:
            return 0.0

        days_in_service = max((end - max(start, self.placed_in_service)).days, 0)
        annual = self.annual_depreciation()
        return round((annual / 365) * days_in_service, 2)

    def allocate_fraction(self, fraction: float) -> float:
        """
        Allocate a fraction of total cost to a gig/task.
        """
        if not 0 <= fraction <= 1:
            raise ValueError("Fraction must be between 0 and 1")
        return self.total_cost * fraction