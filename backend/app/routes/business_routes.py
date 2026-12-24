from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.controllers import business_controller

business_bp = Blueprint("business", __name__, url_prefix="/api/v1/business")

business_bp.route("/profile", methods=["GET"])(jwt_required()(business_controller.get_profile))
business_bp.route("/profile", methods=["PUT"])(jwt_required()(business_controller.update_profile))
business_bp.route("/onboarding", methods=["GET"])(jwt_required()(business_controller.get_onboarding))
business_bp.route("/onboarding", methods=["PUT"])(jwt_required()(business_controller.update_onboarding))
