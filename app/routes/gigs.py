from flask import Blueprint, jsonify, request
from app.extensions import db
from app.models.gig import Gig

bp = Blueprint("gigs", __name__, url_prefix="/gigs")

@bp.route("/", methods=["GET"])
def list_gigs():
    gigs = Gig.query.all()
    return jsonify([
        {
            "id": g.id,
            "name": g.name,
            "organization": g.organization,
            "environment": g.environment,
            "revenue": g.revenue,
        }
        for g in gigs
    ])

@bp.route("/", methods=["POST"])
def create_gig():
    data = request.json
    gig = Gig(**data)
    db.session.add(gig)
    db.session.commit()
    return {"id": gig.id}, 201