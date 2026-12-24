from app.extensions import db
from app.models.base import TimestampMixin


class Campaign(TimestampMixin, db.Model):
    __tablename__ = "campaigns"

    id = db.Column(db.Integer, primary_key=True)
    business_id = db.Column(
        db.Integer,
        db.ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    target_location = db.Column(db.String(150), nullable=True)
    target_business_category = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(50), default="Draft", nullable=False, index=True)
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)

    # Relationships
    business = db.relationship("Business", back_populates="campaigns")
    lead_links = db.relationship(
        "CampaignLead", back_populates="campaign", cascade="all, delete-orphan"
    )
    documents = db.relationship("Document", back_populates="campaign")
    call_records = db.relationship("CallRecord", back_populates="campaign")

    def __repr__(self) -> str:
        return f"<Campaign {self.name} ({self.status})>"
