from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.controllers import campaign_controller

campaign_bp = Blueprint("campaigns", __name__, url_prefix="/api/v1/campaigns")

campaign_bp.route("", methods=["POST"])(jwt_required()(campaign_controller.create_campaign))
campaign_bp.route("", methods=["GET"])(jwt_required()(campaign_controller.list_campaigns))
campaign_bp.route("/<int:campaign_id>", methods=["GET"])(jwt_required()(campaign_controller.get_campaign))
campaign_bp.route("/<int:campaign_id>", methods=["PUT"])(jwt_required()(campaign_controller.update_campaign))
campaign_bp.route("/<int:campaign_id>/status", methods=["PATCH"])(jwt_required()(campaign_controller.update_campaign_status))
campaign_bp.route("/<int:campaign_id>", methods=["DELETE"])(jwt_required()(campaign_controller.delete_campaign))
campaign_bp.route("/<int:campaign_id>/leads", methods=["POST"])(jwt_required()(campaign_controller.add_leads))
campaign_bp.route("/<int:campaign_id>/leads", methods=["GET"])(jwt_required()(campaign_controller.list_campaign_leads))
campaign_bp.route("/<int:campaign_id>/review", methods=["POST"])(jwt_required()(campaign_controller.review_campaign))
campaign_bp.route("/<int:campaign_id>/leads/<int:lead_id>", methods=["DELETE"])(jwt_required()(campaign_controller.remove_lead))
