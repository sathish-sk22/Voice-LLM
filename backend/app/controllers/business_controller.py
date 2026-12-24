from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity
from app.services import business_service


def get_profile():
    user_id = int(get_jwt_identity())
    payload, status = business_service.get_business_profile(user_id)
    return jsonify(payload), status


def update_profile():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = business_service.update_business_profile(user_id, data)
    return jsonify(payload), status


def get_onboarding():
    user_id = int(get_jwt_identity())
    payload, status = business_service.get_onboarding_status(user_id)
    return jsonify(payload), status


def update_onboarding():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = business_service.update_onboarding(user_id, data)
    return jsonify(payload), status
