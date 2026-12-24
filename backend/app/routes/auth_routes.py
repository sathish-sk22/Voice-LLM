from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.controllers import auth_controller
from app.extensions import limiter

auth_bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")

auth_bp.route("/register", methods=["POST"])(
    limiter.limit("10 per minute")(auth_controller.register)
)
auth_bp.route("/login", methods=["POST"])(
    limiter.limit("15 per minute")(auth_controller.login)
)
auth_bp.route("/refresh", methods=["POST"])(
    jwt_required(refresh=True)(auth_controller.refresh)
)
auth_bp.route("/logout", methods=["POST"])(jwt_required()(auth_controller.logout))
auth_bp.route("/me", methods=["GET"])(jwt_required()(auth_controller.me))
auth_bp.route("/profile", methods=["PUT"])(jwt_required()(auth_controller.update_profile))
auth_bp.route("/password", methods=["PUT"])(jwt_required()(auth_controller.update_password))
auth_bp.route("/forgot-password", methods=["POST"])(
    limiter.limit("5 per minute")(auth_controller.forgot_password)
)
auth_bp.route("/reset-password", methods=["POST"])(
    limiter.limit("5 per minute")(auth_controller.reset_password)
)
