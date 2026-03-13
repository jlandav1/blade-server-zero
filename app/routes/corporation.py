from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Corporation, CapitalEvent

corporations_bp = Blueprint("corporations", __name__)


@corporations_bp.post("/")
def create_corporation():
    data = request.json
    corp = Corporation(
        name=data["name"],
        state_tax_rate=data.get("state_tax_rate", 0.05),
    )
    db.session.add(corp)
    db.session.commit()
    return jsonify({"id": corp.id, "name": corp.name}), 201


@corporations_bp.get("/")
def list_corporations():
    corps = Corporation.query.all()
    return jsonify([
        {"id": c.id, "name": c.name, "debt": c.debt, "equity": c.equity}
        for c in corps
    ])


@corporations_bp.post("/<int:corp_id>/capital")
def add_capital_event(corp_id):
    data = request.json
    event = CapitalEvent(
        corporation_id=corp_id,
        type=data["type"],  # debt | equity
        amount=data["amount"],
        date=data["date"],
        description=data.get("description"),
    )
    db.session.add(event)
    db.session.commit()
    return jsonify({"status": "capital event recorded"}), 201