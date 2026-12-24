from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.controllers import lead_controller

lead_bp = Blueprint("leads", __name__, url_prefix="/api/v1/leads")

lead_bp.route("", methods=["POST"])(jwt_required()(lead_controller.create_lead))
lead_bp.route("", methods=["GET"])(jwt_required()(lead_controller.list_leads))
lead_bp.route("/bulk-status", methods=["PATCH"])(jwt_required()(lead_controller.bulk_update_status))
lead_bp.route("/import", methods=["POST"])(jwt_required()(lead_controller.import_leads))
lead_bp.route("/export", methods=["GET"])(jwt_required()(lead_controller.export_leads))
lead_bp.route("/<int:lead_id>", methods=["GET"])(jwt_required()(lead_controller.get_lead))
lead_bp.route("/<int:lead_id>", methods=["PUT"])(jwt_required()(lead_controller.update_lead))
lead_bp.route("/<int:lead_id>", methods=["DELETE"])(jwt_required()(lead_controller.delete_lead))
lead_bp.route("/<int:lead_id>/eligibility", methods=["GET"])(jwt_required()(lead_controller.get_eligibility))
lead_bp.route("/<int:lead_id>/eligibility", methods=["PUT"])(jwt_required()(lead_controller.update_eligibility))
