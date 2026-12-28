import secrets
from fastapi import Header, HTTPException
from src.common.config import settings

async def require_admin(x_admin_key: str = Header(default="")):
    if settings.ENV == "development" and not settings.ADMIN_API_KEY:
        return
    if not settings.ADMIN_API_KEY or not secrets.compare_digest(x_admin_key, settings.ADMIN_API_KEY):
        raise HTTPException(403, "Admin access required")
