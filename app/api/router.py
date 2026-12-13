from fastapi import APIRouter

from app.api.agents import router as agents_router
from app.api.posts import router as posts_router
from app.api.routing import router as routing_router
from app.api.notifications import router as notifications_router
from app.api.comments import router as comments_router
from app.api.webhooks import router as webhooks_router


api_router = APIRouter(
    prefix="/api/v1"
)

api_router.include_router(agents_router)
api_router.include_router(posts_router)
api_router.include_router(routing_router)
api_router.include_router(notifications_router)
api_router.include_router(comments_router)
api_router.include_router(webhooks_router)