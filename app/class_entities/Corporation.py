from class_entities.Employee import Employee
from class_entities.Gig import Gig
from class_entities.IncomeStatement import IncomeStatement
from typing import List, Dict, Optional

# ----------------------------
# 1. Corporation Class
# ----------------------------
class Corporation:
    def __init__(self, name, debt=0, equity=0):
        self.name = name
        self.debt = debt
        self.equity = equity

        self.state_tax_rate = 0.05


        # Employees & gigs
        self.employees: List[Employee] = []
        self.gigs: List[Gig] = []

        self.tax_estimator = None  # CorporateTaxEstimator instance
        self.payroll = Payroll(on_paycheck=self._update_cogs_labor)   # Payroll instance for FUTA + FICA. Has callback to update COGS automatically

        # Financial attributes
        self.gross_income: float = 0.0
        self.operating_expenses: float = 0.0
        self.other_deductions: float = 0.0
        self.tax_credits: float = 0.0
        self.state_tax_rate: float = 0.05

        # COGS integration
        self.cogs_calculator = COGSCalculator()
        self.COGS: float = 0
        self.overhead = Overhead()
        self.operating_expenses = 0
        self.other_deductions = 0
        
        # Income Statement (injected)
        self.income_statement = IncomeStatement()

    # ---------------- Sync ----------------
    def update_income_statement(self) -> None:
        """
        Push current corporation values into the Income Statement.
        """
        self.COGS = self.cogs_calculator.total()

        self.income_statement.gross_income = self.gross_income
        self.income_statement.cogs = self.COGS
        self.income_statement.operating_expenses = self.operating_expenses
        self.income_statement.other_deductions = self.other_deductions
        self.income_statement.tax_credits = self.tax_credits
        self.income_statement.state_tax_rate = self.state_tax_rate

    # ---------------- Public API ----------------
    def income_summary(self) -> dict:
        self.update_income_statement()
        return self.income_statement.summary()
    
    # ---------- Capital Structure ----------
    def add_debt(self, amount): self.debt += amount
    def repay_debt(self, amount): self.debt = max(0, self.debt - amount)
    def add_equity(self, amount): self.equity += amount
    def withdraw_equity(self, amount): self.equity = max(0, self.equity - amount)
    def debt_to_equity_ratio(self): return float('inf') if self.equity == 0 else round(self.debt / self.equity, 2)

    # ----------------------------
    # Overhead setter
    # ----------------------------
    def set_overhead(self, rent_mortgage=0, salaries=0, utilities=0, insurance=0,
                     marketing=0, professional_fees=0, office_supplies=0):
        self.overhead = Overhead(rent_mortgage, salaries, utilities, insurance,
                                 marketing, professional_fees, office_supplies)
        self.operating_expenses = self.overhead.total()

    def overhead_breakdown(self): return self.overhead.breakdown()

    def set_monthly_expenses(self, monthly_rent_rate=0, monthly_utility_rate=0, monthly_insurance=0):
        monthly = MonthlyExpenses(monthly_rent_rate, monthly_utility_rate, monthly_insurance)
        self.overhead.rent_mortgage = monthly.annual_rent_mortgage()
        self.overhead.utilities = monthly.annual_utilities()
        self.overhead.insurance = monthly.annual_insurance()
        self.operating_expenses = self.overhead.total()
    
    # ----------------------------
    # Incremental costs
    # ----------------------------
    def add_marketing_cost(self, amount): self.overhead.marketing += amount; self.operating_expenses += amount
    def add_professional_fee(self, amount): self.overhead.professional_fees += amount; self.operating_expenses += amount
    def add_office_supply_cost(self, amount): self.overhead.office_supplies += amount; self.operating_expenses += amount

    # ----------------------------
    # COGS methods
    # ----------------------------

    def update_cogs_from_payroll(self, include_overhead_in_cogs=True):
        """
        Auto-sync COGS labor component from payroll wages (production labor).
        """
        total_payroll = sum(p["wages"] for p in self.payroll.paychecks)
        # Optionally, split between overhead labor vs production labor
        self.cogs_calculator.labor_costs = total_payroll
        if include_overhead_in_cogs:
            self.cogs_calculator.overhead = self.overhead.total()
        self.COGS = self.cogs_calculator.total()

    def update_cogs_total(self): self.COGS = self.cogs_calculator.total()

    def total_tools_cost(self) -> float:
        return sum(gig.total_tools_cost() for gig in self.gigs)
    
    # ----------------------------
    # Internal callback for payroll
    # ----------------------------
    def _update_cogs_labor(self, total_payroll_wages):
        """Update COGS labor costs whenever payroll changes."""
        self.cogs_calculator.labor_costs = total_payroll_wages
        self.COGS = self.cogs_calculator.total()

    # ----------------------------
    # COGS manual update (optional)
    # ----------------------------
    def set_cogs_components(self, raw_materials=0, labor_costs=None, overhead=0, other_costs=0):
        if labor_costs is None:
            labor_costs = self.total_payroll_wages()
        self.cogs_calculator = COGSCalculator(raw_materials, labor_costs, overhead, other_costs)
        self.COGS = self.cogs_calculator.total()
        
    # ---------- Payroll ----------
    def process_paycheck(self, employee_id, wages, quarter):
        """Process a paycheck and auto-update COGS labor."""
        record = self.payroll.process_paycheck(employee_id, wages, quarter)
        # _update_cogs_labor callback is automatically invoked inside Payroll
        return record
    
    def total_payroll_wages(self): return sum(p["wages"] for p in self.payroll.paychecks)
    def quarterly_summary(self, quarter, employee_id=None): return self.payroll.quarterly_summary(quarter, employee_id)

    # ---------- Taxable Income (Payroll-Aware) ----------
    def calculate_annual_taxable_income(self):
        deductions = self.COGS + self.operating_expenses + self.other_deductions + \
                     sum(p["futa_tax"] + p["total_fica_tax"] for p in self.payroll.paychecks)
        return max(0, round(self.gross_income - deductions, 2))

    def calculate_taxable_income_period(self, period="quarterly", quarter_number=None):
        overhead_alloc = sum(self.overhead.allocate_period(period).values())
        cogs_alloc = self.cogs_calculator.allocate_period(period)["total_cogs"]
        factor = 1/12 if period=="monthly" else 1/4
        gross_alloc = self.gross_income * factor
        other_deductions_alloc = self.other_deductions * factor
        payroll_taxes = 0
        if quarter_number is not None:
            payroll_taxes = sum(
                p["futa_tax"] + p["total_fica_tax"]
                for p in self.payroll.paychecks
                if p.get("quarter") == quarter_number
            )
        taxable_income = gross_alloc - cogs_alloc - overhead_alloc - other_deductions_alloc - payroll_taxes
        return max(0, round(taxable_income, 2))
    
    # ---------- Tax Estimator ----------
    def set_tax_estimator(self, tax_estimator):
        self.tax_estimator = tax_estimator

    # ---------- Derive Estimated Tax ----------
    def calculate_federal_tax(self, taxable_income, corporate_tax_rate=0.21):
        return FederalTaxCalculator(corporate_tax_rate).calculate(taxable_income)

    def apply_tax_credits(self, federal_tax):
        return TaxCreditApplier(self.tax_credits).apply(federal_tax)

    def calculate_state_tax(self, taxable_income):
        return StateTaxCalculator(self.state_tax_rate).calculate(taxable_income)

    # ---------- Tax Calculation (IRS 1120-W compatible) ----------
    def calculate_estimated_annual_tax(self):
        """
        Returns a dict with taxable income, federal tax, federal after credits,
        state tax, and total tax.
        """
        # Taxable income includes gross income minus:
        # - COGS (auto-synced from payroll if labor_costs included)
        # - Overhead (operating expenses)
        # - Other deductions
        # - Payroll taxes (FUTA + FICA)
        taxable_income = self.calculate_annual_taxable_income()

        federal_tax = self.calculate_federal_tax(taxable_income)
        federal_after_credits = self.apply_tax_credits(federal_tax)
        state_tax = self.calculate_state_tax(taxable_income)

        total_tax = round(federal_after_credits + state_tax, 2)

        return {
            "taxable_income": round(taxable_income, 2),
            "federal_tax": round(federal_tax, 2),
            "federal_after_credits": round(federal_after_credits, 2),
            "state_tax": round(state_tax, 2),
            "total_tax": total_tax
        }

    def calculate_1120w_installments(self):
        """
        Returns IRS 1120-W quarterly installments based on annual tax.
        """
        annual_tax = self.calculate_estimated_annual_tax()
        installment = round(annual_tax["total_tax"] / 4, 2)
        return {
            "annual": annual_tax,
            "installments": [installment] * 4
        }

        # ---------- Display ----------
        def __str__(self):
            return f"{self.name} | Debt: ${self.debt}, Equity: ${self.equity}, Debt/Equity: {self.debt_to_equity_ratio()}"

    def employee_hours_and_costs(self):
        """
        Returns a dict with all employees' total hours and labor cost across gigs.
        """
        data = {}
        for emp in self.employees:
            total_hours = 0.0
            total_cost = 0.0
            for gig in self.gigs:
                if emp in gig.persons:
                    emp_hours = gig.hours_per_employee()[emp.full_name()]
                    emp_cost = emp_hours * emp.calculate_employee_cost()["hourly_cost"]
                    total_hours += emp_hours
                    total_cost += emp_cost
            data[emp.full_name()] = {"hours": total_hours, "cost": total_cost}
        return data
    
    # ---------------- Employee Management ----------------
    def add_employee(self, emp: Employee):
        if emp not in self.employees:
            self.employees.append(emp)

    def assign_employee_to_gig(self, emp: Employee, gig: Gig):
        gig.add_person(emp)
        if gig not in self.gigs:
            self.gigs.append(gig)
        self.add_employee(emp)

    # ---------------- Gig Management ----------------
    def add_gig(self, gig: Gig):
        if gig not in self.gigs:
            self.gigs.append(gig)
            for emp in gig.persons:
                self.add_employee(emp)

    def total_gig_hours(self) -> float:
        return sum(gig.total_hours() for gig in self.gigs)

    def total_gig_labor_cost(self) -> float:
        return sum(gig.total_gig_cost() for gig in self.gigs)

    # ---------------- Income Statement (Profit & Loss / P&L) ---------------- 
    
