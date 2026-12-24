from app.extensions import db
from app.models.base import TimestampMixin


class ContactPermission(TimestampMixin, db.Model):
    """Tracks contact eligibility, consent, and suppression per lead."""

    __tablename__ = "contact_permissions"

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
        unique=True,
        index=True,
    )
    contact_source = db.Column(db.String(120), nullable=True)
    source_reference = db.Column(db.String(255), nullable=True)
    consent_status = db.Column(db.String(40), default="Pending", nullable=False)
    consent_date = db.Column(db.DateTime, nullable=True)
    contact_channel = db.Column(db.String(50), nullable=True)
    permission_evidence = db.Column(db.Text, nullable=True)
    suppression_status = db.Column(db.Boolean, default=False, nullable=False)

    def __repr__(self) -> str:
        return f"<ContactPermission lead={self.lead_id} status={self.consent_status}>"
