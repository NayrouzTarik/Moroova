from datetime import datetime, timezone
from uuid import UUID

import jwt
from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.logging import trace_id_var
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.infrastructure.database.models import Customer
from app.infrastructure.database.session import get_db_session
from app.modules.auth.dependencies import extract_user_roles_and_permissions, get_current_user
from app.modules.auth.models import AuditLog, Role, User, UserSession
from app.modules.auth.schemas import (
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserSummary,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _to_user_summary(user: User) -> UserSummary:
    roles, permissions = extract_user_roles_and_permissions(user)
    return UserSummary(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        preferred_language=user.preferred_language,
        roles=roles,
        permissions=permissions,
    )


async def _issue_tokens(user: User, request: Request, db: AsyncSession) -> TokenResponse:
    settings = get_settings()
    roles, permissions = extract_user_roles_and_permissions(user)
    access_token, _access_jti, _access_exp = create_access_token(
        str(user.id), roles=roles, permissions=permissions
    )
    refresh_token, refresh_jti, refresh_exp = create_refresh_token(str(user.id))

    db.add(
        UserSession(
            user_id=user.id,
            refresh_token_jti=refresh_jti,
            user_agent=request.headers.get("User-Agent"),
            ip_address=request.client.host if request.client else None,
            expires_at=refresh_exp,
        )
    )
    await db.commit()

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.access_token_expire_minutes * 60,
        user=_to_user_summary(user),
    )


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(
    payload: RegisterRequest,
    request: Request,
    db: AsyncSession = Depends(get_db_session),
) -> TokenResponse:
    normalized_email = payload.email.lower()
    existing = await db.execute(select(User).where(User.email == normalized_email))
    if existing.scalar_one_or_none():
        raise AppError("email_in_use", "An account with this email already exists.", status_code=409)

    user = User(
        email=normalized_email,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        preferred_language=payload.preferred_language,
    )
    role_res = await db.execute(select(Role).where(Role.name == "customer"))
    customer_role = role_res.scalar_one_or_none()
    if customer_role:
        user.roles.append(customer_role)

    db.add(user)
    await db.flush()

    db.add(Customer(user_id=user.id, primary_language=payload.preferred_language))
    db.add(
        AuditLog(
            actor_user_id=user.id,
            action="auth.register",
            resource_type="user",
            resource_id=str(user.id),
            trace_id=trace_id_var.get(),
            ip_address=request.client.host if request.client else None,
        )
    )
    await db.flush()
    reloaded = await db.execute(
        select(User)
        .options(selectinload(User.roles).selectinload(Role.permissions))
        .where(User.id == user.id)
    )
    user = reloaded.scalar_one()
    return await _issue_tokens(user, request, db)


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db_session),
) -> TokenResponse:
    result = await db.execute(
        select(User)
        .options(selectinload(User.roles).selectinload(Role.permissions))
        .where(User.email == payload.email.lower(), User.deleted_at.is_(None))
    )
    user = result.scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise AppError("invalid_credentials", "Invalid email or password.", status_code=401)
    if not user.is_active:
        raise AppError("user_inactive", "Account is disabled.", status_code=403)

    user.last_login_at = datetime.now(timezone.utc)
    return await _issue_tokens(user, request, db)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    payload: RefreshRequest,
    request: Request,
    db: AsyncSession = Depends(get_db_session),
) -> TokenResponse:
    try:
        decoded = decode_token(payload.refresh_token)
    except jwt.PyJWTError as exc:
        raise AppError("invalid_token", "Invalid or expired refresh token.", status_code=401) from exc

    if decoded.get("type") != "refresh":
        raise AppError("invalid_token_type", "Expected a refresh token.", status_code=401)

    jti = str(decoded.get("jti", ""))
    session_res = await db.execute(
        select(UserSession).where(UserSession.refresh_token_jti == jti)
    )
    stored = session_res.scalar_one_or_none()
    if not stored or stored.revoked_at is not None:
        raise AppError("session_revoked", "Refresh session is revoked or invalid.", status_code=401)

    user_res = await db.execute(select(User).where(User.id == UUID(str(decoded["sub"]))))
    user = user_res.scalar_one_or_none()
    if not user or not user.is_active:
        raise AppError("user_inactive", "User account is inactive.", status_code=401)

    stored.revoked_at = datetime.now(timezone.utc)
    return await _issue_tokens(user, request, db)


@router.post("/logout", status_code=204)
async def logout(
    payload: LogoutRequest,
    db: AsyncSession = Depends(get_db_session),
) -> None:
    try:
        decoded = decode_token(payload.refresh_token)
    except jwt.PyJWTError:
        return
    jti = str(decoded.get("jti", ""))
    session_res = await db.execute(
        select(UserSession).where(UserSession.refresh_token_jti == jti)
    )
    stored = session_res.scalar_one_or_none()
    if stored and stored.revoked_at is None:
        stored.revoked_at = datetime.now(timezone.utc)
        await db.commit()


@router.get("/me", response_model=UserSummary)
async def me(current_user: User = Depends(get_current_user)) -> UserSummary:
    return _to_user_summary(current_user)