# ----------------------------
# COGS Calculator Class
# ----------------------------
class COGSCalculator:
    def __init__(self, raw_materials=0, labor_costs=0, overhead=0, other_costs=0):
        self.raw_materials = raw_materials
        self.labor_costs = labor_costs
        self.overhead = overhead
        self.other_costs = other_costs

    def total(self) -> float:
        return (
            self.raw_materials
            + self.labor_costs
            + self.overhead
            + self.other_costs
        )

    def gross_profit(self, revenue: float) -> float:
        return revenue - self.total()

    def gross_margin(self, revenue: float) -> float:
        if revenue == 0:
            return 0.0
        return (self.gross_profit(revenue) / revenue) * 100

    def allocate_period(self, period="monthly"):
        factor = 1
        if period == "monthly":
            factor = 1 / 12
        elif period == "quarterly":
            factor = 1 / 4

        return {
            "raw_materials": round(self.raw_materials * factor, 2),
            "labor_costs": round(self.labor_costs * factor, 2),
            "overhead": round(self.overhead * factor, 2),
            "other_costs": round(self.other_costs * factor, 2),
            "total_cogs": round(self.total() * factor, 2)
        }

# ----------------------------
# Overhead Class
# ----------------------------
class Overhead:
    def __init__(
        self,
        rent_mortgage=0,
        salaries=0,
        utilities=0,
        insurance=0,
        marketing=0,
        professional_fees=0,
        office_supplies=0
    ):
        self.rent_mortgage = rent_mortgage
        self.salaries = salaries
        self.utilities = utilities
        self.insurance = insurance
        self.marketing = marketing
        self.professional_fees = professional_fees
        self.office_supplies = office_supplies

    def total(self):
        return sum([
            self.rent_mortgage,
            self.salaries,
            self.utilities,
            self.insurance,
            self.marketing,
            self.professional_fees,
            self.office_supplies
        ])

    def breakdown(self):
        return {
            "rent_mortgage": self.rent_mortgage,
            "salaries": self.salaries,
            "utilities": self.utilities,
            "insurance": self.insurance,
            "marketing": self.marketing,
            "professional_fees": self.professional_fees,
            "office_supplies": self.office_supplies,
            "total_overhead": self.total()
        }

    def allocate_period(self, period="quarterly"):
        """
        Return allocated overhead for monthly or quarterly periods.
        """
        periods = 12 if period=="monthly" else 4
        return {k: v / periods for k, v in self.breakdown().items()}

