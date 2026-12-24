from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.controllers import document_controller

document_bp = Blueprint("documents", __name__, url_prefix="/api/v1/documents")

document_bp.route("", methods=["POST"])(jwt_required()(document_controller.upload_document))
document_bp.route("", methods=["GET"])(jwt_required()(document_controller.list_documents))
document_bp.route("/<int:doc_id>", methods=["GET"])(jwt_required()(document_controller.get_document))
document_bp.route("/<int:doc_id>/download", methods=["GET"])(jwt_required()(document_controller.download_document))
document_bp.route("/<int:doc_id>", methods=["DELETE"])(jwt_required()(document_controller.delete_document))
