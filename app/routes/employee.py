from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.employee import Employee

bp = Blueprint("employee", __name__, url_prefix="/employee")

@bp.route("/", methods=["GET"])
def list_employees():
    employees = Employee.query.all()
    return jsonify([
        {
            "id": e.id,
            "employee_id": e.employee_id,
            "first_name": e.first_name,
            "last_name": e.last_name,
            "salary": e.salary,
        }
        for e in employees
    ])

@bp.route("/", methods=["POST"])
def create_employee():
    data = request.json
    if Employee.query.filter_by(employee_id=data.get("employee_id")).first():
        return {"error": "Employee exists"}, 400

    emp = Employee(**data)
    db.session.add(emp)
    db.session.commit()

    return {"id": emp.id}, 201
