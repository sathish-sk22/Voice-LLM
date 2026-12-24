from flask import Blueprint
from app.controllers.health_controller import health_check

# A Blueprint groups related routes together, like a department in a store.
health_bp = Blueprint("health", __name__, url_prefix="/api/v1")

health_bp.route("/health", methods=["GET"])(health_check)