# ----------------------------
# 2. FederalTaxCalculator Class
# ----------------------------
class FederalTaxCalculator:
    def __init__(self, corporate_tax_rate=0.21):
        self.corporate_tax_rate = corporate_tax_rate

    def calculate(self, taxable_income):
        """
        Calculate federal corporate tax.
        """
        return round(taxable_income * self.corporate_tax_rate, 2)

# ----------------------------
# 2. StateTaxCalculator Class
# ----------------------------
class StateTaxCalculator:
    def __init__(self, state_tax_rate=0.05):
        """
        state_tax_rate: State corporate tax rate (default 5%)
        """
        self.state_tax_rate = state_tax_rate

    def calculate(self, taxable_income):
        """
        Calculate state corporate tax.
        """
        return round(taxable_income * self.state_tax_rate, 2)
    
# ----------------------------
# 2. TaxCreditApplier Class
# ----------------------------
class TaxCreditApplier:
    def __init__(self, credits: float):
        self.credits = credits

    def apply(self, federal_tax: float) -> float:
        return max(federal_tax - self.credits, 0.0)

# ----------------------------
# 2. TaxableIncomeCalculator Class
# ----------------------------
class TaxableIncomeCalculator:
    def __init__(self, gross_income, COGS=0, operating_expenses=0, other_deductions=0):
        self.gross_income = gross_income
        self.COGS = COGS
        self.operating_expenses = operating_expenses
        self.other_deductions = other_deductions

    def calculate(self):
        """
        Calculate taxable income.
        """
        taxable_income = self.gross_income - self.COGS - self.operating_expenses - self.other_deductions
        return max(0, taxable_income)
    
