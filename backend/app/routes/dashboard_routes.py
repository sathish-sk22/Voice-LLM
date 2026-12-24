from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.controllers import dashboard_controller

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/v1/dashboard")

dashboard_bp.route("/overview", methods=["GET"])(jwt_required()(dashboard_controller.overview))
dashboard_bp.route("/lead-statistics", methods=["GET"])(jwt_required()(dashboard_controller.lead_statistics))
dashboard_bp.route("/campaign-statistics", methods=["GET"])(jwt_required()(dashboard_controller.campaign_statistics))
