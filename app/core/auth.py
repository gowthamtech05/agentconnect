import secrets

from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader

from app.core.config import settings


admin_key_header = APIKeyHeader(
    name="X-Admin-Key",
    auto_error=False
)


def require_admin(
    api_key: str | None = Depends(admin_key_header)
):

    if not api_key or not secrets.compare_digest(
        api_key.encode("utf-8"),
        settings.ADMIN_API_KEY.encode("utf-8")
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid or missing administrator API key"
        )

    return True