from app.models.business import Business


def get_user_business(user_id: int) -> Business | None:
    """Return the primary Business owned by user_id, or None."""
    return Business.query.filter_by(user_id=user_id).first()
