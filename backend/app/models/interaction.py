from datetime import datetime, timezone
from app.extensions import db
from app.models.base import TimestampMixin


class Interaction(TimestampMixin, db.Model):
    """Manually recorded customer interactions (phone, email, meeting, WhatsApp)."""

    __tablename__ = "interactions"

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
    interaction_type = db.Column(db.String(50), nullable=False, index=True)
    interaction_date = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    notes = db.Column(db.Text, nullable=True)
    outcome = db.Column(db.String(100), nullable=True)
    next_action = db.Column(db.String(255), nullable=True)

    lead = db.relationship("Lead")

    def __repr__(self) -> str:
        return f"<Interaction {self.interaction_type} lead={self.lead_id}>"
