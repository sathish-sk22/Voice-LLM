from app.extensions import db
from app.models.base import TimestampMixin


class BusinessMember(TimestampMixin, db.Model):
    """Links users to businesses with a role for multi-tenant RBAC."""

    __tablename__ = "business_members"

    id = db.Column(db.Integer, primary_key=True)
    business_id = db.Column(
        db.Integer,
        db.ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role = db.Column(db.String(50), default="owner", nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("business_id", "user_id", name="uq_business_member"),
    )

    business = db.relationship("Business", back_populates="members")
    user = db.relationship("User", back_populates="memberships")

    def __repr__(self) -> str:
        return f"<BusinessMember business={self.business_id} user={self.user_id} role={self.role}>"
