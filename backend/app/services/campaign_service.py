from datetime import date
from sqlalchemy import func
from app.extensions import db
from app.models.campaign import Campaign
from app.models.campaign_lead import CampaignLead
from app.models.contact_permission import ContactPermission
from app.models.lead import Lead
from app.models.activity_log import ActivityLog
from app.utils.auth_helpers import get_user_business
from app.utils.validators import validate_required_fields
from app.services.lead_service import serialize_lead

VALID_CAMPAIGN_STATUSES = {"Draft", "Active", "Paused", "Completed"}


def _parse_iso_date(value: str | None) -> tuple[date | None, str | None]:
    if value is None or str(value).strip() == "":
        return None, None
    try:
        return date.fromisoformat(str(value).strip()), None
    except ValueError:
        return None, f"Invalid date '{value}'. Use YYYY-MM-DD format."


def serialize_campaign(campaign: Campaign, lead_count: int | None = None) -> dict:
    """Convert a Campaign model into a JSON-serializable dictionary."""
    if lead_count is None:
        lead_count = CampaignLead.query.filter_by(campaign_id=campaign.id).count()
    return {
        "id": campaign.id,
        "business_id": campaign.business_id,
        "name": campaign.name,
        "description": campaign.description,
        "target_location": campaign.target_location,
        "target_business_category": campaign.target_business_category,
        "status": campaign.status,
        "start_date": campaign.start_date.isoformat() if campaign.start_date else None,
        "end_date": campaign.end_date.isoformat() if campaign.end_date else None,
        "lead_count": lead_count,
        "created_at": campaign.created_at.isoformat() if campaign.created_at else None,
        "updated_at": campaign.updated_at.isoformat() if campaign.updated_at else None,
    }


def create_campaign(user_id: int, data: dict) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    missing = validate_required_fields(data, ["name"])
    if missing:
        return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    status = (data.get("status") or "Draft").strip()
    if status not in VALID_CAMPAIGN_STATUSES:
        return {
            "error": f"Invalid status. Allowed: {', '.join(sorted(VALID_CAMPAIGN_STATUSES))}"
        }, 400

    start_date, err = _parse_iso_date(data.get("start_date"))
    if err:
        return {"error": err}, 400
    end_date, err = _parse_iso_date(data.get("end_date"))
    if err:
        return {"error": err}, 400
    if start_date and end_date and end_date < start_date:
        return {"error": "end_date cannot be earlier than start_date"}, 400

    campaign = Campaign(
        business_id=business.id,
        name=data["name"].strip(),
        description=(data.get("description") or "").strip() or None,
        target_location=(data.get("target_location") or "").strip() or None,
        target_business_category=(data.get("target_business_category") or "").strip() or None,
        status=status,
        start_date=start_date,
        end_date=end_date,
    )
    db.session.add(campaign)
    db.session.flush()

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="campaign_created",
            entity_type="campaign",
            entity_id=campaign.id,
            details=f"Created campaign '{campaign.name}'",
        )
    )
    db.session.commit()

    return {
        "message": "Campaign created successfully",
        "campaign": serialize_campaign(campaign, lead_count=0),
    }, 201


def list_campaigns(user_id: int, filters: dict) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    query = Campaign.query.filter_by(business_id=business.id)
    status = (filters.get("status") or "").strip()
    if status:
        query = query.filter(Campaign.status == status)

    search = (filters.get("search") or "").strip()
    if search:
        query = query.filter(Campaign.name.ilike(f"%{search}%"))

    campaigns = query.order_by(Campaign.created_at.desc()).all()
    return {"campaigns": [serialize_campaign(c) for c in campaigns]}, 200


