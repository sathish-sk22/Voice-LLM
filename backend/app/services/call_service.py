from datetime import datetime, timezone
from app.extensions import db
from app.models.call_record import CallRecord
from app.models.lead import Lead
from app.models.campaign import Campaign
from app.models.activity_log import ActivityLog
from app.utils.auth_helpers import get_user_business
from app.utils.validators import validate_required_fields

VALID_CALL_STATUSES = {"Completed", "Missed", "No Answer", "Voicemail", "Busy"}
VALID_INTEREST_LEVELS = {"High", "Medium", "Low", "None"}


def serialize_call(call: CallRecord) -> dict:
    """Convert a CallRecord model into a JSON-serializable dictionary."""
    return {
        "id": call.id,
        "business_id": call.business_id,
        "lead_id": call.lead_id,
        "lead_name": call.lead.full_name if call.lead else None,
        "campaign_id": call.campaign_id,
        "campaign_name": call.campaign.name if call.campaign else None,
        "call_date": call.call_date.isoformat() if call.call_date else None,
        "call_duration": call.call_duration,
        "call_status": call.call_status,
        "conversation_summary": call.conversation_summary,
        "customer_interest_level": call.customer_interest_level,
        "followup_required": call.followup_required,
        "created_at": call.created_at.isoformat() if call.created_at else None,
    }


def _parse_iso_datetime(value: str | None) -> tuple[datetime | None, str | None]:
    if value is None or str(value).strip() == "":
        return datetime.now(timezone.utc), None
    try:
        dt = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt, None
    except ValueError:
        return None, f"Invalid call_date '{value}'. Use ISO-8601 format."


def create_call_record(user_id: int, data: dict) -> tuple[dict, int]:
    """Create a manual/simulated call record for a lead."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    missing = validate_required_fields(data, ["lead_id", "call_status"])
    if missing:
        return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    try:
        lead_id = int(data["lead_id"])
    except (TypeError, ValueError):
        return {"error": "lead_id must be an integer"}, 400

    lead = Lead.query.filter_by(id=lead_id, business_id=business.id).first()
    if not lead:
        return {"error": "Lead not found"}, 404

    campaign_id = data.get("campaign_id")
    parsed_campaign_id = None
    if campaign_id not in (None, ""):
        try:
            parsed_campaign_id = int(campaign_id)
        except (TypeError, ValueError):
            return {"error": "campaign_id must be an integer"}, 400
        campaign = Campaign.query.filter_by(
            id=parsed_campaign_id, business_id=business.id
        ).first()
        if not campaign:
            return {"error": "Campaign not found"}, 404

    call_status = str(data["call_status"]).strip()
    if call_status not in VALID_CALL_STATUSES:
        return {
            "error": f"Invalid call_status. Allowed: {', '.join(sorted(VALID_CALL_STATUSES))}"
        }, 400

    interest = data.get("customer_interest_level")
    if interest is not None and str(interest).strip() != "":
        interest = str(interest).strip()
        if interest not in VALID_INTEREST_LEVELS:
            return {
                "error": f"Invalid customer_interest_level. Allowed: {', '.join(sorted(VALID_INTEREST_LEVELS))}"
            }, 400
    else:
        interest = None

    try:
        duration = int(data.get("call_duration", 0))
        if duration < 0:
            raise ValueError
    except (TypeError, ValueError):
        return {"error": "call_duration must be a non-negative integer (seconds)"}, 400

    call_date, err = _parse_iso_datetime(data.get("call_date"))
    if err:
        return {"error": err}, 400

    call = CallRecord(
        business_id=business.id,
        lead_id=lead.id,
        campaign_id=parsed_campaign_id,
        call_date=call_date,
        call_duration=duration,
        call_status=call_status,
        conversation_summary=(data.get("conversation_summary") or "").strip() or None,
        customer_interest_level=interest,
        followup_required=bool(data.get("followup_required", False)),
    )
    db.session.add(call)
    db.session.flush()

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="call_recorded",
            entity_type="call_record",
            entity_id=call.id,
            details=f"Recorded {call.call_status} call for lead '{lead.full_name}'",
        )
    )
    db.session.commit()

    return {
        "message": "Call record created successfully",
        "call": serialize_call(call),
    }, 201


def list_call_records(user_id: int, filters: dict) -> tuple[dict, int]:
    """List call records for the user's business with optional filters."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    query = CallRecord.query.filter_by(business_id=business.id)

    for key, col in [("lead_id", CallRecord.lead_id), ("campaign_id", CallRecord.campaign_id)]:
        val = filters.get(key)
        if val not in (None, ""):
            try:
                query = query.filter(col == int(val))
            except (TypeError, ValueError):
                return {"error": f"{key} must be an integer"}, 400

    status = (filters.get("call_status") or "").strip()
    if status:
        query = query.filter(CallRecord.call_status == status)

    try:
        page = max(1, int(filters.get("page", 1)))
        per_page = min(100, max(1, int(filters.get("per_page", 20))))
    except (TypeError, ValueError):
        return {"error": "page and per_page must be valid integers"}, 400

    pagination = query.order_by(CallRecord.call_date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return {
        "calls": [serialize_call(c) for c in pagination.items],
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev,
        },
    }, 200


def get_call_record(user_id: int, call_id: int) -> tuple[dict, int]:
    """Fetch a single call record if owned by user's business."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    call = CallRecord.query.filter_by(id=call_id, business_id=business.id).first()
    if not call:
        return {"error": "Call record not found"}, 404

    return {"call": serialize_call(call)}, 200
