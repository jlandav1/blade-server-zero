# app/models/__init__.py
from __future__ import annotations
from typing import TYPE_CHECKING
from app.extensions import db

# -------------------------------------------------
# Core domain models
# -------------------------------------------------
from .employee import Employee
from .gig import Gig
from .contractor import Contractor
from .supply import Supply
from .tool import Tool
from .task import Task
from .task_group import TaskGroup

# -------------------------------------------------
# Financial / corporate models
# -------------------------------------------------
from .corporation import Corporation
from .payroll_runs import PayrollRun
from .paychecks import Paycheck
from .emp_ytd_wages import EmployeeYTDWages

from .cogs_entry import COGSEntry
from .overhead_entry import OverheadEntry
from .monthly_expenses import MonthlyExpense

from .income_event import IncomeEvent

from .tax_estimate import TaxEstimate
from .tax_installment import TaxInstallment

from .capital_event import CapitalEvent
from .finance_snapshot import FinancialSnapshot

from .emp_gig_hours import EmployeeGigHours

# -------------------------------------------------
# Association tables / association objects
# -------------------------------------------------
from .task_assignments import task_assignments
from .task_employee import task_employee
from .taskgroup_task import taskgroup_task

from .gig_employee import gig_employee
from .gig_tool import gig_tool
from .contractor_gig import ContractorGig
from .task_supplies import TaskSupply
from .task_tool import task_tool

# -------------------------------------------------
# Type-checking only (prevents circular imports at runtime)
# -------------------------------------------------
if TYPE_CHECKING:
    from .employee import Employee
    from .gig import Gig
    from .supply import Supply
    from .tool import Tool
    from .task import Task
    from .task_group import TaskGroup

    from .corporation import Corporation
    from .payroll_runs import PayrollRun
    from .paychecks import Paycheck
    from .emp_ytd_wages import EmployeeYTDWages

    from .cogs_entry import COGSEntry
    from .overhead_entry import OverheadEntry
    from .monthly_expenses import MonthlyExpense

    from .income_event import IncomeEvent

    from .tax_estimate import TaxEstimate
    from .tax_installment import TaxInstallment

    from .capital_event import CapitalEvent
    from .finance_snapshot import FinancialSnapshot

    from .emp_gig_hours import EmployeeGigHours

# models/
# ├── __init__.py
# ├── capital_event.py
# ├── cogs_entry.py
# ├── corporation.py
# ├── emp_gig_hours.py
# ├── emp_ytd_wages.py
# ├── employee.py
# ├── finance_snapshot.py
# ├── gig_employee.py
# ├── gig_tool.py
# ├── gig.py
# ├── income_event.py
# ├── monthly_expenses.py
# ├── overhead_entry.py
# ├── paychecks.py
# ├── payroll_runs.py
# ├── supply.py
# ├── task_assignments.py
# ├── task_employee.py
# ├── task_group.py
# ├── task_supplies.py
# ├── task_tool.py
# ├── task.py
# ├── taskgroup_task.py
# ├── tax_estimate.py
# ├── tax_installment.py
# └── tool.py