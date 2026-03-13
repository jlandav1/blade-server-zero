from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import (
    COGSEntry,
    OverheadEntry,
    MonthlyExpense,
    IncomeEvent,
    EmployeeGigHours,
)

finance_bp = Blueprint("finance", __name__)


@finance_bp.post("/cogs")
def add_cogs_entry():
    entry = COGSEntry(**request.json)
    db.session.add(entry)
    db.session.commit()
    return jsonify({"id": entry.id}), 201


@finance_bp.post("/overhead")
def add_overhead():
    entry = OverheadEntry(**request.json)
    db.session.add(entry)
    db.session.commit()
    return jsonify({"id": entry.id}), 201


@finance_bp.post("/monthly-expenses")
def add_monthly_expenses():
    expense = MonthlyExpense(**request.json)
    db.session.merge(expense)  # idempotent
    db.session.commit()
    return jsonify({"status": "saved"}), 201


@finance_bp.post("/income")
def add_income_event():
    event = IncomeEvent(**request.json)
    db.session.add(event)
    db.session.commit()
    return jsonify({"id": event.id}), 201


@finance_bp.post("/hours")
def record_employee_hours():
    record = EmployeeGigHours(**request.json)
    db.session.merge(record)
    db.session.commit()
    return jsonify({"status": "hours recorded"}), 201