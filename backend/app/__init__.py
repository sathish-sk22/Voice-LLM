import logging
from flask import Flask, jsonify
from app.config import get_config
from app.extensions import cors, db, migrate, jwt, limiter, revoked_tokens
from app.errors.handlers import register_error_handlers
from app.middleware.security import register_security_headers
from app.routes.health_routes import health_bp
from app.routes.auth_routes import auth_bp
from app.routes.business_routes import business_bp
from app.routes.lead_routes import lead_bp
from app.routes.campaign_routes import campaign_bp
from app.routes.document_routes import document_bp
from app.routes.call_routes import call_bp
from app.routes.followup_routes import followup_bp
from app.routes.dashboard_routes import dashboard_bp
from app.routes.interaction_routes import interaction_bp
from app.routes.analytics_routes import analytics_bp


def create_app(config_class=None) -> Flask:
    """Application Factory: creates and configures the Flask app."""
    app = Flask(__name__)
    cfg = config_class or get_config()
    app.config.from_object(cfg)

    logging.basicConfig(
        level=logging.INFO if not app.debug else logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # Initialize Flask extensions
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config.get("CORS_ORIGINS", ["*"])}},
    )
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    limiter.init_app(app)

    # Configure JWT callbacks for blocklist & clean JSON errors
    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(_jwt_header, jwt_payload):
        return jwt_payload["jti"] in revoked_tokens

    @jwt.revoked_token_loader
    def revoked_token_callback(_jwt_header, _jwt_payload):
        return jsonify({"error": "Token has been revoked. Please log in again."}), 401

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({"error": f"Authorization required: {error}"}), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({"error": f"Invalid token: {error}"}), 422

    # Register centralized error handlers and security headers
    register_error_handlers(app)
    register_security_headers(app)

    # Import models so SQLAlchemy and Flask-Migrate register all tables
    with app.app_context():
        from app import models  # noqa: F401

    # Register v1 Blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(business_bp)
    app.register_blueprint(lead_bp)
    app.register_blueprint(campaign_bp)
    app.register_blueprint(document_bp)
    app.register_blueprint(call_bp)
    app.register_blueprint(followup_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(interaction_bp)
    app.register_blueprint(analytics_bp)

    @app.route("/", methods=["GET"])
    def index():
        return jsonify({
            "service": app.config.get("APP_NAME", "VoiceReach AI"),
            "version": app.config.get("APP_VERSION", "1.0.0"),
            "status": "running",
            "endpoints": {
                "health": "/api/v1/health",
                "auth_register": "/api/v1/auth/register",
                "auth_login": "/api/v1/auth/login",
                "auth_refresh": "/api/v1/auth/refresh",
                "auth_me": "/api/v1/auth/me",
                "leads": "/api/v1/leads",
                "campaigns": "/api/v1/campaigns",
                "documents": "/api/v1/documents",
                "calls": "/api/v1/calls",
                "followups": "/api/v1/followups",
                "dashboard_overview": "/api/v1/dashboard/overview",
                "dashboard_leads": "/api/v1/dashboard/lead-statistics",
                "dashboard_campaigns": "/api/v1/dashboard/campaign-statistics",
            },
        }), 200

    return app
