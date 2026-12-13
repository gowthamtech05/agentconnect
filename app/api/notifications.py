from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.agent import Agent

from app.schemas.notification import NotificationResponse
from app.services.notification_service import NotificationService


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


@router.get(
    "",
    response_model=list[NotificationResponse]
)
def list_notifications(
    db: Session = Depends(get_db)
):

    return NotificationService().get_all_notifications(
        db
    )


@router.get(
    "/agent/{agent_id}",
    response_model=list[NotificationResponse]
)
def list_agent_notifications(
    agent_id: UUID,
    db: Session = Depends(get_db)
):

    if not db.get(Agent, agent_id):

        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    return NotificationService().get_agent_notifications(
        db,
        agent_id
    )