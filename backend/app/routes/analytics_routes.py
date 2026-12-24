from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.controllers import analytics_controller

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/v1/analytics")

analytics_bp.route("/leads", methods=["GET"])(jwt_required()(analytics_controller.leads))
analytics_bp.route("/campaigns", methods=["GET"])(jwt_required()(analytics_controller.campaigns))
analytics_bp.route("/interactions", methods=["GET"])(jwt_required()(analytics_controller.interactions))
analytics_bp.route("/followups", methods=["GET"])(jwt_required()(analytics_controller.followups))
