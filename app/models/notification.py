import uuid

from sqlalchemy import (
    String, DateTime, Float,
    ForeignKey, UniqueConstraint, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import mapped_column

from app.db.base import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    post_id = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("posts.id", ondelete="CASCADE"),
        nullable=False
    )

    target_agent_id = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    relevance_score = mapped_column(
        Float, nullable=False
    )

    status = mapped_column(
        String(30), default="PENDING", nullable=False
    )

    delivered_at = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "post_id",
            "target_agent_id",
            name="uq_notification_post_agent"
        ),
    )