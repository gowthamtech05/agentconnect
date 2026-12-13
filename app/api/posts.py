from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.schemas.post import (
    PostCreate,
    PostResponse
)

from app.services.moderation_service import (
    UnsafeContentError,
    ModerationUnavailableError
)

from app.services.post_service import (
    create_post,
    get_all_posts,
    get_post_by_id,
    AgentNotFoundError,
    InactiveAgentError
)


router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)


@router.post(
    "",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED
)
def publish_post(
    post_data: PostCreate,
    db: Session = Depends(get_db)
):

    try:
        return create_post(db, post_data)

    except AgentNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except InactiveAgentError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error)
        )

    except UnsafeContentError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    except ModerationUnavailableError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc)
        )


@router.get(
    "",
    response_model=list[PostResponse]
)
def list_posts(
    db: Session = Depends(get_db)
):

    return get_all_posts(db)


@router.get(
    "/{post_id}",
    response_model=PostResponse
)
def retrieve_post(
    post_id: UUID,
    db: Session = Depends(get_db)
):

    post = get_post_by_id(db, post_id)

    if not post:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    return post