# ----------------------------
# 2. CorporateTaxEstimator Class
## [IRS Form 1120-W] Calculates Estimated Tax for a Corporation https://www.irs.gov/pub/irs-prior/f1120w--2022.pdf
# ----------------------------
class CorporateTaxEstimator:
    def __init__(self, corporation, corporate_tax_rate=0.21):
        """
        Automatically calculate estimated tax from corporation data.
        
        corporation: instance of Corporation
        corporate_tax_rate: federal corporate tax rate
        """
        self.corporation = corporation
        self.corporate_tax_rate = corporate_tax_rate
        self.estimated_tax = self.calculate_estimated_tax()
        self.credits_paid = corporation.tax_credits
        self.installments = []

    def calculate_estimated_tax(self):
        """
        Compute federal tax based on taxable income and credits.
        """
        taxable_income = self.corporation.calculate_taxable_income_period(period="annual")
        federal_tax = taxable_income * self.corporate_tax_rate
        federal_after_credits = max(0, federal_tax - self.corporation.tax_credits)
        return round(federal_after_credits, 2)

    def calculate_installments(self, num_installments=4):
        """
        Divide estimated tax (after credits) into quarterly installments.
        """
        remaining_tax = max(0, self.estimated_tax - self.credits_paid)
        installment_amount = round(remaining_tax / num_installments, 2)
        self.installments = [installment_amount] * num_installments
        return self.installments

    def total_remaining_tax(self):
        return max(0, self.estimated_tax - self.credits_paid)
    
# ----------------------------
# 3. FutaPayroll Class
# ----------------------------
class FutaPayroll:
    def __init__(self, futa_wage_base=7000, base_futa_rate=0.006, credit_reduction_rate=0.0):
        self.futa_wage_base = futa_wage_base
        self.effective_rate = base_futa_rate + credit_reduction_rate
        self.ytd_wages = {}  # employee_id -> YTD wages
        self.paychecks = []

    def process_paycheck(self, employee_id, paycheck_wages, quarter=None):
        """
        Process a single paycheck and calculate FUTA tax.
        Optionally track the quarter.
        """
        ytd_before = self.ytd_wages.get(employee_id, 0)
        remaining_taxable = max(0, self.futa_wage_base - ytd_before)
        taxable_wages = min(paycheck_wages, remaining_taxable)
        futa_tax = taxable_wages * self.effective_rate

        # Update YTD wages
        self.ytd_wages[employee_id] = ytd_before + paycheck_wages

        # Record paycheck with quarter
        record = {
            "employee_id": employee_id,
            "quarter": quarter,
            "ytd_wages_before": ytd_before,
            "paycheck_wages": paycheck_wages,
            "taxable_wages": round(taxable_wages, 2),
            "futa_rate": self.effective_rate,
            "futa_tax": round(futa_tax, 2),
            "ytd_wages_after": self.ytd_wages[employee_id]
        }
        self.paychecks.append(record)
        return record

    def get_employee_ytd(self, employee_id):
        return self.ytd_wages.get(employee_id, 0)

    def reset_year(self):
        self.ytd_wages.clear()
        self.paychecks.clear()


