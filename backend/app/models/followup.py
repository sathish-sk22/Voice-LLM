from app.extensions import db
from app.models.base import TimestampMixin


class Followup(TimestampMixin, db.Model):
    __tablename__ = "followups"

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
    followup_date = db.Column(db.DateTime(timezone=True), nullable=False, index=True)
    status = db.Column(db.String(50), default="Pending", nullable=False, index=True)
    notes = db.Column(db.Text, nullable=True)
    completed_at = db.Column(db.DateTime(timezone=True), nullable=True)

    # Relationships
    business = db.relationship("Business", back_populates="followups")
    lead = db.relationship("Lead", back_populates="followups")

    def __repr__(self) -> str:
        return f"<Followup id={self.id} lead={self.lead_id} status={self.status}>"
