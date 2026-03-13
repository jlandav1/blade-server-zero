from typing import Optional

class Supply:
    """
    Represents a consumable supply item.
    """

    def __init__(
        self,
        name: str,
        quantity: float,
        unit: str = "",
        cost_per_unit: float = 0.0
    ):
        self.name = name
        self.quantity = quantity
        self.unit = unit
        self.cost_per_unit = cost_per_unit

    def total_cost(self) -> float:
        return self.quantity * self.cost_per_unit

    def consume(self, amount: float) -> float:
        """
        Consume inventory and return cost of consumed amount.
        """
        if amount > self.quantity:
            raise ValueError(f"Not enough {self.name} in inventory")

        self.quantity -= amount
        return amount * self.cost_per_unit