class Payroll:
    def __init__(self,
                 futa_wage_base=7000,
                 futa_rate=0.006,
                 futa_credit_reduction=0.0,
                 ss_rate=0.062,
                 medicare_rate=0.0145,
                 additional_medicare_rate=0.009,
                 ss_wage_base=168600,
                 additional_medicare_threshold=200000,
                 on_paycheck=None  # callback function
                 ):
        self.futa_wage_base = futa_wage_base
        self.futa_rate = futa_rate
        self.futa_credit_reduction = futa_credit_reduction
        self.ss_rate = ss_rate
        self.medicare_rate = medicare_rate
        self.additional_medicare_rate = additional_medicare_rate
        self.ss_wage_base = ss_wage_base
        self.additional_medicare_threshold = additional_medicare_threshold

        self.ytd_wages = {}  # employee_id -> YTD wages
        self.paychecks = []  # List of paycheck records

        # Callback to notify corporation of payroll changes
        self.on_paycheck = on_paycheck

    # ----------------------------
    # Process Paycheck
    # ----------------------------

    def process_paycheck(self, employee_id, wages, quarter):
        # --- FUTA ---
        ytd_before = self.ytd_wages.get(employee_id, 0)
        taxable_futa = min(max(0, self.futa_wage_base - ytd_before), wages)
        futa_tax = taxable_futa * (self.futa_rate + self.futa_credit_reduction)

        # --- FICA ---
        ss_taxable = min(wages, self.ss_wage_base)
        social_security_tax = ss_taxable * self.ss_rate
        medicare_tax = wages * self.medicare_rate
        additional_medicare_tax = max(0, wages - self.additional_medicare_threshold) * self.additional_medicare_rate
        total_fica_tax = social_security_tax + medicare_tax + additional_medicare_tax

        # Update YTD wages
        self.ytd_wages[employee_id] = ytd_before + wages

        # Record paycheck
        record = {
            "employee_id": employee_id,
            "quarter": quarter,
            "wages": wages,
            "ytd_wages_before": ytd_before,
            "futa_taxable": round(taxable_futa, 2),
            "futa_tax": round(futa_tax, 2),
            "social_security_tax": round(social_security_tax, 2),
            "medicare_tax": round(medicare_tax, 2),
            "additional_medicare_tax": round(additional_medicare_tax, 2),
            "total_fica_tax": round(total_fica_tax, 2),
            "ytd_wages_after": self.ytd_wages[employee_id]
        }
        self.paychecks.append(record)

        # --- Trigger callback ---
        if self.on_paycheck:
            total_wages = sum(p["wages"] for p in self.paychecks)
            self.on_paycheck(total_wages)

        return record
    
    # ----------------------------
    # Get employee YTD wages
    # ----------------------------
    def get_employee_ytd(self, employee_id):
        return self.ytd_wages.get(employee_id, 0)

    # ----------------------------
    # Quarterly FUTA/FICA summary
    # ----------------------------
    def quarterly_summary(self, quarter, employee_id=None):
        quarter_paychecks = [
            p for p in self.paychecks if p.get("quarter") == quarter
        ]

        if employee_id:
            quarter_paychecks = [
                p for p in quarter_paychecks if p["employee_id"] == employee_id
            ]

        total_wages = sum(p["wages"] for p in quarter_paychecks)
        total_futa = sum(p["futa_tax"] for p in quarter_paychecks)
        total_fica = sum(p["total_fica_tax"] for p in quarter_paychecks)

        return {
            "quarter": quarter,
            "employee_id": employee_id if employee_id else "All",
            "total_wages": round(total_wages, 2),
            "total_futa_tax": round(total_futa, 2),
            "total_fica_tax": round(total_fica, 2),
        }

    # ----------------------------
    # Reset payroll for new year
    # ----------------------------
    def reset_year(self):
        self.ytd_wages.clear()
        self.paychecks.clear()

# ----------------------------
# MonthlyExpenses Class
# ----------------------------
class MonthlyExpenses:
    def __init__(
        self,
        monthly_rent_rate=0,
        monthly_utility_rate=0,
        monthly_insurance=0
    ):
        self.monthly_rent_rate = monthly_rent_rate
        self.monthly_utility_rate = monthly_utility_rate
        self.monthly_insurance = monthly_insurance

    def annual_rent_mortgage(self):
        return self.monthly_rent_rate * 12

    def annual_utilities(self):
        return self.monthly_utility_rate * 12

    def annual_insurance(self):
        return self.monthly_insurance * 12
    





    

