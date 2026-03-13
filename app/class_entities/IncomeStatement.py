
class IncomeStatement:
    """
    Represents an Income Statement (Profit & Loss).
    """

    def __init__(
        self,
        gross_income: float = 0.0,
        cogs: float = 0.0,
        operating_expenses: float = 0.0,
        other_deductions: float = 0.0,
        tax_credits: float = 0.0,
        federal_tax_rate: float = 0.21,
        state_tax_rate: float = 0.05
    ):
        self.gross_income = gross_income
        self.cogs = cogs
        self.operating_expenses = operating_expenses
        self.other_deductions = other_deductions
        self.tax_credits = tax_credits
        self.federal_tax_rate = federal_tax_rate
        self.state_tax_rate = state_tax_rate

    # ---------------- Revenue & COGS ----------------
    # Money left after producing the goods/services.
    def gross_profit(self) -> float:
        return self.gross_income - self.cogs

    # How efficient the core business is.
    def gross_margin(self) -> float:
        if self.gross_income == 0:
            return 0.0
        return (self.gross_profit() / self.gross_income) * 100

    # ---------------- Operating ----------------
    # Profit from normal business operations (before taxes).
    def operating_profit(self) -> float:
        return self.gross_profit() - self.operating_expenses

    # ---------------- Taxes ----------------
    def taxable_income(self) -> float:
        return self.operating_profit() - self.other_deductions

    def federal_tax(self) -> float:
        return max(0.0, self.taxable_income() * self.federal_tax_rate)

    def state_tax(self) -> float:
        return max(0.0, self.taxable_income() * self.state_tax_rate)

    def total_tax(self) -> float:
        return self.federal_tax() + self.state_tax()

    # ---------------- Net ----------------
    
    # What the company actually keeps.
    def net_profit(self) -> float:
        return self.taxable_income() - self.total_tax() + self.tax_credits
    
    # Final profitability efficiency.
    def net_margin(self) -> float:
        if self.gross_income == 0:
            return 0.0
        return (self.net_profit() / self.gross_income) * 100

    # ---------------- Summary ----------------
    def summary(self) -> dict:
        return {
            "revenue": self.gross_income,
            "cogs": self.cogs,
            "gross_profit": self.gross_profit(),
            "gross_margin_percent": round(self.gross_margin(), 2),
            "operating_expenses": self.operating_expenses,
            "operating_profit": self.operating_profit(),
            "taxable_income": self.taxable_income(),
            "total_tax": self.total_tax(),
            "net_profit": self.net_profit(),
            "net_margin_percent": round(self.net_margin(), 2),
        }
    

