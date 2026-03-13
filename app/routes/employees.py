from flask import Blueprint, jsonify
from app.models.employee import Employee

bp = Blueprint("employees", __name__, url_prefix="/employees")

@bp.route("/count", methods=["GET"])
def count_employees():
    total = Employee.query.count()
    return jsonify({"total_employees": total})

@bp.route("/salaries", methods=["GET"])
def employees_salaries():
    employees = Employee.query.all()
    return jsonify([{ "employee_id": e.employee_id, "salary": e.salary } for e in employees])