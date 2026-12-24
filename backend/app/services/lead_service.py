import csv
import io
from datetime import datetime, timezone
from sqlalchemy import or_
from app.extensions import db
from app.models.lead import Lead
from app.models.lead_source import LeadSource
from app.models.contact_permission import ContactPermission
from app.models.activity_log import ActivityLog
from app.utils.auth_helpers import get_user_business
from app.utils.validators import is_valid_email, validate_required_fields

VALID_LEAD_STATUSES = {
    "New",
    "Contacted",
    "Interested",
    "Not Interested",
    "Qualified",
    "Follow-up Required",
}

UPDATABLE_LEAD_FIELDS = [
    "full_name",
    "business_name",
    "phone",
    "email",
    "location",
    "business_category",
    "lead_source",
    "status",
    "notes",
]


def serialize_lead(lead: Lead) -> dict:
    """Convert a Lead model into a JSON-serializable dictionary."""
    return {
        "id": lead.id,
        "business_id": lead.business_id,
        "full_name": lead.full_name,
        "business_name": lead.business_name,
        "phone": lead.phone,
        "email": lead.email,
        "location": lead.location,
        "business_category": lead.business_category,
        "lead_source": lead.lead_source,
        "status": lead.status,
        "notes": lead.notes,
        "created_at": lead.created_at.isoformat() if lead.created_at else None,
        "updated_at": lead.updated_at.isoformat() if lead.updated_at else None,
    }


def _clean_optional_str(value) -> str | None:
    if value is None:
        return None
    stripped = str(value).strip()
    return stripped or None


def create_lead(user_id: int, data: dict) -> tuple[dict, int]:
    """Create a new lead under the authenticated user's business."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    missing = validate_required_fields(data, ["full_name"])
    if missing:
        return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    email = _clean_optional_str(data.get("email"))
    if email and not is_valid_email(email):
        return {"error": "Invalid email format"}, 400

    status = (data.get("status") or "New").strip()
    if status not in VALID_LEAD_STATUSES:
        return {
            "error": f"Invalid status. Allowed: {', '.join(sorted(VALID_LEAD_STATUSES))}"
        }, 400

    lead = Lead(
        business_id=business.id,
        full_name=data["full_name"].strip(),
        business_name=_clean_optional_str(data.get("business_name")),
        phone=_clean_optional_str(data.get("phone")),
        email=email.lower() if email else None,
        location=_clean_optional_str(data.get("location")),
        business_category=_clean_optional_str(data.get("business_category")),
        lead_source=_clean_optional_str(data.get("lead_source")),
        status=status,
        notes=_clean_optional_str(data.get("notes")),
    )
    db.session.add(lead)
    db.session.flush()

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="lead_created",
            entity_type="lead",
            entity_id=lead.id,
            details=f"Created lead '{lead.full_name}'",
        )
    )
    db.session.commit()

    return {"message": "Lead created successfully", "lead": serialize_lead(lead)}, 201


def list_leads(user_id: int, filters: dict) -> tuple[dict, int]:
    """List leads for the user's business with search, filters, and pagination."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    query = Lead.query.filter_by(business_id=business.id)

    search = (filters.get("search") or "").strip()
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Lead.full_name.ilike(pattern),
                Lead.business_name.ilike(pattern),
                Lead.email.ilike(pattern),
                Lead.phone.ilike(pattern),
                Lead.location.ilike(pattern),
            )
        )

    status = (filters.get("status") or "").strip()
    if status:
        query = query.filter(Lead.status == status)

    location = (filters.get("location") or "").strip()
    if location:
        query = query.filter(Lead.location.ilike(f"%{location}%"))

    category = (filters.get("business_category") or "").strip()
    if category:
        query = query.filter(Lead.business_category.ilike(f"%{category}%"))

    try:
        page = max(1, int(filters.get("page", 1)))
        per_page = min(100, max(1, int(filters.get("per_page", 10))))
    except (TypeError, ValueError):
        return {"error": "page and per_page must be valid integers"}, 400

    sort_map = {
        "created_at": Lead.created_at,
        "full_name": Lead.full_name,
        "status": Lead.status,
        "business_name": Lead.business_name,
    }
    sort_col = sort_map.get((filters.get("sort_by") or "created_at").strip(), Lead.created_at)
    sort_dir = (filters.get("sort_dir") or "desc").strip().lower()
    order_expr = sort_col.asc() if sort_dir == "asc" else sort_col.desc()

    pagination = query.order_by(order_expr).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return {
        "leads": [serialize_lead(item) for item in pagination.items],
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev,
        },
    }, 200


