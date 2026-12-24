from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity
from app.services import campaign_service


def create_campaign():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = campaign_service.create_campaign(user_id, data)
    return jsonify(payload), status


def list_campaigns():
    user_id = int(get_jwt_identity())
    filters = {
        "status": request.args.get("status"),
        "search": request.args.get("search"),
    }
    payload, status = campaign_service.list_campaigns(user_id, filters)
    return jsonify(payload), status


def get_campaign(campaign_id: int):
    user_id = int(get_jwt_identity())
    payload, status = campaign_service.get_campaign(user_id, campaign_id)
    return jsonify(payload), status


def update_campaign(campaign_id: int):
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = campaign_service.update_campaign(user_id, campaign_id, data)
    return jsonify(payload), status


def update_campaign_status(campaign_id: int):
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = campaign_service.update_campaign_status(user_id, campaign_id, data)
    return jsonify(payload), status


def delete_campaign(campaign_id: int):
    user_id = int(get_jwt_identity())
    payload, status = campaign_service.delete_campaign(user_id, campaign_id)
    return jsonify(payload), status


def add_leads(campaign_id: int):
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = campaign_service.add_leads_to_campaign(user_id, campaign_id, data)
    return jsonify(payload), status


def remove_lead(campaign_id: int, lead_id: int):
    user_id = int(get_jwt_identity())
    payload, status = campaign_service.remove_lead_from_campaign(
        user_id, campaign_id, lead_id
    )
    return jsonify(payload), status


def list_campaign_leads(campaign_id: int):
    user_id = int(get_jwt_identity())
    payload, status = campaign_service.get_campaign_leads(user_id, campaign_id)
    return jsonify(payload), status


def review_campaign(campaign_id: int):
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = campaign_service.review_campaign(user_id, campaign_id, data)
    return jsonify(payload), status