def get_campaign(user_id: int, campaign_id: int) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    campaign = Campaign.query.filter_by(id=campaign_id, business_id=business.id).first()
    if not campaign:
        return {"error": "Campaign not found"}, 404

    links = (
        db.session.query(Lead)
        .join(CampaignLead, CampaignLead.lead_id == Lead.id)
        .filter(CampaignLead.campaign_id == campaign.id)
        .all()
    )

    status_counts = (
        db.session.query(Lead.status, func.count(Lead.id))
        .join(CampaignLead, CampaignLead.lead_id == Lead.id)
        .filter(CampaignLead.campaign_id == campaign.id)
        .group_by(Lead.status)
        .all()
    )

    return {
        "campaign": serialize_campaign(campaign, lead_count=len(links)),
        "leads": [serialize_lead(lead) for lead in links],
        "statistics": {
            "total_leads": len(links),
            "status_breakdown": {st: count for st, count in status_counts},
        },
    }, 200


def update_campaign(user_id: int, campaign_id: int, data: dict) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    campaign = Campaign.query.filter_by(id=campaign_id, business_id=business.id).first()
    if not campaign:
        return {"error": "Campaign not found"}, 404

    if "name" in data:
        if not str(data["name"] or "").strip():
            return {"error": "Campaign name cannot be empty"}, 400
        campaign.name = data["name"].strip()

    if "status" in data:
        new_status = str(data["status"] or "").strip()
        if new_status not in VALID_CAMPAIGN_STATUSES:
            return {
                "error": f"Invalid status. Allowed: {', '.join(sorted(VALID_CAMPAIGN_STATUSES))}"
            }, 400
        campaign.status = new_status

    for field in ["description", "target_location", "target_business_category"]:
        if field in data:
            val = data[field]
            setattr(campaign, field, str(val).strip() or None if val is not None else None)

    if "start_date" in data:
        start_date, err = _parse_iso_date(data["start_date"])
        if err:
            return {"error": err}, 400
        campaign.start_date = start_date

    if "end_date" in data:
        end_date, err = _parse_iso_date(data["end_date"])
        if err:
            return {"error": err}, 400
        campaign.end_date = end_date

    if campaign.start_date and campaign.end_date and campaign.end_date < campaign.start_date:
        return {"error": "end_date cannot be earlier than start_date"}, 400

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="campaign_updated",
            entity_type="campaign",
            entity_id=campaign.id,
            details=f"Updated campaign '{campaign.name}'",
        )
    )
    db.session.commit()

    return {
        "message": "Campaign updated successfully",
        "campaign": serialize_campaign(campaign),
    }, 200


def update_campaign_status(user_id: int, campaign_id: int, data: dict) -> tuple[dict, int]:
    status = str(data.get("status") or "").strip()
    if status not in VALID_CAMPAIGN_STATUSES:
        return {
            "error": f"Invalid status. Allowed: {', '.join(sorted(VALID_CAMPAIGN_STATUSES))}"
        }, 400
    return update_campaign(user_id, campaign_id, {"status": status})


def delete_campaign(user_id: int, campaign_id: int) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    campaign = Campaign.query.filter_by(id=campaign_id, business_id=business.id).first()
    if not campaign:
        return {"error": "Campaign not found"}, 404

    name = campaign.name
    db.session.delete(campaign)
    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="campaign_deleted",
            entity_type="campaign",
            entity_id=campaign_id,
            details=f"Deleted campaign '{name}'",
        )
    )
    db.session.commit()
    return {"message": "Campaign deleted successfully"}, 200


def add_leads_to_campaign(user_id: int, campaign_id: int, data: dict) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    campaign = Campaign.query.filter_by(id=campaign_id, business_id=business.id).first()
    if not campaign:
        return {"error": "Campaign not found"}, 404

    lead_ids = data.get("lead_ids")
    if not isinstance(lead_ids, list) or not lead_ids:
        return {"error": "lead_ids must be a non-empty list of lead IDs"}, 400

    valid_leads = Lead.query.filter(
        Lead.business_id == business.id, Lead.id.in_(lead_ids)
    ).all()
    if not valid_leads:
        return {"error": "No matching leads found for your business"}, 404

    existing_ids = {
        row.lead_id
        for row in CampaignLead.query.filter_by(campaign_id=campaign.id).all()
    }
    added_count = 0
    for lead in valid_leads:
        if lead.id not in existing_ids:
            db.session.add(CampaignLead(campaign_id=campaign.id, lead_id=lead.id))
            added_count += 1

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="campaign_leads_added",
            entity_type="campaign",
            entity_id=campaign.id,
            details=f"Added {added_count} lead(s) to campaign '{campaign.name}'",
        )
    )
    db.session.commit()

    return {
        "message": f"Added {added_count} lead(s) to campaign",
        "added_count": added_count,
        "campaign": serialize_campaign(campaign),
    }, 200


