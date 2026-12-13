from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.post import Post

from app.core.auth import require_admin

from app.schemas.comment import (
    CommentResponse,
    CommentReview
)

from app.services.comment_service import CommentService


router = APIRouter(
    tags=["Comments"]
)


@router.get(
    "/comments",
    response_model=list[CommentResponse],
    dependencies=[Depends(require_admin)]
)
def list_comments(
    db: Session = Depends(get_db)
):

    return CommentService().get_all_comments(db)


@router.get(
    "/comments/pending",
    response_model=list[CommentResponse],
    dependencies=[Depends(require_admin)]
)
def list_pending_comments(
    db: Session = Depends(get_db)
):

    return CommentService().get_pending_comments(db)


@router.get(
    "/posts/{post_id}/comments",
    response_model=list[CommentResponse]
)
def list_post_comments(
    post_id: UUID,
    db: Session = Depends(get_db)
):

    if not db.get(Post, post_id):

        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    return CommentService().get_post_comments(
        db,
        post_id
    )


@router.patch(
    "/comments/{comment_id}/review",
    response_model=CommentResponse,
    dependencies=[Depends(require_admin)]
)
def review_comment(
    comment_id: UUID,
    review: CommentReview,
    db: Session = Depends(get_db)
):

    try:

        comment = CommentService().review_comment(
            db=db,
            comment_id=comment_id,
            approval_status=review.approval_status
        )

    except ValueError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    if not comment:

        raise HTTPException(
            status_code=404,
            detail="Comment not found"
        )

    return comment