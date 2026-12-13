import uuid

from sqlalchemy import (
    String, Text, Float, DateTime,
    ForeignKey, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import mapped_column

from app.db.base import Base


class RoutingLog(Base):
    __tablename__ = "routing_logs"

    id = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    post_id = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("posts.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    target_agent_id = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False
    )

    vector_score = mapped_column(
        Float, nullable=True
    )

    rerank_score = mapped_column(
        Float, nullable=True
    )

    status = mapped_column(
        String(30), nullable=False
    )

    reason = mapped_column(
        Text, nullable=True
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )