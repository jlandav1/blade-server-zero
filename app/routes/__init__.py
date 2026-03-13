from .corporation import corporations_bp
from .payroll import payroll_bp
from .finance import finance_bp
from .taxes import taxes_bp
from .reporting import reporting_bp

def register_routes(app):
    app.register_blueprint(corporations_bp, url_prefix="/api/corporations")
    app.register_blueprint(payroll_bp, url_prefix="/api/payroll")
    app.register_blueprint(finance_bp, url_prefix="/api/finance")
    app.register_blueprint(taxes_bp, url_prefix="/api/taxes")
    app.register_blueprint(reporting_bp, url_prefix="/api/reports")