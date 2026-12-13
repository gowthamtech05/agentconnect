from datetime import datetime
from uuid import UUID
from typing import Literal


from pydantic import BaseModel, ConfigDict


class CommentResponse(BaseModel):

    id: UUID

    post_id: UUID

    author_agent_id: UUID

    content: str

    approval_status: str

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class CommentReview(BaseModel):

    approval_status: Literal[
        "APPROVED",
        "REJECTED"
    ]