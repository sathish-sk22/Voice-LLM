from datetime import datetime, timezone
from app.extensions import db
from app.models.followup import Followup
from app.models.lead import Lead
from app.models.activity_log import ActivityLog
from app.utils.auth_helpers import get_user_business
from app.utils.validators import validate_required_fields

VALID_FOLLOWUP_STATUSES = {"Pending", "Completed", "Cancelled"}


def serialize_followup(item: Followup) -> dict:
    """Convert a Followup model into a JSON-serializable dictionary."""
    return {
        "id": item.id,
        "business_id": item.business_id,
        "lead_id": item.lead_id,
        "lead_name": item.lead.full_name if item.lead else None,
        "lead_phone": item.lead.phone if item.lead else None,
        "followup_date": item.followup_date.isoformat() if item.followup_date else None,
        "status": item.status,
        "notes": item.notes,
        "completed_at": item.completed_at.isoformat() if item.completed_at else None,
        "created_at": item.created_at.isoformat() if item.created_at else None,
        "updated_at": item.updated_at.isoformat() if item.updated_at else None,
    }


def _parse_required_datetime(value: str) -> tuple[datetime | None, str | None]:
    try:
        dt = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt, None
    except ValueError:
        return None, f"Invalid followup_date '{value}'. Use ISO-8601 format."


def create_followup(user_id: int, data: dict) -> tuple[dict, int]:
    """Schedule a new follow-up for a lead."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    missing = validate_required_fields(data, ["lead_id", "followup_date"])
    if missing:
        return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    try:
        lead_id = int(data["lead_id"])
    except (TypeError, ValueError):
        return {"error": "lead_id must be an integer"}, 400

    lead = Lead.query.filter_by(id=lead_id, business_id=business.id).first()
    if not lead:
        return {"error": "Lead not found"}, 404

    followup_date, err = _parse_required_datetime(data["followup_date"])
    if err:
        return {"error": err}, 400

    status = (data.get("status") or "Pending").strip()
    if status not in VALID_FOLLOWUP_STATUSES:
        return {
            "error": f"Invalid status. Allowed: {', '.join(sorted(VALID_FOLLOWUP_STATUSES))}"
        }, 400

    followup = Followup(
        business_id=business.id,
        lead_id=lead.id,
        followup_date=followup_date,
        status=status,
        notes=(data.get("notes") or "").strip() or None,
        completed_at=datetime.now(timezone.utc) if status == "Completed" else None,
    )
    db.session.add(followup)
    db.session.flush()

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="followup_created",
            entity_type="followup",
            entity_id=followup.id,
            details=f"Scheduled follow-up for '{lead.full_name}'",
        )
    )
    db.session.commit()

    return {
        "message": "Follow-up scheduled successfully",
        "followup": serialize_followup(followup),
    }, 201


def list_followups(user_id: int, filters: dict) -> tuple[dict, int]:
    """List follow-ups for the user's business, filterable by status and lead_id."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    query = Followup.query.filter_by(business_id=business.id)

    status = (filters.get("status") or "").strip()
    if status:
        query = query.filter(Followup.status == status)

    lead_id = filters.get("lead_id")
    if lead_id not in (None, ""):
        try:
            query = query.filter(Followup.lead_id == int(lead_id))
        except (TypeError, ValueError):
            return {"error": "lead_id must be an integer"}, 400

    items = query.order_by(Followup.followup_date.asc()).all()
    return {"followups": [serialize_followup(f) for f in items]}, 200


def update_followup(user_id: int, followup_id: int, data: dict) -> tuple[dict, int]:
    """Update follow-up date, status, or notes."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    followup = Followup.query.filter_by(
        id=followup_id, business_id=business.id
    ).first()
    if not followup:
        return {"error": "Follow-up not found"}, 404

    if "followup_date" in data and str(data["followup_date"] or "").strip():
        dt, err = _parse_required_datetime(data["followup_date"])
        if err:
            return {"error": err}, 400
        followup.followup_date = dt

    if "status" in data:
        new_status = str(data["status"] or "").strip()
        if new_status not in VALID_FOLLOWUP_STATUSES:
            return {
                "error": f"Invalid status. Allowed: {', '.join(sorted(VALID_FOLLOWUP_STATUSES))}"
            }, 400
        followup.status = new_status
        if new_status == "Completed":
            followup.completed_at = datetime.now(timezone.utc)
        else:
            followup.completed_at = None

    if "notes" in data:
        val = data["notes"]
        followup.notes = str(val).strip() or None if val is not None else None

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="followup_updated",
            entity_type="followup",
            entity_id=followup.id,
            details=f"Updated follow-up #{followup.id} to {followup.status}",
        )
    )
    db.session.commit()

    return {
        "message": "Follow-up updated successfully",
        "followup": serialize_followup(followup),
    }, 200


def delete_followup(user_id: int, followup_id: int) -> tuple[dict, int]:
    """Delete a follow-up belonging to the user's business."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    followup = Followup.query.filter_by(
        id=followup_id, business_id=business.id
    ).first()
    if not followup:
        return {"error": "Follow-up not found"}, 404

    db.session.delete(followup)
    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="followup_deleted",
            entity_type="followup",
            entity_id=followup_id,
            details=f"Deleted follow-up #{followup_id}",
        )
    )
    db.session.commit()

    return {"message": "Follow-up deleted successfully"}, 200
