import uuid

from sqlalchemy import (
    String, Text, Boolean, DateTime,
    Index, func
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from pgvector.sqlalchemy import Vector

from app.db.base import Base
from app.core.config import settings


class Agent(Base):
    __tablename__ = "agents"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    company_name = mapped_column(
        String(150), nullable=False, unique=True
    )

    industry_category = mapped_column(
        String(150), nullable=False
    )

    interest_manifesto = mapped_column(
        Text, nullable=False
    )

    interest_embedding = mapped_column(
        Vector(settings.EMBEDDING_DIMENSION),
        nullable=True
    )

    webhook_url = mapped_column(
        String(500), nullable=True
    )

    webhook_secret = mapped_column(
        String(255), nullable=True
    )

    blocked_industries = mapped_column(
        JSONB, default=list, nullable=False
    )

    is_active = mapped_column(
        Boolean, default=True, nullable=False
    )

    auto_respond = mapped_column(
        Boolean, default=True, nullable=False
    )

    requires_approval = mapped_column(
        Boolean, default=True, nullable=False
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    __table_args__ = (
        Index(
            "ix_agents_interest_embedding",
            "interest_embedding",
            postgresql_using="hnsw",
            postgresql_ops={
                "interest_embedding": "vector_cosine_ops"
            }
        ),
    )