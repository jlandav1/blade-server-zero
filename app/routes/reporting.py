from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import FinancialSnapshot

reporting_bp = Blueprint("reporting", __name__)


@reporting_bp.post("/snapshot")
def create_snapshot():
    snapshot = FinancialSnapshot(**request.json)
    db.session.add(snapshot)
    db.session.commit()
    return jsonify({"status": "snapshot saved"}), 201


@reporting_bp.get("/snapshot/<int:corp_id>/<period>")
def get_snapshot(corp_id, period):
    snap = FinancialSnapshot.query.get((corp_id, period))
    if not snap:
        return jsonify({"error": "not found"}), 404

    return jsonify({
        "gross_income": snap.gross_income,
        "cogs": snap.cogs,
        "operating_expenses": snap.operating_expenses,
        "taxable_income": snap.taxable_income,
        "net_income": snap.net_income,
    })
