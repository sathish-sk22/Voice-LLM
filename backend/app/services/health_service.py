from datetime import datetime, timezone
from flask import current_app
from sqlalchemy import text
from app.extensions import db


def get_health_status() -> dict:
    """Build the health status payload, including PostgreSQL connectivity."""
    db_status = "disconnected"
    db_error = None

    try:
        db.session.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as exc:
        db_error = str(exc).splitlines()[0] if str(exc) else "Unknown database error"

    payload = {
        "status": "ok",
        "service": current_app.config.get("APP_NAME", "VoiceReach AI"),
        "version": current_app.config.get("APP_VERSION", "0.1.0"),
        "database": db_status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    if db_error:
        payload["database_error"] = db_error

    return payload
