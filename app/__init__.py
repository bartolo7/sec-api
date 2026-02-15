import os
from flask import Flask
from app.core.config import Config
from app.core.logging import setup_logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.api.routes.health import health_bp
from app.api.routes.ticker import ticker_bp
from app.api.routes.report import report_bp
from app.services.sec_service import refresh_company_data

scheduler = BackgroundScheduler()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    setup_logging(app)

    # Register blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(ticker_bp)
    app.register_blueprint(report_bp)

    if os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
        with app.app_context():
            print("Initializing company data...")
            refresh_company_data()

        # Schedule daily refresh at 7:00 AM
        if not scheduler.running:
            scheduler.add_job(
                func=refresh_company_data,
                trigger=CronTrigger(hour=7, minute=0),  # 7:00 AM
                id='refresh_company_data',
                name='Refresh company data daily at 7:00 AM',
                replace_existing=True
            )
            scheduler.start()
            print("Scheduler started: Daily refresh at 7:00 AM")

    return app