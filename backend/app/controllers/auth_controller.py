from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, get_jwt
from app.services import auth_service


def register():
    data = request.get_json(silent=True) or {}
    payload, status = auth_service.register_user(data)
    return jsonify(payload), status


def login():
    data = request.get_json(silent=True) or {}
    payload, status = auth_service.login_user(data)
    return jsonify(payload), status


def refresh():
    user_id = int(get_jwt_identity())
    payload, status = auth_service.refresh_access_token(user_id)
    return jsonify(payload), status


def logout():
    jti = get_jwt()["jti"]
    payload, status = auth_service.logout_token(jti)
    return jsonify(payload), status


def me():
    user_id = int(get_jwt_identity())
    payload, status = auth_service.get_current_user_profile(user_id)
    return jsonify(payload), status


def update_profile():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = auth_service.update_user_profile(user_id, data)
    return jsonify(payload), status


def update_password():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = auth_service.change_password(user_id, data)
    return jsonify(payload), status


def forgot_password():
    data = request.get_json(silent=True) or {}
    payload, status = auth_service.forgot_password(data)
    return jsonify(payload), status


def reset_password():
    data = request.get_json(silent=True) or {}
    payload, status = auth_service.reset_password(data)
    return jsonify(payload), status
