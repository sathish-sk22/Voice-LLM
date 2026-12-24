from app.extensions import db
from app.models.base import TimestampMixin


class User(TimestampMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default="owner", nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    preferences = db.Column(db.JSON, default=dict, nullable=False)
    reset_token_hash = db.Column(db.String(255), nullable=True)
    reset_token_expires_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    businesses = db.relationship(
        "Business", back_populates="owner", cascade="all, delete-orphan"
    )
    memberships = db.relationship(
        "BusinessMember", back_populates="user", cascade="all, delete-orphan"
    )
    uploaded_documents = db.relationship("Document", back_populates="uploader")
    activity_logs = db.relationship("ActivityLog", back_populates="user")

    def __repr__(self) -> str:
        return f"<User {self.email}>"
