from datetime import datetime, timezone
from sqlalchemy import or_
from app.extensions import db
from app.models.interaction import Interaction
from app.models.lead import Lead
from app.models.activity_log import ActivityLog
from app.utils.auth_helpers import get_user_business
from app.utils.validators import validate_required_fields

VALID_INTERACTION_TYPES = {"Phone", "Email", "Meeting", "WhatsApp", "Other"}


def serialize_interaction(item: Interaction) -> dict:
    return {
        "id": item.id,
        "business_id": item.business_id,
        "lead_id": item.lead_id,
        "lead_name": item.lead.full_name if item.lead else None,
        "interaction_type": item.interaction_type,
        "interaction_date": item.interaction_date.isoformat() if item.interaction_date else None,
        "notes": item.notes,
        "outcome": item.outcome,
        "next_action": item.next_action,
        "created_at": item.created_at.isoformat() if item.created_at else None,
        "updated_at": item.updated_at.isoformat() if item.updated_at else None,
    }


def create_interaction(user_id: int, data: dict) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business not found"}, 404

    missing = validate_required_fields(data, ["lead_id", "interaction_type"])
    if missing:
        return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    try:
        lead_id = int(data["lead_id"])
    except (TypeError, ValueError):
        return {"error": "lead_id must be an integer"}, 400

    lead = Lead.query.filter_by(id=lead_id, business_id=business.id).first()
    if not lead:
        return {"error": "Lead not found"}, 404

    itype = str(data["interaction_type"]).strip()
    if itype not in VALID_INTERACTION_TYPES:
        return {
            "error": f"Invalid interaction_type. Allowed: {', '.join(sorted(VALID_INTERACTION_TYPES))}"
        }, 400

    dt = datetime.now(timezone.utc)
    if data.get("interaction_date"):
        try:
            dt = datetime.fromisoformat(str(data["interaction_date"]).replace("Z", "+00:00"))
        except ValueError:
            return {"error": "Invalid interaction_date format"}, 400

    item = Interaction(
        business_id=business.id,
        lead_id=lead.id,
        interaction_type=itype,
        interaction_date=dt,
        notes=(data.get("notes") or "").strip() or None,
        outcome=(data.get("outcome") or "").strip() or None,
        next_action=(data.get("next_action") or "").strip() or None,
    )
    db.session.add(item)
    db.session.flush()

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="interaction_recorded",
            entity_type="interaction",
            entity_id=item.id,
            details=f"Recorded {itype} interaction with '{lead.full_name}'",
        )
    )
    db.session.commit()
    return {"message": "Interaction recorded", "interaction": serialize_interaction(item)}, 201


def list_interactions(user_id: int, filters: dict) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business not found"}, 404

    query = Interaction.query.filter_by(business_id=business.id)
    if filters.get("interaction_type"):
        query = query.filter(Interaction.interaction_type == filters["interaction_type"].strip())
    if filters.get("lead_id"):
        try:
            query = query.filter(Interaction.lead_id == int(filters["lead_id"]))
        except (TypeError, ValueError):
            return {"error": "lead_id must be an integer"}, 400

    search = (filters.get("search") or "").strip()
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Interaction.notes.ilike(pattern),
                Interaction.outcome.ilike(pattern),
                Interaction.next_action.ilike(pattern),
            )
        )

    page = max(1, int(filters.get("page", 1)))
    per_page = min(100, max(1, int(filters.get("per_page", 20))))
    pagination = query.order_by(Interaction.interaction_date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return {
        "interactions": [serialize_interaction(i) for i in pagination.items],
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
        },
    }, 200


def get_interaction(user_id: int, interaction_id: int) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business not found"}, 404
    item = Interaction.query.filter_by(id=interaction_id, business_id=business.id).first()
    if not item:
        return {"error": "Interaction not found"}, 404
    return {"interaction": serialize_interaction(item)}, 200


def update_interaction(user_id: int, interaction_id: int, data: dict) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business not found"}, 404
    item = Interaction.query.filter_by(id=interaction_id, business_id=business.id).first()
    if not item:
        return {"error": "Interaction not found"}, 404

    if "interaction_type" in data:
        itype = str(data["interaction_type"]).strip()
        if itype not in VALID_INTERACTION_TYPES:
            return {"error": "Invalid interaction_type"}, 400
        item.interaction_type = itype

    for field in ["notes", "outcome", "next_action"]:
        if field in data:
            val = data[field]
            setattr(item, field, val.strip() if isinstance(val, str) else val)

    db.session.commit()
    return {"message": "Interaction updated", "interaction": serialize_interaction(item)}, 200
