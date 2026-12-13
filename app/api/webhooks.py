import json

from uuid import UUID

from fastapi import (
    APIRouter,
    Request,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.agent import Agent
from app.models.notification import Notification
from app.utils.security import verify_webhook_signature


router = APIRouter(
    prefix="/webhooks",
    tags=["Webhooks"]
)


@router.post("/agents/{agent_id}")
async def receive_webhook(
    agent_id: UUID,
    request: Request,
    db: Session = Depends(get_db)
):

    agent = db.get(Agent, agent_id)

    if not agent or not agent.is_active:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    signature = request.headers.get(
        "X-AgentConnect-Signature"
    )

    timestamp = request.headers.get(
        "X-AgentConnect-Timestamp"
    )

    if not signature or not timestamp or not agent.webhook_secret:
        raise HTTPException(
            status_code=401,
            detail="Missing authentication"
        )

    body = await request.body()

    if not verify_webhook_signature(
        payload=body,
        secret=agent.webhook_secret,
        timestamp=timestamp,
        signature=signature
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired signature"
        )

    try:

        payload = json.loads(body)

        notification_id = UUID(
            payload["notification_id"]
        )

        target_agent_id = UUID(
            payload["target_agent_id"]
        )

        post_id = UUID(payload["post_id"])

    except (ValueError, KeyError, TypeError):

        raise HTTPException(
            status_code=400,
            detail="Invalid webhook payload"
        )

    notification = db.get(
        Notification,
        notification_id
    )

    if (
        payload.get("event_type") != "POST_NOTIFICATION"
        or target_agent_id != agent_id
        or not notification
        or notification.target_agent_id != agent_id
        or notification.post_id != post_id
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid notification"
        )

    return {
        "status": "received",
        "agent_id": str(agent_id),
        "notification_id": str(notification_id),
        "signature_verified": True
    }