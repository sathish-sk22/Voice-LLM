from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity
from app.services import followup_service


def create_followup():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = followup_service.create_followup(user_id, data)
    return jsonify(payload), status


def list_followups():
    user_id = int(get_jwt_identity())
    filters = {
        "status": request.args.get("status"),
        "lead_id": request.args.get("lead_id"),
    }
    payload, status = followup_service.list_followups(user_id, filters)
    return jsonify(payload), status


def update_followup(followup_id: int):
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = followup_service.update_followup(user_id, followup_id, data)
    return jsonify(payload), status


def delete_followup(followup_id: int):
    user_id = int(get_jwt_identity())
    payload, status = followup_service.delete_followup(user_id, followup_id)
    return jsonify(payload), status