def remove_lead_from_campaign(
    user_id: int, campaign_id: int, lead_id: int
) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    campaign = Campaign.query.filter_by(id=campaign_id, business_id=business.id).first()
    if not campaign:
        return {"error": "Campaign not found"}, 404

    link = CampaignLead.query.filter_by(
        campaign_id=campaign.id, lead_id=lead_id
    ).first()
    if not link:
        return {"error": "Lead is not associated with this campaign"}, 404

    db.session.delete(link)
    db.session.commit()
    return {"message": "Lead removed from campaign"}, 200


def get_campaign_leads(user_id: int, campaign_id: int) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    campaign = Campaign.query.filter_by(id=campaign_id, business_id=business.id).first()
    if not campaign:
        return {"error": "Campaign not found"}, 404

    links = CampaignLead.query.filter_by(campaign_id=campaign.id).all()
    lead_ids = [link.lead_id for link in links]
    leads = Lead.query.filter(Lead.id.in_(lead_ids)).all() if lead_ids else []
    perms = {
        p.lead_id: p
        for p in ContactPermission.query.filter(
            ContactPermission.business_id == business.id,
            ContactPermission.lead_id.in_(lead_ids),
        ).all()
    } if lead_ids else {}

    items = []
    for lead in leads:
        perm = perms.get(lead.id)
        eligible = bool(perm and perm.consent_status == "Granted" and not perm.suppression_status)
        items.append({
            "id": lead.id,
            "full_name": lead.full_name,
            "business_name": lead.business_name,
            "phone": lead.phone,
            "email": lead.email,
            "status": lead.status,
            "lead_source": lead.lead_source,
            "consent_status": perm.consent_status if perm else "Pending",
            "suppression_status": perm.suppression_status if perm else False,
            "eligible": eligible,
        })

    return {"campaign": serialize_campaign(campaign), "leads": items}, 200


def review_campaign(user_id: int, campaign_id: int, data: dict) -> tuple[dict, int]:
    """Evaluate campaign readiness and optionally approve it."""
    res, status = get_campaign_leads(user_id, campaign_id)
    if status != 200:
        return res, status

    leads = res["leads"]
    total = len(leads)
    eligible_count = sum(1 for item in leads if item["eligible"])
    suppressed_count = sum(1 for item in leads if item["suppression_status"])
    pending_count = total - eligible_count - suppressed_count
    ready = total > 0 and eligible_count > 0 and suppressed_count == 0

    approve = bool(data.get("approve"))
    campaign = Campaign.query.get(campaign_id)
    if approve:
        if not ready:
            return {
                "error": "Campaign cannot be approved until at least one eligible lead is present and suppressed leads are removed.",
                "summary": {
                    "total_leads": total,
                    "eligible_leads": eligible_count,
                    "pending_consent": pending_count,
                    "suppressed_leads": suppressed_count,
                    "ready": ready,
                },
            }, 400
        campaign.status = "Active"
        db.session.commit()

    return {
        "message": "Campaign approved" if approve else "Campaign review summary",
        "campaign": serialize_campaign(campaign),
        "summary": {
            "total_leads": total,
            "eligible_leads": eligible_count,
            "pending_consent": pending_count,
            "suppressed_leads": suppressed_count,
            "ready": ready,
        },
        "leads": leads,
    }, 200
