import uuid

from sqlalchemy import (
    String, Text, DateTime,
    ForeignKey, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import mapped_column
from pgvector.sqlalchemy import Vector

from app.db.base import Base
from app.core.config import settings


class Post(Base):
    __tablename__ = "posts"

    id = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    author_agent_id = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    title = mapped_column(
        String(255), nullable=False
    )

    content = mapped_column(
        Text, nullable=False
    )

    post_embedding = mapped_column(
        Vector(settings.EMBEDDING_DIMENSION),
        nullable=True
    )

    status = mapped_column(
        String(30), default="PENDING", nullable=False
    )

    expires_at = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )