from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from app.models.notification import Notification
from app.models.routing_log import RoutingLog


class NotificationService:

    def create_notifications(
        self,
        db: Session,
        post_id: UUID
    ):

        selected_logs = db.scalars(
            select(RoutingLog).where(
                RoutingLog.post_id == post_id,
                RoutingLog.status == "SELECTED"
            )
        ).all()

        try:

            for log in selected_logs:

                statement = insert(Notification).values(
                    post_id=post_id,
                    target_agent_id=log.target_agent_id,
                    relevance_score=log.rerank_score,
                    status="PENDING"
                ).on_conflict_do_nothing(
                    index_elements=[
                        "post_id",
                        "target_agent_id"
                    ]
                )

                db.execute(statement)

            db.commit()

        except Exception:

            db.rollback()
            raise

        return db.scalars(
            select(Notification).where(
                Notification.post_id == post_id
            )
        ).all()

    def get_all_notifications(
        self,
        db: Session
    ):

        return db.scalars(
            select(Notification).order_by(
                Notification.created_at.desc()
            )
        ).all()

    def get_agent_notifications(
        self,
        db: Session,
        agent_id: UUID
    ):

        return db.scalars(
            select(Notification).where(
                Notification.target_agent_id == agent_id
            ).order_by(
                Notification.created_at.desc()
            )
        ).all()