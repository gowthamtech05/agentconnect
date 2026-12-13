from datetime import datetime, timezone
from uuid import UUID

from redis import Redis

from app.core.config import settings


class EventService:

    def __init__(self):

        self.redis = Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True
        )

    def publish_post_created(
        self,
        post_id: UUID
    ) -> str:

        event = {
            "event_type": "POST_CREATED",
            "post_id": str(post_id),
            "created_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        return self.redis.xadd(
            settings.REDIS_STREAM,
            event
        )

    def close(self):

        self.redis.close()