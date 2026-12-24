from sqlalchemy import func
from app.extensions import db
from app.models.lead import Lead
from app.models.campaign import Campaign
from app.models.campaign_lead import CampaignLead
from app.models.call_record import CallRecord
from app.models.document import Document
from app.models.followup import Followup
from app.models.activity_log import ActivityLog
from app.utils.auth_helpers import get_user_business


def get_overview(user_id: int) -> tuple[dict, int]:
    """Return high-level KPIs and recent activity feed for the business."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    bid = business.id
    total_leads = Lead.query.filter_by(business_id=bid).count()
    total_campaigns = Campaign.query.filter_by(business_id=bid).count()
    interested_leads = Lead.query.filter_by(business_id=bid, status="Interested").count()
    qualified_leads = Lead.query.filter_by(business_id=bid, status="Qualified").count()
    pending_followups = Followup.query.filter_by(business_id=bid, status="Pending").count()
    total_calls = CallRecord.query.filter_by(business_id=bid).count()
    total_documents = Document.query.filter_by(business_id=bid).count()

    recent_logs = (
        ActivityLog.query.filter_by(business_id=bid)
        .order_by(ActivityLog.created_at.desc())
        .limit(10)
        .all()
    )

    return {
        "kpis": {
            "total_leads": total_leads,
            "total_campaigns": total_campaigns,
            "interested_leads": interested_leads,
            "qualified_leads": qualified_leads,
            "pending_followups": pending_followups,
            "total_calls": total_calls,
            "total_documents": total_documents,
        },
        "recent_activities": [
            {
                "id": log.id,
                "action": log.action,
                "entity_type": log.entity_type,
                "entity_id": log.entity_id,
                "details": log.details,
                "created_at": log.created_at.isoformat() if log.created_at else None,
            }
            for log in recent_logs
        ],
    }, 200


def get_lead_statistics(user_id: int) -> tuple[dict, int]:
    """Return lead status/source/category breakdowns and conversion rate."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    bid = business.id
    total_leads = Lead.query.filter_by(business_id=bid).count()

    status_rows = (
        db.session.query(Lead.status, func.count(Lead.id))
        .filter(Lead.business_id == bid)
        .group_by(Lead.status)
        .all()
    )
    status_breakdown = {status: count for status, count in status_rows}

    source_rows = (
        db.session.query(Lead.lead_source, func.count(Lead.id))
        .filter(Lead.business_id == bid)
        .group_by(Lead.lead_source)
        .all()
    )
    source_breakdown = {
        (source or "Unknown"): count for source, count in source_rows
    }

    category_rows = (
        db.session.query(Lead.business_category, func.count(Lead.id))
        .filter(Lead.business_id == bid)
        .group_by(Lead.business_category)
        .all()
    )
    category_breakdown = {
        (cat or "Uncategorized"): count for cat, count in category_rows
    }

    converted = status_breakdown.get("Interested", 0) + status_breakdown.get(
        "Qualified", 0
    )
    conversion_rate = round((converted / total_leads) * 100, 1) if total_leads > 0 else 0.0

    return {
        "total_leads": total_leads,
        "converted_leads": converted,
        "conversion_rate": conversion_rate,
        "status_breakdown": status_breakdown,
        "source_breakdown": source_breakdown,
        "category_breakdown": category_breakdown,
    }, 200


def get_campaign_statistics(user_id: int) -> tuple[dict, int]:
    """Return campaign status breakdown and per-campaign performance metrics."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    bid = business.id
    status_rows = (
        db.session.query(Campaign.status, func.count(Campaign.id))
        .filter(Campaign.business_id == bid)
        .group_by(Campaign.status)
        .all()
    )
    status_breakdown = {status: count for status, count in status_rows}

    campaigns = (
        Campaign.query.filter_by(business_id=bid)
        .order_by(Campaign.created_at.desc())
        .all()
    )

    lead_counts = dict(
        db.session.query(CampaignLead.campaign_id, func.count(CampaignLead.id))
        .join(Campaign, Campaign.id == CampaignLead.campaign_id)
        .filter(Campaign.business_id == bid)
        .group_by(CampaignLead.campaign_id)
        .all()
    )

    call_counts = dict(
        db.session.query(CallRecord.campaign_id, func.count(CallRecord.id))
        .filter(CallRecord.business_id == bid, CallRecord.campaign_id.isnot(None))
        .group_by(CallRecord.campaign_id)
        .all()
    )

    performance = [
        {
            "id": c.id,
            "name": c.name,
            "status": c.status,
            "lead_count": lead_counts.get(c.id, 0),
            "call_count": call_counts.get(c.id, 0),
        }
        for c in campaigns
    ]

    return {
        "total_campaigns": len(campaigns),
        "status_breakdown": status_breakdown,
        "campaigns": performance,
    }, 200
