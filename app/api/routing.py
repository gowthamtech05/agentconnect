from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.post import Post
from app.schemas.routing import RoutingResponse
from app.services.routing_service import RoutingService


router = APIRouter(
    prefix="/routing",
    tags=["Routing"]
)


@router.post(
    "/{post_id}",
    response_model=RoutingResponse
)
def route_post(
    post_id: UUID,
    db: Session = Depends(get_db)
):

    if not db.get(Post, post_id):

        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    try:

        return RoutingService().route_post(
            db=db,
            post_id=post_id
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Routing service unavailable"
        )