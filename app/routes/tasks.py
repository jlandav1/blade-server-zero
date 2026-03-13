from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.task import Task

bp = Blueprint("tasks", __name__, url_prefix="/tasks")

@bp.route("/", methods=["GET"])
def list_tasks():
    tasks = Task.query.all()
    return jsonify([
        {
            "id": t.id,
            "name": t.name,
            "duration_minutes": t.duration_minutes,
            "task_type": t.task_type
        }
        for t in tasks
    ])

@bp.route("/", methods=["POST"])
def create_task():
    data = request.json
    task = Task(**data)
    db.session.add(task)
    db.session.commit()
    return {"id": task.id}, 201