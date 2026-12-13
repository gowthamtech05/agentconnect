from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class NotificationResponse(BaseModel):

    id: UUID

    post_id: UUID

    target_agent_id: UUID

    relevance_score: float

    status: str

    delivered_at: datetime | None

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )