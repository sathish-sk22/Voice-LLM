from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity
from app.services import call_service


def create_call():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = call_service.create_call_record(user_id, data)
    return jsonify(payload), status


def list_calls():
    user_id = int(get_jwt_identity())
    filters = {
        "lead_id": request.args.get("lead_id"),
        "campaign_id": request.args.get("campaign_id"),
        "call_status": request.args.get("call_status"),
        "page": request.args.get("page", 1),
        "per_page": request.args.get("per_page", 20),
    }
    payload, status = call_service.list_call_records(user_id, filters)
    return jsonify(payload), status


def get_call(call_id: int):
    user_id = int(get_jwt_identity())
    payload, status = call_service.get_call_record(user_id, call_id)
    return jsonify(payload), status
