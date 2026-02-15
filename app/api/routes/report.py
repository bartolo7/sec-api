import os

from flask import Blueprint, send_file, jsonify, request, current_app
from app.services.sec_service import fetch_company_data_by_ticker
from app.services.sec_service import get_latest_10k

report_bp = Blueprint("report", __name__, url_prefix="/api/report")


@report_bp.route("/10k", methods=["GET"])
def get_10k_report():
    """Endpoint to return the 10-K report in PDF format"""
    ticker = request.args.get('ticker')

    if not ticker:
        current_app.logger.warning("No ticker provided")
        return jsonify({
            "success": False,
            "error": "Ticker parameter is required"
        }), 400

    current_app.logger.info(f"SEC 10-K report requested for ticker: {ticker.upper()}")
    company_data = fetch_company_data_by_ticker(ticker)
    
    if not company_data:
        current_app.logger.warning(f"Ticker '{ticker.upper()}' not found in SEC company list")
        return jsonify({
            "success": False,
            "error": f'Ticker "{ticker.upper()}" not found in SEC company database'
        }), 404

    pdf_path = get_latest_10k(company_data["cik_str"])
    
    if not pdf_path:
        current_app.logger.error(f"Failed to generate 10-K PDF for {ticker.upper()}")
        return jsonify({
            "success": False,
            "error": f"Failed to generate 10-K report for {ticker.upper()}"
        }), 500

    pdf_filename = os.path.basename(pdf_path)
    
    return send_file(
        pdf_path,
        mimetype="application/pdf",
        as_attachment=False,
        download_name=pdf_filename
    )
