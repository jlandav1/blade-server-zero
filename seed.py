from datetime import date
from app import create_app
from app.extensions import db
from app.models.employee import Employee
from app.models.gig import Gig
from app.models.supply import Supply
from app.models.task import Task
from app.models.tool import Tool
from app.models.task_group import TaskGroup
from app.models.task_supplies import TaskSupply
from sqlalchemy import text
from datetime import datetime

from app.models import (
    Corporation,
    PayrollRun,
    Paycheck,
    EmployeeYTDWages,
    COGSEntry,
    OverheadEntry,
    MonthlyExpense,
    IncomeEvent,
    TaxEstimate,
    TaxInstallment,
    EmployeeGigHours,
    CapitalEvent,
    FinancialSnapshot,
)
# Dependency graph

# 

finance_tables = [
    FinancialSnapshot,
    TaxInstallment,
    TaxEstimate,
    IncomeEvent,
    EmployeeGigHours,
    MonthlyExpense,
    OverheadEntry,
    COGSEntry,
    Paycheck,
    PayrollRun,
    EmployeeYTDWages,
    CapitalEvent,
    Corporation,
]

app = create_app()
app.app_context().push()
session = db.session

# ----------------------------
# 1️⃣ Delete existing data safely (FK-aware)
# ----------------------------

# ---------- Plain association TABLES first ----------
session.execute(text("DELETE FROM task_employee"))
session.execute(text("DELETE FROM task_tool"))
session.execute(text("DELETE FROM task_supplies"))
session.execute(text("DELETE FROM gig_employee"))
session.execute(text("DELETE FROM gig_tool"))
session.execute(text("DELETE FROM taskgroup_task"))


# ---------- Dependent objects (child tables of gigs) ----------
# Gigs → Tasks → children
session.execute(text("DELETE FROM tasks"))

# Employees → dependent data
session.execute(text("DELETE FROM employee_gig_hours"))
session.execute(text("DELETE FROM employee_ytd_wages"))

# Payroll
session.execute(text("DELETE FROM paychecks"))
session.execute(text("DELETE FROM payroll_runs"))

# Financials
session.execute(text("DELETE FROM income_events"))
session.execute(text("DELETE FROM cogs_entries"))
session.execute(text("DELETE FROM overhead_entries"))
session.execute(text("DELETE FROM monthly_expenses"))
session.execute(text("DELETE FROM financial_snapshots"))

# Taxes
session.execute(text("DELETE FROM tax_installments"))
session.execute(text("DELETE FROM tax_estimates"))

# Capital
session.execute(text("DELETE FROM capital_events"))

# ---------- Core Entities ----------

# Tools and Supplies (standalone, FK cleared)
session.execute(text("DELETE FROM tools"))
session.execute(text("DELETE FROM supplies"))

# Gigs (FKs to Corporation)
session.execute(text("DELETE FROM gigs"))

# Employees
session.execute(text("DELETE FROM employees"))

# TaskGroups
session.execute(text("DELETE FROM task_groups"))


# ---------- Root Entity ----------
session.execute(text("DELETE FROM corporations"))


# Commit all deletions
session.commit()




# ---------- Core domain ----------
for obj in session.query(Task).all():
    session.delete(obj)
for obj in session.query(TaskGroup).all():
    session.delete(obj)
for obj in session.query(Gig).all():
    session.delete(obj)
for obj in session.query(Tool).all():
    session.delete(obj)
for obj in session.query(Supply).all():
    session.delete(obj)
for obj in session.query(Employee).all():
    session.delete(obj)
# ---------- Root ----------
for obj in session.query(Corporation).all():
    session.delete(obj)
session.commit()


