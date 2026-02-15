from flask import Blueprint, jsonify
from app.services.sec_service import fetch_company_data_by_ticker

ticker_bp = Blueprint("ticker", __name__, url_prefix="/api/ticker")


@ticker_bp.route("/<ticker>", methods=["GET"])
def ticker_lookup(ticker):
    company = fetch_company_data_by_ticker(ticker)

    if not company:
        return jsonify({
            "success": False,
            "error": f'Ticker "{ticker.upper()}" not found'
        }), 404

    return jsonify({
        "success": True,
        "data": company
    }), 200
