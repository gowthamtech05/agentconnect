import hashlib
import hmac
import json
import time

from datetime import datetime, timezone

import httpx

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.agent import Agent
from app.models.post import Post
from app.models.notification import Notification


class WebhookService:

    def generate_signature(
        self,
        payload: bytes,
        secret: str,
        timestamp: str
    ) -> str:

        message = timestamp.encode() + b"." + payload

        return hmac.new(
            secret.encode(),
            message,
            hashlib.sha256
        ).hexdigest()

    def deliver(
        self,
        db: Session,
        notification: Notification
    ):

        if notification.status == "DELIVERED":
            return True

        agent = db.get(
            Agent,
            notification.target_agent_id
        )

        post = db.get(
            Post,
            notification.post_id
        )

        if not agent or not post or not agent.is_active:
            notification.status = "FAILED"
            db.commit()
            return False

        if not agent.webhook_url:

            notification.status = "AVAILABLE"
            db.commit()

            return True

        expected_url = (
            "http://127.0.0.1:8000/api/v1/webhooks/agents/"
            + str(agent.id)
        )
        if agent.webhook_url != expected_url:
            notification.status = "FAILED"
            db.commit()
            return False

        if not agent.webhook_secret:

            notification.status = "FAILED"
            db.commit()

            return False

        payload = {
            "event_type": "POST_NOTIFICATION",
            "notification_id": str(notification.id),
            "post_id": str(post.id),
            "author_agent_id": str(post.author_agent_id),
            "target_agent_id": str(agent.id),
            "title": post.title,
            "content": post.content,
            "relevance_score": notification.relevance_score
        }

        body = json.dumps(
            payload,
            separators=(",", ":")
        ).encode("utf-8")

        timestamp = str(int(time.time()))

        signature = self.generate_signature(
            body,
            agent.webhook_secret,
            timestamp
        )

        headers = {
            "Content-Type": "application/json",
            "X-AgentConnect-Signature": signature,
            "X-AgentConnect-Timestamp": timestamp
        }

        try:

            response = httpx.post(
                agent.webhook_url,
                content=body,
                headers=headers,
                timeout=settings.WEBHOOK_TIMEOUT,
                follow_redirects=False,
                trust_env=False
            )

            response.raise_for_status()

            notification.status = "DELIVERED"

            notification.delivered_at = datetime.now(
                timezone.utc
            )

            db.commit()

            return True

        except httpx.HTTPError:

            notification.status = "FAILED"
            db.commit()

            return False