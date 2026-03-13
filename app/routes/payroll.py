from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import PayrollRun, Paycheck, EmployeeYTDWages

payroll_bp = Blueprint("payroll", __name__)


@payroll_bp.post("/runs")
def create_payroll_run():
    data = request.json
    run = PayrollRun(
        corporation_id=data["corporation_id"],
        period_start=data["period_start"],
        period_end=data["period_end"],
        run_date=data["run_date"],
        quarter=data["quarter"],
    )
    db.session.add(run)
    db.session.commit()
    return jsonify({"id": run.id}), 201


@payroll_bp.post("/paychecks")
def create_paycheck():
    data = request.json
    paycheck = Paycheck(**data)
    db.session.add(paycheck)
    db.session.commit()
    return jsonify({"id": paycheck.id}), 201


@payroll_bp.get("/ytd/<int:employee_id>/<int:year>")
def get_ytd_wages(employee_id, year):
    record = EmployeeYTDWages.query.get((employee_id, year))
    if not record:
        return jsonify({"ytd_wages": 0})
    return jsonify({"ytd_wages": record.ytd_wages})