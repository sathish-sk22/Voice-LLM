from app.extensions import db
from app.models.base import TimestampMixin


class LeadSource(TimestampMixin, db.Model):
    """Tracks authorized data sources and CSV imports for leads."""

    __tablename__ = "lead_sources"

    id = db.Column(db.Integer, primary_key=True)
    business_id = db.Column(
        db.Integer,
        db.ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name = db.Column(db.String(120), nullable=False)
    source_type = db.Column(db.String(50), default="csv_import", nullable=False)
    reference = db.Column(db.String(255), nullable=True)
    records_imported = db.Column(db.Integer, default=0, nullable=False)

    def __repr__(self) -> str:
        return f"<LeadSource {self.name} ({self.source_type})>"
