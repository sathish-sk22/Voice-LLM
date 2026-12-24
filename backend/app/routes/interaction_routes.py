from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.controllers import interaction_controller

interaction_bp = Blueprint("interactions", __name__, url_prefix="/api/v1/interactions")

interaction_bp.route("", methods=["POST"])(jwt_required()(interaction_controller.create_interaction))
interaction_bp.route("", methods=["GET"])(jwt_required()(interaction_controller.list_interactions))
interaction_bp.route("/<int:interaction_id>", methods=["GET"])(jwt_required()(interaction_controller.get_interaction))
interaction_bp.route("/<int:interaction_id>", methods=["PUT"])(jwt_required()(interaction_controller.update_interaction))
