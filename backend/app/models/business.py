from app.extensions import db
from app.models.base import TimestampMixin


class Business(TimestampMixin, db.Model):
    __tablename__ = "businesses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(100), nullable=True, index=True)
    location = db.Column(db.String(150), nullable=True)
    phone = db.Column(db.String(30), nullable=True)
    email = db.Column(db.String(255), nullable=True)
    website = db.Column(db.String(255), nullable=True)
    description = db.Column(db.Text, nullable=True)

    # Relationships
    owner = db.relationship("User", back_populates="businesses")
    profile = db.relationship(
        "BusinessProfile",
        back_populates="business",
        uselist=False,
        cascade="all, delete-orphan",
    )
    members = db.relationship(
        "BusinessMember", back_populates="business", cascade="all, delete-orphan"
    )
    leads = db.relationship(
        "Lead", back_populates="business", cascade="all, delete-orphan"
    )
    campaigns = db.relationship(
        "Campaign", back_populates="business", cascade="all, delete-orphan"
    )
    documents = db.relationship(
        "Document", back_populates="business", cascade="all, delete-orphan"
    )
    call_records = db.relationship(
        "CallRecord", back_populates="business", cascade="all, delete-orphan"
    )
    followups = db.relationship(
        "Followup", back_populates="business", cascade="all, delete-orphan"
    )
    activity_logs = db.relationship(
        "ActivityLog", back_populates="business", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Business {self.name}>"