def get_lead(user_id: int, lead_id: int) -> tuple[dict, int]:
    """Fetch a single lead if it belongs to the user's business."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    lead = Lead.query.filter_by(id=lead_id, business_id=business.id).first()
    if not lead:
        return {"error": "Lead not found"}, 404

    return {"lead": serialize_lead(lead)}, 200


def update_lead(user_id: int, lead_id: int, data: dict) -> tuple[dict, int]:
    """Update a lead belonging to the user's business."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    lead = Lead.query.filter_by(id=lead_id, business_id=business.id).first()
    if not lead:
        return {"error": "Lead not found"}, 404

    if "full_name" in data and not str(data["full_name"] or "").strip():
        return {"error": "full_name cannot be empty"}, 400

    if "email" in data:
        email = _clean_optional_str(data.get("email"))
        if email and not is_valid_email(email):
            return {"error": "Invalid email format"}, 400

    if "status" in data:
        new_status = str(data["status"] or "").strip()
        if new_status not in VALID_LEAD_STATUSES:
            return {
                "error": f"Invalid status. Allowed: {', '.join(sorted(VALID_LEAD_STATUSES))}"
            }, 400

    for field in UPDATABLE_LEAD_FIELDS:
        if field in data:
            val = _clean_optional_str(data[field])
            if field == "email" and val:
                val = val.lower()
            setattr(lead, field, val)

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="lead_updated",
            entity_type="lead",
            entity_id=lead.id,
            details=f"Updated lead '{lead.full_name}'",
        )
    )
    db.session.commit()

    return {"message": "Lead updated successfully", "lead": serialize_lead(lead)}, 200


def delete_lead(user_id: int, lead_id: int) -> tuple[dict, int]:
    """Delete a lead belonging to the user's business."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    lead = Lead.query.filter_by(id=lead_id, business_id=business.id).first()
    if not lead:
        return {"error": "Lead not found"}, 404

    lead_name = lead.full_name
    db.session.delete(lead)
    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="lead_deleted",
            entity_type="lead",
            entity_id=lead_id,
            details=f"Deleted lead '{lead_name}'",
        )
    )
    db.session.commit()

    return {"message": "Lead deleted successfully"}, 200


def bulk_update_status(user_id: int, data: dict) -> tuple[dict, int]:
    """Update status for multiple leads belonging to the user's business."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    lead_ids = data.get("lead_ids")
    new_status = str(data.get("status") or "").strip()

    if not isinstance(lead_ids, list) or not lead_ids:
        return {"error": "lead_ids must be a non-empty list"}, 400
    if new_status not in VALID_LEAD_STATUSES:
        return {
            "error": f"Invalid status. Allowed: {', '.join(sorted(VALID_LEAD_STATUSES))}"
        }, 400

    leads = Lead.query.filter(
        Lead.business_id == business.id, Lead.id.in_(lead_ids)
    ).all()
    if not leads:
        return {"error": "No matching leads found for this business"}, 404

    for lead in leads:
        lead.status = new_status

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="leads_bulk_status_updated",
            entity_type="lead",
            entity_id=None,
            details=f"Updated {len(leads)} leads to status '{new_status}'",
        )
    )
    db.session.commit()
    return {
        "message": f"Updated {len(leads)} lead(s) to '{new_status}'",
        "updated_count": len(leads),
    }, 200


