import logging
from flask import Flask, jsonify
from sqlalchemy.exc import OperationalError
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


def register_error_handlers(app: Flask) -> None:
    """Attach centralized JSON error handlers to the Flask application."""

    @app.errorhandler(400)
    def bad_request(error):
        msg = getattr(error, "description", "Bad request")
        return jsonify({"error": msg}), 400

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(413)
    def file_too_large(_error):
        return jsonify({"error": "File is too large. Maximum allowed size is 10 MB."}), 413

    @app.errorhandler(429)
    def rate_limit_exceeded(_error):
        return jsonify({"error": "Too many requests. Please slow down and try again."}), 429

    @app.errorhandler(OperationalError)
    def handle_db_error(error):
        logger.error("Database operational error: %s", error)
        return jsonify({
            "error": "Database connection failed. Check PostgreSQL and DATABASE_URL in .env, then run 'flask db upgrade'."
        }), 503

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if isinstance(error, HTTPException):
            return jsonify({"error": error.description}), error.code
        logger.exception("Unhandled server exception: %s", error)
        return jsonify({"error": "Internal server error"}), 500
