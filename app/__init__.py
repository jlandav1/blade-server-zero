# app/__init__.py
import os
from flask import Flask
from app.paths import BASE_DIR
from app.config import Config, DevelopmentConfig
from app.extensions import db, migrate, csrf, jwt, mysql, twilio  # Import the "shells"


def create_app(config_class=DevelopmentConfig) -> Flask:
    app = Flask(__name__)
    
    # 1. Load Configuration
    # This pulls in your DB_USER, DB_DRIVER, etc.
    app.config.from_object(config_class)

    # Ensure filesystem session dir exists (side effect belongs here)
    session_dir = app.config.get("SESSION_FILE_DIR")
    if session_dir:
        session_dir.mkdir(parents=True, exist_ok=True)

    # 2. Initialize Extensions
    db.init_app(app)
    migrate.init_app(app, db)  # Migrate needs both the app and the db
    csrf.init_app(app)
    jwt.init_app(app)
    mysql.init_app(app)
    
    # 3. Initialize custom Twilio wrapper
    # This calls the custom init_app which sets up the Client
    twilio.init_app(app)

    # Import and register blueprints
    from app.models.contractor import Contractor
    from app.models.gig import Gig
    from app.models.contractor_gig import ContractorGig

    from app.routes import employee, gigs, tasks, reports
    app.register_blueprint(employee.bp)
    app.register_blueprint(gigs.bp)
    app.register_blueprint(tasks.bp)
    app.register_blueprint(reports.bp)

    return app

