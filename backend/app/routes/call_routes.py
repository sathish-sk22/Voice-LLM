from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.controllers import call_controller

call_bp = Blueprint("calls", __name__, url_prefix="/api/v1/calls")

call_bp.route("", methods=["POST"])(jwt_required()(call_controller.create_call))
call_bp.route("", methods=["GET"])(jwt_required()(call_controller.list_calls))
call_bp.route("/<int:call_id>", methods=["GET"])(jwt_required()(call_controller.get_call))
