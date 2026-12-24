import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHashError
from flask import current_app
from werkzeug.security import check_password_hash as legacy_check_password_hash
from flask_jwt_extended import create_access_token, create_refresh_token
from app.extensions import db, revoked_tokens
from app.models.user import User
from app.models.business import Business
from app.models.business_member import BusinessMember
from app.models.activity_log import ActivityLog
from app.utils.validators import is_valid_email, validate_required_fields

_argon2 = PasswordHasher()


def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2id."""
    return _argon2.hash(password)


def verify_password(stored_hash: str, password: str) -> tuple[bool, bool]:
    """Verify password against Argon2id (or legacy Werkzeug) hash.

    Returns (is_valid, needs_rehash).
    """
    if stored_hash.startswith("$argon2"):
        try:
            _argon2.verify(stored_hash, password)
            return True, _argon2.check_needs_rehash(stored_hash)
        except (VerifyMismatchError, InvalidHashError):
            return False, False
    # Legacy hash fallback for existing accounts
    is_valid = legacy_check_password_hash(stored_hash, password)
    return is_valid, is_valid


def serialize_user(user: User) -> dict:
    """Convert a User model into a safe JSON dictionary (no password_hash!)."""
    return {
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role,
        "is_active": user.is_active,
        "preferences": user.preferences or {},
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


def serialize_business(business: Business | None) -> dict | None:
    """Convert a Business model into a JSON dictionary."""
    if not business:
        return None
    return {
        "id": business.id,
        "name": business.name,
        "category": business.category,
        "location": business.location,
        "phone": business.phone,
        "email": business.email,
        "website": business.website,
        "description": business.description,
        "created_at": business.created_at.isoformat() if business.created_at else None,
    }


def register_user(data: dict) -> tuple[dict, int]:
    """Register a new user, create their Business + BusinessMember, and return JWTs."""
    missing = validate_required_fields(data, ["full_name", "email", "password"])
    if missing:
        return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    email = data["email"].strip().lower()
    if not is_valid_email(email):
        return {"error": "Invalid email format"}, 400

    password = data["password"]
    if len(password) < 6:
        return {"error": "Password must be at least 6 characters long"}, 400

    if User.query.filter_by(email=email).first():
        return {"error": "An account with this email already exists"}, 409

    full_name = data["full_name"].strip()
    business_name = (data.get("business_name") or f"{full_name}'s Business").strip()

    user = User(
        full_name=full_name,
        email=email,
        password_hash=hash_password(password),
        role="owner",
        preferences={"theme": "light", "email_notifications": True},
    )
    db.session.add(user)
    db.session.flush()

    business = Business(
        user_id=user.id,
        name=business_name,
        category=(data.get("business_category") or "").strip() or None,
        location=(data.get("location") or "").strip() or None,
    )
    db.session.add(business)
    db.session.flush()

    member = BusinessMember(
        business_id=business.id,
        user_id=user.id,
        role="owner",
        is_active=True,
    )
    db.session.add(member)

    log = ActivityLog(
        user_id=user.id,
        business_id=business.id,
        action="user_registered",
        entity_type="user",
        entity_id=user.id,
        details=f"Registered account for {email}",
    )
    db.session.add(log)
    db.session.commit()

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    return {
        "message": "Registration successful",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": serialize_user(user),
        "business": serialize_business(business),
    }, 201


def login_user(data: dict) -> tuple[dict, int]:
    """Verify credentials with Argon2id and return JWT access + refresh tokens."""
    missing = validate_required_fields(data, ["email", "password"])
    if missing:
        return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    email = data["email"].strip().lower()
    user = User.query.filter_by(email=email).first()
    if not user:
        return {"error": "Invalid email or password"}, 401

    is_valid, needs_rehash = verify_password(user.password_hash, data["password"])
    if not is_valid:
        return {"error": "Invalid email or password"}, 401

    if not user.is_active:
        return {"error": "Account is deactivated"}, 403

    if needs_rehash:
        user.password_hash = hash_password(data["password"])
        db.session.commit()

    business = Business.query.filter_by(user_id=user.id).first()
    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return {
        "message": "Login successful",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": serialize_user(user),
        "business": serialize_business(business),
    }, 200


def refresh_access_token(user_id: int) -> tuple[dict, int]:
    """Issue a new access token from a valid refresh token."""
    user = db.session.get(User, user_id)
    if not user or not user.is_active:
        return {"error": "User not found or inactive"}, 401
    return {"access_token": create_access_token(identity=str(user.id))}, 200


def logout_token(jti: str) -> tuple[dict, int]:
    """Revoke the current JWT token ID."""
    revoked_tokens.add(jti)
    return {"message": "Logged out successfully"}, 200


def get_current_user_profile(user_id: int) -> tuple[dict, int]:
    """Fetch the authenticated user and their primary business."""
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "User not found"}, 404

    business = Business.query.filter_by(user_id=user.id).first()
    return {
        "user": serialize_user(user),
        "business": serialize_business(business),
    }, 200


def update_user_profile(user_id: int, data: dict) -> tuple[dict, int]:
    """Update user profile, preferences, and business profile."""
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "User not found"}, 404

    if "full_name" in data and str(data["full_name"]).strip():
        user.full_name = str(data["full_name"]).strip()

    if "preferences" in data and isinstance(data["preferences"], dict):
        merged = dict(user.preferences or {})
        merged.update(data["preferences"])
        user.preferences = merged

    business = Business.query.filter_by(user_id=user.id).first()
    business_data = data.get("business")
    if business and isinstance(business_data, dict):
        for field in ["name", "category", "location", "phone", "email", "website", "description"]:
            if field in business_data:
                val = business_data[field]
                if field == "name" and (not val or not str(val).strip()):
                    continue
                setattr(business, field, val.strip() if isinstance(val, str) else val)

    db.session.commit()
    return {
        "message": "Profile updated successfully",
        "user": serialize_user(user),
        "business": serialize_business(business),
    }, 200


def change_password(user_id: int, data: dict) -> tuple[dict, int]:
    """Verify current password and store a new Argon2id hashed password."""
    missing = validate_required_fields(data, ["current_password", "new_password"])
    if missing:
        return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    user = db.session.get(User, user_id)
    if not user:
        return {"error": "User not found"}, 404

    is_valid, _ = verify_password(user.password_hash, data["current_password"])
    if not is_valid:
        return {"error": "Current password is incorrect"}, 401

    if len(data["new_password"]) < 6:
        return {"error": "New password must be at least 6 characters long"}, 400

    user.password_hash = hash_password(data["new_password"])
    db.session.commit()
    return {"message": "Password changed successfully"}, 200


def forgot_password(data: dict) -> tuple[dict, int]:
    """Generate a time-limited password reset token."""
    missing = validate_required_fields(data, ["email"])
    if missing:
        return {"error": "Email is required"}, 400

    email = data["email"].strip().lower()
    user = User.query.filter_by(email=email).first()
    response = {
        "message": "If an account exists for that email, password reset instructions have been generated."
    }
    if not user:
        return response, 200

    raw_token = secrets.token_urlsafe(32)
    user.reset_token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    user.reset_token_expires_at = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(minutes=30)
    db.session.commit()

    # Never expose raw reset tokens in production responses
    if current_app.debug or current_app.testing:
        response["reset_token"] = raw_token
    return response, 200


def reset_password(data: dict) -> tuple[dict, int]:
    """Verify reset token and update password with Argon2id."""
    missing = validate_required_fields(data, ["token", "new_password"])
    if missing:
        return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    if len(data["new_password"]) < 6:
        return {"error": "New password must be at least 6 characters long"}, 400

    token_hash = hashlib.sha256(data["token"].strip().encode("utf-8")).hexdigest()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    user = User.query.filter_by(reset_token_hash=token_hash).first()

    if not user or not user.reset_token_expires_at or user.reset_token_expires_at < now:
        return {"error": "Invalid or expired reset token"}, 400

    user.password_hash = hash_password(data["new_password"])
    user.reset_token_hash = None
    user.reset_token_expires_at = None
    db.session.commit()
    return {"message": "Password has been reset successfully"}, 200
