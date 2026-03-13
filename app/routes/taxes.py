from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import TaxEstimate, TaxInstallment

taxes_bp = Blueprint("taxes", __name__)


@taxes_bp.post("/estimate")
def create_tax_estimate():
    estimate = TaxEstimate(**request.json)
    db.session.add(estimate)
    db.session.commit()
    return jsonify({"id": estimate.id}), 201


@taxes_bp.post("/installments")
def add_tax_installment():
    installment = TaxInstallment(**request.json)
    db.session.merge(installment)
    db.session.commit()
    return jsonify({"status": "installment recorded"}), 201