# ----------------------------
# 1️⃣ Seed Corporation
# ---------------------------
corp = Corporation(
    name="JL Corp",
    debt=50_000,
    equity=200000.0,
    state_tax_rate=0.05,
)
session.add(corp)
session.commit()  # corp.id is now set
# ----------------------------
# 2️⃣ Seed Employees
# ----------------------------
employees = [
    Employee(
        employee_id="E001",
        first_name="Alice",
        last_name="Smith",
        date_of_birth=date(1990, 5, 12),
        gender="F",
        marital_status="Single",
        nationality="USA",
        social_security_number="123-45-6789",
        address="123 Main St",
        phone_number="555-1234",
        email="alice@example.com",
        emergency_contact={"name": "Bob Smith", "phone": "555-5678"},
        job_title="Painter",
        department="Maintenance",
        manager_id=None,
        employment_type="part-time",
        start_date=date(2025, 1, 1),
        end_date=None,
        status="active",
        salary=40000,
        fringe_benefits_rate=0.25,
        work_hours=24,
        work_weeks=48,
        time_off_balance={"vacation": 10},
        certifications=[],
        skills=["painting"],
    ),
    Employee(
        employee_id="E002",
        first_name="Bob",
        last_name="Jones",
        date_of_birth=date(1985, 7, 20),
        gender="M",
        marital_status="Married",
        nationality="USA",
        social_security_number="987-65-4321",
        address="456 Oak St",
        phone_number="555-5678",
        email="bob@example.com",
        emergency_contact={"name": "Alice Jones", "phone": "555-1234"},
        job_title="Electrician",
        department="Electrical",
        manager_id=None,
        employment_type="full-time",
        start_date=date(2025, 1, 1),
        end_date=None,
        status="active",
        salary=55000,
        fringe_benefits_rate=0.25,
        work_hours=40,
        work_weeks=48,
        time_off_balance={"vacation": 12},
        certifications=[],
        skills=["wiring"],
    ),
    Employee(
        employee_id="E003",
        first_name="Charlie",
        last_name="Brown",
        date_of_birth=date(1992, 3, 15),
        gender="M",
        marital_status="Single",
        nationality="USA",
        social_security_number="555-55-5555",
        address="789 Pine St",
        phone_number="555-9012",
        email="charlie@example.com",
        emergency_contact={"name": "David Brown", "phone": "555-3456"},
        job_title="Cleaner",
        department="Cleaning",
        manager_id=None,
        employment_type="full-time",
        start_date=date(2025, 1, 1),
        end_date=None,
        status="active",
        salary=90000,
        fringe_benefits_rate=0.25,
        work_hours=10,
        work_weeks=48,
        time_off_balance={"vacation": 8},
        certifications=[],
        skills=["cleaning"],
    ),
]

session.add_all(employees)
session.commit()

# ----------------------------
# 5️⃣ Seed Gigs
# ----------------------------
gigs = [
    Gig(
        name="Office Renovation",
        description="Renovate office rooms.",
        organization="Acme Corp",
        environment="Office",
        revenue=10000.0,
        corporation_id=corp.id 
    ),
    Gig(
        name="Window Cleaning",
        description="Clean all office windows.",
        organization="Acme Corp",
        environment="Office",
        revenue=2000.0,
        corporation_id=corp.id
    ),
]
session.add_all(gigs)
session.commit()



# ----------------------------
# 1️⃣ Capital Events
# ----------------------------
capital_events = [
    CapitalEvent(
        corporation_id=corp.id,
        type="equity",
        amount=150000.0,
        date=date(2025, 1, 1),
        description="Initial capital injection",
    ),
    CapitalEvent(
        corporation_id=corp.id,
        type="debt",
        amount=50000.0,
        date=date(2025, 1, 15),
        description="Bank loan",
    ),
]
session.add_all(capital_events)
session.commit()

# ----------------------------
# 1️⃣ Payroll Run + Paychecks + YTD
# ----------------------------
payroll_run = PayrollRun(
    corporation_id=corp.id,
    period_start=date(2025, 1, 1),
    period_end=date(2025, 1, 15),
    run_date=date(2025, 1, 15),
    quarter=1,
)
session.add(payroll_run)
session.commit()

paychecks = [
    Paycheck(
        payroll_run_id=payroll_run.id,
        employee_id=employees[0].id,
        wages=2500,
        futa_tax=15,
        social_security_tax=155,
        medicare_tax=36.25,
        additional_medicare_tax=0,
        total_fica_tax=191.25,
        ytd_wages_after=2500,
        quarter=1,
    ),
    Paycheck(
        payroll_run_id=payroll_run.id,
        employee_id=employees[1].id,
        wages=2300,
        futa_tax=13.8,
        social_security_tax=142.6,
        medicare_tax=33.35,
        additional_medicare_tax=0,
        total_fica_tax=175.95,
        ytd_wages_after=2300,
        quarter=1,
    ),
]
session.add_all(paychecks)

ytd = [
    EmployeeYTDWages(employee_id=employees[0].id, year=2025, ytd_wages=2500),
    EmployeeYTDWages(employee_id=employees[1].id, year=2025, ytd_wages=2300),
]
session.add_all(ytd)
session.commit()

# ----------------------------
# 1️⃣ Overhead, Monthly Expenses, COGS
# ----------------------------
overhead = OverheadEntry(
    corporation_id=corp.id,
    period_start=date(2025, 1, 1),
    period_end=date(2025, 1, 31),
    rent_mortgage=3000,
    salaries=0,
    utilities=800,
    insurance=500,
    marketing=600,
    professional_fees=400,
    office_supplies=200,
)
session.add(overhead)

monthly = MonthlyExpense(
    corporation_id=corp.id,
    month=date(2025, 1, 1),
    rent=3000,
    utilities=800,
    insurance=500,
)
session.add(monthly)

cogs = COGSEntry(
    corporation_id=corp.id,
    period="monthly",
    raw_materials=1200,
    labor_costs=4800,
    overhead=5500,
    other_costs=300,
)
session.add(cogs)
session.commit()


# ----------------------------
# 1️⃣ Income Events + Employee Gig Hours
# ----------------------------
income = [
    IncomeEvent(
        corporation_id=corp.id,
        gig_id=gigs[0].id,
        amount=8000,
        date=date(2025, 1, 20),
        description="Office renovation milestone payment",
    ),
    IncomeEvent(
        corporation_id=corp.id,
        gig_id=gigs[1].id,
        amount=2000,
        date=date(2025, 1, 25),
        description="Window cleaning completed",
    ),
]
session.add_all(income)

