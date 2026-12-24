from app.extensions import db
from app.models.business_profile import BusinessProfile
from app.models.activity_log import ActivityLog
from app.services.auth_service import serialize_business
from app.utils.auth_helpers import get_user_business

PROFILE_FIELDS = [
    "industry",
    "address",
    "city",
    "state",
    "country",
    "products_services",
    "target_industries",
    "target_customer_types",
    "target_locations",
    "preferred_languages",
    "primary_contact",
    "sales_contact",
    "support_contact",
]


def _get_or_create_profile(business_id: int) -> BusinessProfile:
    profile = BusinessProfile.query.filter_by(business_id=business_id).first()
    if not profile:
        profile = BusinessProfile(business_id=business_id)
        db.session.add(profile)
        db.session.flush()
    return profile


def serialize_profile(profile: BusinessProfile) -> dict:
    return {
        "id": profile.id,
        "business_id": profile.business_id,
        "industry": profile.industry,
        "address": profile.address,
        "city": profile.city,
        "state": profile.state,
        "country": profile.country,
        "products_services": profile.products_services,
        "target_industries": profile.target_industries,
        "target_customer_types": profile.target_customer_types,
        "target_locations": profile.target_locations,
        "preferred_languages": profile.preferred_languages,
        "primary_contact": profile.primary_contact,
        "sales_contact": profile.sales_contact,
        "support_contact": profile.support_contact,
        "onboarding_completed": profile.onboarding_completed,
        "onboarding_step": profile.onboarding_step,
    }


def get_business_profile(user_id: int) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business not found"}, 404
    profile = _get_or_create_profile(business.id)
    db.session.commit()
    return {
        "business": serialize_business(business),
        "profile": serialize_profile(profile),
    }, 200


def update_business_profile(user_id: int, data: dict) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business not found"}, 404

    for field in ["name", "category", "location", "phone", "email", "website", "description"]:
        if field in data:
            val = data[field]
            if field == "name" and (not val or not str(val).strip()):
                continue
            setattr(business, field, val.strip() if isinstance(val, str) else val)

    profile = _get_or_create_profile(business.id)
    for field in PROFILE_FIELDS:
        if field in data:
            val = data[field]
            setattr(profile, field, val.strip() if isinstance(val, str) else val)

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="business_profile_updated",
            entity_type="business",
            entity_id=business.id,
            details=f"Updated business profile for '{business.name}'",
        )
    )
    db.session.commit()
    return {
        "message": "Business profile updated",
        "business": serialize_business(business),
        "profile": serialize_profile(profile),
    }, 200


def get_onboarding_status(user_id: int) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business not found"}, 404
    profile = _get_or_create_profile(business.id)
    db.session.commit()
    return {
        "business": serialize_business(business),
        "onboarding_completed": profile.onboarding_completed,
        "onboarding_step": profile.onboarding_step,
        "profile": serialize_profile(profile),
    }, 200


def update_onboarding(user_id: int, data: dict) -> tuple[dict, int]:
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business not found"}, 404

    profile = _get_or_create_profile(business.id)
    for field in ["name", "category", "location", "phone", "email", "website", "description"]:
        if field in data:
            val = data[field]
            if field == "name" and (not val or not str(val).strip()):
                continue
            setattr(business, field, val.strip() if isinstance(val, str) else val)

    for field in PROFILE_FIELDS:
        if field in data:
            val = data[field]
            setattr(profile, field, val.strip() if isinstance(val, str) else val)

    if "onboarding_step" in data:
        try:
            profile.onboarding_step = max(1, int(data["onboarding_step"]))
        except (TypeError, ValueError):
            return {"error": "onboarding_step must be an integer"}, 400

    if "onboarding_completed" in data:
        profile.onboarding_completed = bool(data["onboarding_completed"])

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="onboarding_updated",
            entity_type="business_profile",
            entity_id=profile.id,
            details=f"Onboarding step={profile.onboarding_step}, completed={profile.onboarding_completed}",
        )
    )
    db.session.commit()
    return {
        "message": "Onboarding saved",
        "business": serialize_business(business),
        "onboarding_completed": profile.onboarding_completed,
        "onboarding_step": profile.onboarding_step,
        "profile": serialize_profile(profile),
    }, 200
