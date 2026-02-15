from flask import Blueprint, jsonify
from app.services.sec_service import get_company_count

health_bp = Blueprint("health", __name__, url_prefix="/api/health")


@health_bp.route("", methods=["GET"])
def health_check():
    return jsonify({
        "status": "healthy",
        "companies_loaded": get_company_count()
    }), 200
