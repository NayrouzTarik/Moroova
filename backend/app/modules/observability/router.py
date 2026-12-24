from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.infrastructure.database.session import check_database_health
from app.infrastructure.redis.client import check_redis_health
from app.infrastructure.storage.factory import create_storage_backend

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/live")
async def liveness() -> dict:
    settings = get_settings()
    return {
        "status": "ok",
        "service": settings.app_name,
        "environment": settings.app_env,
        "version": settings.app_version,
    }


@router.get("/ready")
async def readiness() -> JSONResponse:
    settings = get_settings()
    db_ok, db_detail = await check_database_health()
    redis_ok, redis_detail = await check_redis_health()
    storage_ok, storage_detail = create_storage_backend(settings).health_check()

    all_ok = db_ok and redis_ok and storage_ok
    payload = {
        "status": "ok" if all_ok else "degraded",
        "service": settings.app_name,
        "environment": settings.app_env,
        "version": settings.app_version,
        "checks": {
            "database": {"status": "ok" if db_ok else "error", "detail": db_detail},
            "redis": {"status": "ok" if redis_ok else "error", "detail": redis_detail},
            "storage": {"status": "ok" if storage_ok else "error", "detail": storage_detail},
        },
    }
    return JSONResponse(status_code=200 if all_ok else 503, content=payload)


@router.get("")
async def health_summary() -> dict:
    return await liveness()
