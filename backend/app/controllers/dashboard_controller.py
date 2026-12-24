from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from app.services import dashboard_service


def overview():
    user_id = int(get_jwt_identity())
    payload, status = dashboard_service.get_overview(user_id)
    return jsonify(payload), status


def lead_statistics():
    user_id = int(get_jwt_identity())
    payload, status = dashboard_service.get_lead_statistics(user_id)
    return jsonify(payload), status


def campaign_statistics():
    user_id = int(get_jwt_identity())
    payload, status = dashboard_service.get_campaign_statistics(user_id)
    return jsonify(payload), status
