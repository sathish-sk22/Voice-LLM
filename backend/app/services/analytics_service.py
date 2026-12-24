from datetime import datetime, timezone
from sqlalchemy import func
from app.extensions import db
from app.models.lead import Lead
from app.models.campaign import Campaign
from app.models.campaign_lead import CampaignLead
from app.models.interaction import Interaction
from app.models.followup import Followup
from app.utils.auth_helpers import get_user_business


def lead_analytics(user_id: int) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business not found"}, 404

    by_status = dict(
        db.session.query(Lead.status, func.count(Lead.id))
        .filter(Lead.business_id == business.id)
        .group_by(Lead.status)
        .all()
    )
    by_industry = [
        {"industry": row[0] or "Unspecified", "count": row[1]}
        for row in db.session.query(Lead.business_category, func.count(Lead.id))
        .filter(Lead.business_id == business.id)
        .group_by(Lead.business_category)
        .all()
    ]
    by_location = [
        {"location": row[0] or "Unspecified", "count": row[1]}
        for row in db.session.query(Lead.location, func.count(Lead.id))
        .filter(Lead.business_id == business.id)
        .group_by(Lead.location)
        .all()
    ]
    total = sum(by_status.values())
    qualified = by_status.get("Qualified", 0)
    return {
        "total_leads": total,
        "qualified_leads": qualified,
        "by_status": by_status,
        "by_industry": by_industry,
        "by_location": by_location,
    }, 200


def campaign_analytics(user_id: int) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business not found"}, 404

    campaigns = Campaign.query.filter_by(business_id=business.id).all()
    items = []
    for c in campaigns:
        lead_count = CampaignLead.query.filter_by(campaign_id=c.id).count()
        items.append({
            "id": c.id,
            "name": c.name,
            "status": c.status,
            "lead_count": lead_count,
        })
    return {"total_campaigns": len(campaigns), "campaigns": items}, 200


def interaction_analytics(user_id: int) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business not found"}, 404

    by_type = dict(
        db.session.query(Interaction.interaction_type, func.count(Interaction.id))
        .filter(Interaction.business_id == business.id)
        .group_by(Interaction.interaction_type)
        .all()
    )
    return {"total_interactions": sum(by_type.values()), "by_type": by_type}, 200


def followup_analytics(user_id: int) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business not found"}, 404

    by_status = dict(
        db.session.query(Followup.status, func.count(Followup.id))
        .filter(Followup.business_id == business.id)
        .group_by(Followup.status)
        .all()
    )
    total = sum(by_status.values())
    completed = by_status.get("Completed", 0)
    completion_rate = round((completed / total) * 100, 1) if total else 0.0
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    overdue = Followup.query.filter(
        Followup.business_id == business.id,
        Followup.status == "Pending",
        Followup.followup_date < now,
    ).count()
    return {
        "total_followups": total,
        "completed": completed,
        "overdue": overdue,
        "completion_rate": completion_rate,
        "by_status": by_status,
    }, 200
