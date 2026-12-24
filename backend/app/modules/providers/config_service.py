from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from sqlalchemy import desc, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.core.logging import trace_id_var
from app.infrastructure.database.models import (
    AIProvider,
    ProviderConfigVersion,
    ProviderHealthCheck,
    ProviderModel,
    SecretReference,
)
from app.infrastructure.secrets.resolver import EnvSecretResolver, SecretResolver
from app.modules.auth.models import AuditLog
from app.modules.providers.registry import provider_registry
from app.modules.providers.schemas import CredentialStatus, ProviderResponse


def mask_credential_hint(secret_value: str | None) -> str | None:
    if not secret_value:
        return None
    if len(secret_value) <= 6:
        return "******"
    return f"{'*' * 6}{secret_value[-4:]}"


def build_credential_status(
    secret_ref: SecretReference | None,
    resolver: SecretResolver | None = None,
) -> CredentialStatus:
    if secret_ref is None:
        return CredentialStatus(reference_name=None, configured=False, masked_hint=None)
    sec_resolver = resolver or EnvSecretResolver()
    try:
        resolved = sec_resolver.resolve(secret_ref.reference_uri)
    except ValueError:
        resolved = None
    return CredentialStatus(
        reference_name=secret_ref.name,
        configured=bool(resolved),
        masked_hint=mask_credential_hint(resolved),
    )


def serialize_provider(
    provider: AIProvider,
    secret_ref: SecretReference | None,
    resolver: SecretResolver | None = None,
) -> ProviderResponse:
    return ProviderResponse(
        id=provider.id,
        slug=provider.slug,
        display_name=provider.display_name,
        category=provider.category,  # type: ignore[arg-type]
        endpoint_url=provider.endpoint_url,
        priority=provider.priority,
        is_primary=provider.is_primary,
        is_fallback=provider.is_fallback,
        is_enabled=provider.is_enabled,
        concurrency_limit=provider.concurrency_limit,
        timeout_seconds=provider.timeout_seconds,
        health_status=provider.health_status,
        row_version=provider.row_version,
        credentials=build_credential_status(secret_ref, resolver=resolver),
        config_json=provider.config_json,
        created_at=provider.created_at,
        updated_at=provider.updated_at,
    )


async def write_provider_audit_log(
    db: AsyncSession,
    *,
    actor_user_id: UUID | None,
    action: str,
    resource_type: str,
    resource_id: str | None,
    details: dict[str, Any] | None = None,
) -> None:
    safe_details = dict(details or {})
    # Never allow raw secret values inside audit payloads
    for forbidden in ("api_key", "secret", "authorization", "token", "password"):
        safe_details.pop(forbidden, None)
    db.add(
        AuditLog(
            actor_user_id=actor_user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            trace_id=trace_id_var.get(),
            details=safe_details,
        )
    )


async def build_configuration_snapshot(db: AsyncSession) -> dict[str, Any]:
    providers_res = await db.execute(select(AIProvider).order_by(AIProvider.category, AIProvider.priority))
    providers = list(providers_res.scalars().all())

    models_res = await db.execute(select(ProviderModel))
    models_by_provider: dict[UUID, list[dict[str, Any]]] = {}
    for m in models_res.scalars().all():
        models_by_provider.setdefault(m.provider_id, []).append(
            {
                "id": str(m.id),
                "model_identifier": m.model_identifier,
                "supported_languages": m.supported_languages,
                "supports_streaming": m.supports_streaming,
                "supports_tool_calling": m.supports_tool_calling,
                "max_tokens": m.max_tokens,
                "is_active": m.is_active,
            }
        )

    return {
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "providers": [
            {
                "id": str(p.id),
                "slug": p.slug,
                "category": p.category,
                "priority": p.priority,
                "is_primary": p.is_primary,
                "is_fallback": p.is_fallback,
                "is_enabled": p.is_enabled,
                "concurrency_limit": p.concurrency_limit,
                "timeout_seconds": p.timeout_seconds,
                "row_version": p.row_version,
                "models": models_by_provider.get(p.id, []),
            }
            for p in providers
        ],
    }


async def create_config_version(
    db: AsyncSession,
    *,
    actor_user_id: UUID | None,
    notes: str | None = None,
    activate_immediately: bool = False,
) -> ProviderConfigVersion:
    max_ver_res = await db.execute(select(func.coalesce(func.max(ProviderConfigVersion.version_number), 0)))
    next_version = int(max_ver_res.scalar_one()) + 1
    snapshot = await build_configuration_snapshot(db)

    record = ProviderConfigVersion(
        version_number=next_version,
        snapshot=snapshot,
        created_by_user_id=actor_user_id,
        is_active=False,
        notes=notes,
    )
    db.add(record)
    await db.flush()

    await write_provider_audit_log(
        db,
        actor_user_id=actor_user_id,
        action="provider.config.create",
        resource_type="provider_config_version",
        resource_id=str(next_version),
        details={"notes": notes, "activate_immediately": activate_immediately},
    )

    if activate_immediately:
        record = await activate_config_version(
            db, version_number=next_version, actor_user_id=actor_user_id
        )
    else:
        await db.commit()
        await db.refresh(record)
    return record


async def activate_config_version(
    db: AsyncSession,
    *,
    version_number: int,
    actor_user_id: UUID | None,
) -> ProviderConfigVersion:
    res = await db.execute(
        select(ProviderConfigVersion).where(ProviderConfigVersion.version_number == version_number)
    )
    target = res.scalar_one_or_none()
    if target is None:
        raise AppError(
            "config_version_not_found",
            f"Configuration version {version_number} not found.",
            status_code=404,
        )

    await db.execute(
        update(ProviderConfigVersion)
        .where(ProviderConfigVersion.is_active.is_(True))
        .values(is_active=False)
    )
    target.is_active = True
    provider_registry.active_version = target.version_number

    await write_provider_audit_log(
        db,
        actor_user_id=actor_user_id,
        action="provider.config.activate",
        resource_type="provider_config_version",
        resource_id=str(version_number),
        details={"version_number": version_number},
    )
    await db.commit()
    await db.refresh(target)
    return target


async def record_health_check_result(
    db: AsyncSession,
    *,
    provider: AIProvider,
    status: str,
    latency_ms: float | None,
    error_message: str | None = None,
) -> ProviderHealthCheck:
    now = datetime.now(timezone.utc)
    provider.health_status = status
    record = ProviderHealthCheck(
        provider_id=provider.id,
        status=status,
        latency_ms=latency_ms,
        error_message=error_message,
        checked_at=now,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record


async def list_config_history(db: AsyncSession) -> list[ProviderConfigVersion]:
    res = await db.execute(
        select(ProviderConfigVersion).order_by(desc(ProviderConfigVersion.version_number))
    )
    return list(res.scalars().all())
