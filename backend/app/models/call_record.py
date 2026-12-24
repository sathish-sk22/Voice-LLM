from app.extensions import db
from app.models.base import TimestampMixin, utcnow


class CallRecord(TimestampMixin, db.Model):
    __tablename__ = "call_records"

    id = db.Column(db.Integer, primary_key=True)
    business_id = db.Column(
        db.Integer,
        db.ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    lead_id = db.Column(
        db.Integer,
        db.ForeignKey("leads.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    campaign_id = db.Column(
        db.Integer,
        db.ForeignKey("campaigns.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    call_date = db.Column(
        db.DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )
    call_duration = db.Column(db.Integer, default=0, nullable=False)
    call_status = db.Column(db.String(50), nullable=False)
    conversation_summary = db.Column(db.Text, nullable=True)
    customer_interest_level = db.Column(db.String(50), nullable=True)
    followup_required = db.Column(db.Boolean, default=False, nullable=False)

    # Relationships
    business = db.relationship("Business", back_populates="call_records")
    lead = db.relationship("Lead", back_populates="call_records")
    campaign = db.relationship("Campaign", back_populates="call_records")

    def __repr__(self) -> str:
        return f"<CallRecord id={self.id} lead={self.lead_id} status={self.call_status}>"
