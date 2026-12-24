from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.controllers import followup_controller

followup_bp = Blueprint("followups", __name__, url_prefix="/api/v1/followups")

followup_bp.route("", methods=["POST"])(jwt_required()(followup_controller.create_followup))
followup_bp.route("", methods=["GET"])(jwt_required()(followup_controller.list_followups))
followup_bp.route("/<int:followup_id>", methods=["PUT"])(jwt_required()(followup_controller.update_followup))
followup_bp.route("/<int:followup_id>", methods=["DELETE"])(jwt_required()(followup_controller.delete_followup))
