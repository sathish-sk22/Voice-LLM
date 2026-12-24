from app.extensions import db
from app.models.base import TimestampMixin


class BusinessProfile(TimestampMixin, db.Model):
    """Extended company profile and onboarding progress for a Business."""

    __tablename__ = "business_profiles"

    id = db.Column(db.Integer, primary_key=True)
    business_id = db.Column(
        db.Integer,
        db.ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    # Company details
    industry = db.Column(db.String(120), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    city = db.Column(db.String(100), nullable=True)
    state = db.Column(db.String(100), nullable=True)
    country = db.Column(db.String(100), nullable=True)

    # Sales targeting information
    products_services = db.Column(db.Text, nullable=True)
    target_industries = db.Column(db.String(255), nullable=True)
    target_customer_types = db.Column(db.String(255), nullable=True)
    target_locations = db.Column(db.String(255), nullable=True)
    preferred_languages = db.Column(db.String(150), nullable=True)

    # Contacts
    primary_contact = db.Column(db.String(120), nullable=True)
    sales_contact = db.Column(db.String(120), nullable=True)
    support_contact = db.Column(db.String(120), nullable=True)

    # Onboarding status
    onboarding_completed = db.Column(db.Boolean, default=False, nullable=False)
    onboarding_step = db.Column(db.Integer, default=1, nullable=False)

    business = db.relationship("Business", back_populates="profile")

    def __repr__(self) -> str:
        return f"<BusinessProfile business={self.business_id} completed={self.onboarding_completed}>"
