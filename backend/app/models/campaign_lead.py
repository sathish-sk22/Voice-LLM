from app.extensions import db
from app.models.base import utcnow


class CampaignLead(db.Model):
    """Junction table linking Campaigns and Leads (Many-to-Many)."""

    __tablename__ = "campaign_leads"
    __table_args__ = (
        db.UniqueConstraint("campaign_id", "lead_id", name="uq_campaign_lead"),
    )

    id = db.Column(db.Integer, primary_key=True)
    campaign_id = db.Column(
        db.Integer,
        db.ForeignKey("campaigns.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    lead_id = db.Column(
        db.Integer,
        db.ForeignKey("leads.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status_in_campaign = db.Column(db.String(50), default="Pending", nullable=False)
    added_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    # Relationships
    campaign = db.relationship("Campaign", back_populates="lead_links")
    lead = db.relationship("Lead", back_populates="campaign_links")

    def __repr__(self) -> str:
        return f"<CampaignLead campaign={self.campaign_id} lead={self.lead_id}>"
