from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from app.services import analytics_service


def leads():
    user_id = int(get_jwt_identity())
    payload, status = analytics_service.lead_analytics(user_id)
    return jsonify(payload), status


def campaigns():
    user_id = int(get_jwt_identity())
    payload, status = analytics_service.campaign_analytics(user_id)
    return jsonify(payload), status


def interactions():
    user_id = int(get_jwt_identity())
    payload, status = analytics_service.interaction_analytics(user_id)
    return jsonify(payload), status


def followups():
    user_id = int(get_jwt_identity())
    payload, status = analytics_service.followup_analytics(user_id)
    return jsonify(payload), status
