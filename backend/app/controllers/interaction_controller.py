from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity
from app.services import interaction_service


def create_interaction():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = interaction_service.create_interaction(user_id, data)
    return jsonify(payload), status


def list_interactions():
    user_id = int(get_jwt_identity())
    filters = {
        "search": request.args.get("search"),
        "interaction_type": request.args.get("interaction_type"),
        "lead_id": request.args.get("lead_id"),
        "page": request.args.get("page", 1),
        "per_page": request.args.get("per_page", 20),
    }
    payload, status = interaction_service.list_interactions(user_id, filters)
    return jsonify(payload), status


def get_interaction(interaction_id: int):
    user_id = int(get_jwt_identity())
    payload, status = interaction_service.get_interaction(user_id, interaction_id)
    return jsonify(payload), status


def update_interaction(interaction_id: int):
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = interaction_service.update_interaction(user_id, interaction_id, data)
    return jsonify(payload), status
