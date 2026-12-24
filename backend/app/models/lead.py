from app.extensions import db
from app.models.base import TimestampMixin


class Lead(TimestampMixin, db.Model):
    __tablename__ = "leads"

    id = db.Column(db.Integer, primary_key=True)
    business_id = db.Column(
        db.Integer,
        db.ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    full_name = db.Column(db.String(120), nullable=False)
    business_name = db.Column(db.String(150), nullable=True)
    phone = db.Column(db.String(30), nullable=True, index=True)
    email = db.Column(db.String(255), nullable=True, index=True)
    location = db.Column(db.String(150), nullable=True, index=True)
    business_category = db.Column(db.String(100), nullable=True, index=True)
    lead_source = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(50), default="New", nullable=False, index=True)
    notes = db.Column(db.Text, nullable=True)

    # Relationships
    business = db.relationship("Business", back_populates="leads")
    campaign_links = db.relationship(
        "CampaignLead", back_populates="lead", cascade="all, delete-orphan"
    )
    call_records = db.relationship(
        "CallRecord", back_populates="lead", cascade="all, delete-orphan"
    )
    followups = db.relationship(
        "Followup", back_populates="lead", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Lead {self.full_name} ({self.status})>"
