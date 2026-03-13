from flask import Blueprint, jsonify
from app.models.task_group import TaskGroup

bp = Blueprint("reports", __name__, url_prefix="/reports")

@bp.route("/task-groups", methods=["GET"])
def task_group_summary():
    groups = TaskGroup.query.all()
    return jsonify([
        {
            "id": g.id,
            "name": g.name,
            "total_tasks": len(g.tasks),
            "total_duration_minutes": g.total_duration_minutes(),
            "total_supplies_cost": g.total_supplies_cost(),
        }
        for g in groups
    ])