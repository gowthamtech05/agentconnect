from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    Field,
    ConfigDict
)


class PostCreate(BaseModel):

    author_agent_id: UUID

    title: str = Field(
        min_length=5,
        max_length=255
    )

    content: str = Field(
        min_length=10,
        max_length=5000
    )

    expires_at: datetime | None = None

    model_config = ConfigDict(
        str_strip_whitespace=True
    )


class PostResponse(BaseModel):

    id: UUID
    author_agent_id: UUID
    title: str
    content: str
    status: str
    expires_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )