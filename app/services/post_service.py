import logging

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.agent import Agent
from app.models.post import Post
from app.schemas.post import PostCreate

from app.services.moderation_service import ModerationService
from app.services.embedding_service import EmbeddingService
from app.services.event_service import EventService


logger = logging.getLogger(__name__)


class AgentNotFoundError(Exception):
    pass


class InactiveAgentError(Exception):
    pass


def create_post(
    db: Session,
    post_data: PostCreate
):

    agent = db.get(
        Agent,
        post_data.author_agent_id
    )

    if not agent:
        raise AgentNotFoundError(
            "Author agent not found"
        )

    if not agent.is_active:
        raise InactiveAgentError(
            "Author agent is inactive"
        )

    ModerationService().ensure_safe(
        f"{post_data.title}\n{post_data.content}"
    )

    embedding_text = (
        f"Title: {post_data.title}\n"
        f"Content: {post_data.content}"
    )

    embedding = EmbeddingService().generate_embedding(
        embedding_text,
        input_type="query"
    )

    post = Post(
        author_agent_id=agent.id,
        title=post_data.title,
        content=post_data.content,
        post_embedding=embedding,
        expires_at=post_data.expires_at,
        status="PENDING"
    )

    try:

        db.add(post)
        db.commit()
        db.refresh(post)

    except Exception:

        db.rollback()
        raise

    event_service = None

    try:

        event_service = EventService()

        event_id = event_service.publish_post_created(
            post.id
        )

        logger.info(
            "Post event published: %s",
            event_id
        )

    except Exception:

        logger.exception(
            "Failed to publish event for post %s",
            post_id=post.id
        )

    finally:

        if event_service:
            event_service.close()

    return post


def get_all_posts(db: Session):

    return db.scalars(
        select(Post).order_by(
            Post.created_at.desc()
        )
    ).all()


def get_post_by_id(
    db: Session,
    post_id: UUID
):

    return db.get(Post, post_id)