from collections.abc import Callable
from uuid import UUID

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.core.security import decode_token
from app.infrastructure.database.session import get_db_session
from app.modules.auth.models import User

bearer_scheme = HTTPBearer(auto_error=False)


def extract_user_roles_and_permissions(user: User) -> tuple[list[str], list[str]]:
    roles = sorted({role.name for role in user.roles})
    permissions = sorted(
        {perm.code for role in user.roles for perm in role.permissions}
    )
    return roles, permissions


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db_session),
) -> User:
    if not credentials or not credentials.credentials:
        raise AppError("auth_required", "Authentication credentials required.", status_code=401)
    try:
        payload = decode_token(credentials.credentials)
    except jwt.PyJWTError as exc:
        raise AppError("invalid_token", "Invalid or expired access token.", status_code=401) from exc

    if payload.get("type") != "access":
        raise AppError("invalid_token_type", "Expected an access token.", status_code=401)

    try:
        user_id = UUID(str(payload.get("sub")))
    except ValueError as exc:
        raise AppError("invalid_token", "Invalid token subject.", status_code=401) from exc

    result = await db.execute(
        select(User).where(User.id == user_id, User.deleted_at.is_(None))
    )
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise AppError("user_inactive", "User account is inactive or not found.", status_code=401)
    return user


def require_permissions(*required_codes: str) -> Callable:
    async def dependency(user: User = Depends(get_current_user)) -> User:
        roles, permissions = extract_user_roles_and_permissions(user)
        if "owner" in roles:
            return user
        missing = [code for code in required_codes if code not in permissions]
        if missing:
            raise AppError(
                "forbidden",
                "Insufficient permissions for this action.",
                status_code=403,
                details={"missing_permissions": missing},
            )
        return user

    return dependency
