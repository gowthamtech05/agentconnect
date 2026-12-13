import logging
import time

from uuid import UUID

from redis import Redis
from redis.exceptions import ResponseError

from app.services.notification_service import NotificationService
from app.services.webhook_service import WebhookService

from app.core.config import settings
from app.db.session import SessionLocal
from app.models.post import Post

from app.services.comment_service import CommentService

from app.services.routing_service import RoutingService


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


class PostWorker:

    def __init__(self):

        self.redis = Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_timeout=30,
            socket_connect_timeout=5,
            health_check_interval=30
        )

        self.stream = settings.REDIS_STREAM
        self.group = settings.REDIS_CONSUMER_GROUP
        self.consumer = settings.REDIS_CONSUMER_NAME

    def create_consumer_group(self):

        try:

            self.redis.xgroup_create(
                name=self.stream,
                groupname=self.group,
                id="0",
                mkstream=True
            )

            logger.info(
                "Consumer group created"
            )

        except ResponseError as error:

            if "BUSYGROUP" not in str(error):
                raise

            logger.info(
                "Consumer group already exists"
            )

    def process_event(
        self,
        message_id: str,
        event: dict
    ):

        event_type = event.get("event_type")

        if event_type != "POST_CREATED":

            logger.warning(
                "Unsupported event: %s",
                event_type
            )

            self.redis.xack(
                self.stream,
                self.group,
                message_id
            )

            return

        post_id = UUID(event["post_id"])

        logger.info(
            "Processing post: %s",
            post_id
        )

        with SessionLocal() as db:

            post = db.get(Post, post_id)

            if not post:

                logger.warning("Post not found")

            else:

                if post.status != "ROUTED":

                    result = RoutingService().route_post(
                        db=db,
                        post_id=post_id
                    )

                    logger.info(
                        "Routing completed | Selected: %s | Rejected: %s",
                        result["selected_count"],
                        result["rejected_count"]
                    )

                else:

                    logger.info(
                        "Post already routed: %s",
                        post_id
                    )

                notifications = (
                    NotificationService()
                    .create_notifications(
                        db=db,
                        post_id=post_id
                    )
                )

                logger.info(
                    "Notifications found or created: %s",
                    len(notifications)
                )

                webhook_service = WebhookService()

                comment_service = CommentService()

                for notification in notifications:

                    if notification.status not in [
                        "DELIVERED",
                        "AVAILABLE"
                    ]:

                        webhook_service.deliver(
                            db=db,
                            notification=notification
                        )

                    logger.info(
                        "Notification %s | Status: %s",
                        notification.id,
                        notification.status
                    )

                    if notification.status not in [
                        "AVAILABLE",
                        "DELIVERED"
                    ]:
                        continue

                    logger.info(
                        "Evaluating opportunity for agent: %s",
                        notification.target_agent_id
                    )

                    comment = (
                        comment_service.generate_comment(
                            db=db,
                            notification=notification
                        )
                    )

                    if comment:

                        logger.info(
                            "AI comment %s | Approval: %s",
                            comment.id,
                            comment.approval_status
                        )

                    else:

                        logger.info(
                            "No AI comment generated"
                        )

        self.redis.xack(
            self.stream,
            self.group,
            message_id
        )

        logger.info(
            "Event acknowledged: %s",
            message_id
        )

    def run(self):

        self.create_consumer_group()

        logger.info(
            "AgentConnect worker started"
        )

        logger.info(
            "Listening to stream: %s",
            self.stream
        )

        while True:

            try:

                # Retry pending events for this consumer
                messages = self.redis.xreadgroup(
                    groupname=self.group,
                    consumername=self.consumer,
                    streams={self.stream: "0"},
                    count=5
                )

                if not any(
                    events for _, events in messages
                ):

                    messages = self.redis.xreadgroup(
                        groupname=self.group,
                        consumername=self.consumer,
                        streams={self.stream: ">"},
                        count=5,
                        block=settings.REDIS_BLOCK_MS
                    )

                for _, events in messages:

                    for message_id, event in events:

                        try:

                            self.process_event(
                                message_id,
                                event
                            )

                        except Exception:

                            logger.exception(
                                "Event processing failed: %s",
                                message_id
                            )

                            time.sleep(5)

            except KeyboardInterrupt:

                logger.info("Worker stopped")
                break

            except Exception:

                logger.exception(
                    "Worker error"
                )

                time.sleep(5)

        self.redis.close()


if __name__ == "__main__":

    worker = PostWorker()
    worker.run()