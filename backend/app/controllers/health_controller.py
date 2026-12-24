from flask import jsonify
from app.services.health_service import get_health_status


def health_check():
    """Controller for the health check endpoint."""
    payload = get_health_status()
    return jsonify(payload), 200
