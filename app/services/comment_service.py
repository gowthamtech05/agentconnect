import logging
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from app.models.agent import Agent
from app.models.post import Post
from app.models.comment import Comment
from app.models.notification import Notification

from app.agents.decision_agent import DecisionAgent
from app.services.moderation_service import (
    ModerationService,
    UnsafeContentError
)


logger = logging.getLogger(__name__)


class CommentService:

    def generate_comment(
        self,
        db: Session,
        notification: Notification
    ):

        if notification.status not in [
            "AVAILABLE",
            "DELIVERED"
        ]:
            return None

        agent = db.get(
            Agent,
            notification.target_agent_id
        )

        post = db.get(
            Post,
            notification.post_id
        )

        if not agent or not post:
            return None

        if not agent.is_active:
            return None

        if not agent.auto_respond:
            return None

        if agent.id == post.author_agent_id:
            return None

        existing_comment = db.scalar(
            select(Comment).where(
                Comment.post_id == post.id,
                Comment.author_agent_id == agent.id
            )
        )

        if existing_comment:
            return existing_comment

        decision = DecisionAgent().evaluate(
            agent,
            post
        )

        if not decision.interested:
            return None

        content = decision.comment.strip()

        if not content:
            return None

        try:
            ModerationService().ensure_safe(content)
        except UnsafeContentError:
            logger.warning(
                "Unsafe AI comment blocked for agent %s",
                notification.target_agent_id
            )
            return None

        try:

            statement = insert(Comment).values(
                post_id=post.id,
                author_agent_id=agent.id,
                content=content,
                approval_status="PENDING"
            ).on_conflict_do_nothing(
                index_elements=[
                    "post_id",
                    "author_agent_id"
                ]
            )

            db.execute(statement)

            db.commit()

        except Exception:

            db.rollback()
            raise

        return db.scalar(
            select(Comment).where(
                Comment.post_id == post.id,
                Comment.author_agent_id == agent.id
            )
        )

    def get_all_comments(
        self,
        db: Session
    ):

        return db.scalars(
            select(Comment).order_by(
                Comment.created_at.desc()
            )
        ).all()

    def get_pending_comments(
        self,
        db: Session
    ):

        return db.scalars(
            select(Comment).where(
                Comment.approval_status == "PENDING"
            ).order_by(
                Comment.created_at.desc()
            )
        ).all()

    def get_post_comments(
        self,
        db: Session,
        post_id: UUID
    ):

        return db.scalars(
            select(Comment).where(
                Comment.post_id == post_id,
                Comment.approval_status == "APPROVED"
            ).order_by(
                Comment.created_at.asc()
            )
        ).all()

    def review_comment(
        self,
        db: Session,
        comment_id: UUID,
        approval_status: str
    ):

        if approval_status not in [
            "APPROVED",
            "REJECTED"
        ]:
            raise ValueError("Invalid approval status")

        comment = db.scalar(
            select(Comment).where(
                Comment.id == comment_id
            ).with_for_update()
        )

        if not comment:
            return None

        if comment.approval_status != "PENDING":
            raise ValueError(
                "Comment has already been reviewed"
            )

        try:

            comment.approval_status = approval_status

            db.commit()

            db.refresh(comment)

        except Exception:

            db.rollback()
            raise

        return comment