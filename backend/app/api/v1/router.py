from fastapi import APIRouter

from app.modules.auth.router import router as auth_router
from app.modules.conversations.router import router as conversations_router
from app.modules.observability.router import router as health_router
from app.modules.providers.router import router as admin_providers_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(conversations_router)
api_v1_router.include_router(admin_providers_router)
