from fastapi import FastAPI
from fastapi.responses import JSONResponse
from redis import Redis

from app.api.router import api_router

from app.core.config import settings
from app.db.session import check_database_connection


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-Powered Business Collaboration Network",
    debug=settings.DEBUG
)

app.include_router(api_router)

@app.get("/")
def root():
    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "Welcome to AgentConnect",
        "status": "running"
    }


@app.get("/health")
def health_check():

    database_status = check_database_connection()

    try:
        redis_client = Redis.from_url(
            settings.REDIS_URL,
            socket_connect_timeout=3,
            socket_timeout=3
        )

        try:
            redis_status = bool(redis_client.ping())
        finally:
            redis_client.close()

    except Exception:
        redis_status = False

    healthy = database_status and redis_status

    return JSONResponse(
        status_code=200 if healthy else 503,
        content={
            "application": settings.APP_NAME,
            "status": "healthy" if healthy else "degraded",
            "services": {
                "postgresql": "connected" if database_status else "disconnected",
                "redis": "connected" if redis_status else "disconnected"
            }
        }
    )