def import_leads_csv(user_id: int, csv_text: str, source_name: str = "CSV Upload") -> tuple[dict, int]:
    """Import leads from CSV text with duplicate detection by email or phone."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    if not csv_text or not csv_text.strip():
        return {"error": "CSV content is empty"}, 400

    reader = csv.DictReader(io.StringIO(csv_text.strip()))
    if not reader.fieldnames:
        return {"error": "CSV header row is missing"}, 400

    existing_emails = {
        row[0].lower()
        for row in db.session.query(Lead.email)
        .filter(Lead.business_id == business.id, Lead.email.isnot(None))
        .all()
    }
    existing_phones = {
        row[0]
        for row in db.session.query(Lead.phone)
        .filter(Lead.business_id == business.id, Lead.phone.isnot(None))
        .all()
    }

    imported = 0
    duplicates = 0
    skipped = 0

    for row in reader:
        norm = {str(k).strip().lower(): (v or "").strip() for k, v in row.items() if k}
        full_name = norm.get("full_name") or norm.get("name") or norm.get("contact_name")
        if not full_name:
            skipped += 1
            continue

        email = norm.get("email", "").lower() or None
        phone = norm.get("phone") or norm.get("phone_number") or None
        if email and not is_valid_email(email):
            email = None

        if (email and email in existing_emails) or (phone and phone in existing_phones):
            duplicates += 1
            continue

        status = norm.get("status") or "New"
        if status not in VALID_LEAD_STATUSES:
            status = "New"

        lead = Lead(
            business_id=business.id,
            full_name=full_name,
            business_name=norm.get("business_name") or norm.get("company_name") or None,
            phone=phone,
            email=email,
            location=norm.get("location") or None,
            business_category=norm.get("business_category") or norm.get("industry") or None,
            lead_source=norm.get("lead_source") or source_name,
            status=status,
            notes=norm.get("notes") or None,
        )
        db.session.add(lead)
        if email:
            existing_emails.add(email)
        if phone:
            existing_phones.add(phone)
        imported += 1

    source = LeadSource(
        business_id=business.id,
        name=source_name,
        source_type="csv_import",
        records_imported=imported,
    )
    db.session.add(source)
    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="leads_csv_imported",
            entity_type="lead",
            entity_id=None,
            details=f"Imported {imported} lead(s), skipped {duplicates} duplicate(s)",
        )
    )
    db.session.commit()
    return {
        "message": f"Imported {imported} lead(s) ({duplicates} duplicate(s) skipped)",
        "imported": imported,
        "duplicates": duplicates,
        "skipped": skipped,
    }, 201


def export_leads_csv(user_id: int) -> tuple[str | dict, int]:
    """Export all leads for the user's business as CSV text."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    leads = Lead.query.filter_by(business_id=business.id).order_by(Lead.created_at.desc()).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "id", "full_name", "business_name", "phone", "email",
        "location", "business_category", "lead_source", "status", "notes", "created_at",
    ])
    for lead in leads:
        writer.writerow([
            lead.id,
            lead.full_name,
            lead.business_name or "",
            lead.phone or "",
            lead.email or "",
            lead.location or "",
            lead.business_category or "",
            lead.lead_source or "",
            lead.status,
            lead.notes or "",
            lead.created_at.isoformat() if lead.created_at else "",
        ])
    return buf.getvalue(), 200


def _serialize_eligibility(perm: ContactPermission) -> dict:
    return {
        "lead_id": perm.lead_id,
        "contact_source": perm.contact_source,
        "source_reference": perm.source_reference,
        "consent_status": perm.consent_status,
        "consent_date": perm.consent_date.isoformat() if perm.consent_date else None,
        "contact_channel": perm.contact_channel,
        "permission_evidence": perm.permission_evidence,
        "suppression_status": perm.suppression_status,
        "eligible": perm.consent_status == "Granted" and not perm.suppression_status,
    }


def get_contact_eligibility(user_id: int, lead_id: int) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404
    lead = Lead.query.filter_by(id=lead_id, business_id=business.id).first()
    if not lead:
        return {"error": "Lead not found"}, 404

    perm = ContactPermission.query.filter_by(lead_id=lead.id, business_id=business.id).first()
    if not perm:
        perm = ContactPermission(
            business_id=business.id,
            lead_id=lead.id,
            contact_source=lead.lead_source,
            consent_status="Pending",
            suppression_status=False,
        )
        db.session.add(perm)
        db.session.commit()
    return {"eligibility": _serialize_eligibility(perm)}, 200


def update_contact_eligibility(user_id: int, lead_id: int, data: dict) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404
    lead = Lead.query.filter_by(id=lead_id, business_id=business.id).first()
    if not lead:
        return {"error": "Lead not found"}, 404

    perm = ContactPermission.query.filter_by(lead_id=lead.id, business_id=business.id).first()
    if not perm:
        perm = ContactPermission(business_id=business.id, lead_id=lead.id)
        db.session.add(perm)

    allowed_consent = {"Pending", "Granted", "Denied", "Withdrawn"}
    if "consent_status" in data:
        cs = str(data["consent_status"]).strip()
        if cs not in allowed_consent:
            return {"error": f"Invalid consent_status. Allowed: {', '.join(sorted(allowed_consent))}"}, 400
        perm.consent_status = cs
        if cs == "Granted" and not perm.consent_date:
            perm.consent_date = datetime.now(timezone.utc)

    for field in ["contact_source", "source_reference", "contact_channel", "permission_evidence"]:
        if field in data:
            val = data[field]
            setattr(perm, field, val.strip() if isinstance(val, str) else val)

    if "suppression_status" in data:
        perm.suppression_status = bool(data["suppression_status"])

    db.session.commit()
    return {"message": "Contact eligibility updated", "eligibility": _serialize_eligibility(perm)}, 200