hours = [
    EmployeeGigHours(
        employee_id=employees[0].id,
        gig_id=gigs[0].id,
        date=date(2025, 1, 10),
        hours_worked=20,
    ),
    EmployeeGigHours(
        employee_id=employees[1].id,
        gig_id=gigs[0].id,
        date=date(2025, 1, 11),
        hours_worked=18,
    ),
]
session.add_all(hours)
session.commit()

# ----------------------------
# 1️⃣ Taxes + Financial Snapshot
# ----------------------------
tax_estimate = TaxEstimate(
    corporation_id=corp.id,
    year=2025,
    taxable_income=15000,
    federal_tax=3150,
    state_tax=750,
    credits_applied=0,
    total_tax=3900,
)
session.add(tax_estimate)
session.commit()

installments = [
    TaxInstallment(
        tax_estimate_id=tax_estimate.id,
        quarter=q,
        amount_due=975,
        amount_paid=0,
        paid_date=None,
    )
    for q in range(1, 5)
]
session.add_all(installments)

# ===============================
# FinancialSnapshot for single corporation
# ===============================

snapshot = FinancialSnapshot(
    corporation_id=corp.id,
    period="2025-Q1",
    gross_income=30000,        # income placeholder
    cogs=25000,                # cost of goods sold placeholder
    salaries=8000,             # payroll/wages placeholder
    operating_expenses=10000,  # other expenses
    taxable_income=30000 - 25000 - 10000,  # computed gross - COGS - expenses
    net_income=(30000 - 25000 - 10000) - 8000,  # taxable - salaries
    computed_by="seed.py",
    computed_at=datetime.utcnow(),
    source_row_counts={
        "income_events": 6,
        "cogs_entries": 5,
        "overhead_entries": 4,
        "paychecks": 0,  # update if you have paychecks in seed
    },
)

session.add(snapshot)
session.commit()

# ----------------------------
# 3️⃣ Seed Tools
# ----------------------------
tools = [
    Tool(name="Hammer", cost_per_unit=15.0),
    Tool(name="Paint Roller", cost_per_unit=7.5),
    Tool(name="Ladder", cost_per_unit=50.0),
]
session.add_all(tools)
session.commit()

# ----------------------------
# 4️⃣ Seed Supplies
# ----------------------------
supplies = [
    Supply(name="Paint Bucket", cost_per_unit=25.0),
    Supply(name="Electrical Wire", cost_per_unit=10.0),
]
session.add_all(supplies)
session.commit()

# ----------------------------
# 6️⃣ Seed Tasks linked to Gigs
# ----------------------------
tasks = [
    Task(
        name="Paint walls",
        duration_minutes=180,
        task_type="Maintenance",
        gig=gigs[0],
    ),
    Task(
        name="Install lights",
        duration_minutes=120,
        task_type="Electrical",
        gig=gigs[0],
    ),
    Task(
        name="Clean windows",
        duration_minutes=90,
        task_type="Cleaning",
        gig=gigs[1],
    ),
]
session.add_all(tasks)
session.commit()

# ----------------------------
# 7️⃣ Seed Task Groups
# ----------------------------
tg1 = TaskGroup(name="Morning Shift", tasks=[tasks[0], tasks[1]])
tg2 = TaskGroup(name="Afternoon Shift", tasks=[tasks[2]])
session.add_all([tg1, tg2])
session.commit()

# ----------------------------
# 8️⃣ Assign Employees to Tasks
# ----------------------------
tasks[0].assigned_persons = [employees[0], employees[1]]
tasks[1].assigned_persons = [employees[1]]
tasks[2].assigned_persons = [employees[2]]
session.commit()

# ----------------------------
# 9️⃣ Assign Tools to Tasks
# ----------------------------
tasks[0].tools = [tools[1], tools[2]]  # Paint Roller, Ladder
tasks[1].tools = [tools[2]]            # Ladder
tasks[2].tools = [tools[2]]            # Ladder
session.commit()

# ----------------------------
# 🔟 Assign Supplies to Tasks (association objects)
# ----------------------------
task_supplies_links = [
    TaskSupply(task=tasks[0], supply=supplies[0], quantity_used=3),
    TaskSupply(task=tasks[1], supply=supplies[1], quantity_used=5),
]
session.add_all(task_supplies_links)
session.commit()

# ----------------------------
# 11️⃣ Assign Employees to Gigs
# ----------------------------
gigs[0].employees = [employees[0], employees[1]]
gigs[1].employees = [employees[2]]
session.commit()

# ----------------------------
# 12️⃣ Assign Tools to Gigs
# ----------------------------
gigs[0].tools = [tools[0], tools[1]]  # Hammer, Paint Roller
gigs[1].tools = [tools[2]]            # Ladder
session.commit()

print("Database seeded successfully!")

