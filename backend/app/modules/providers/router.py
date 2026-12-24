from uuid import UUID

from fastapi import APIRouter, Depends, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.infrastructure.database.models import AIProvider, ProviderModel, SecretReference
from app.infrastructure.database.session import get_db_session
from app.infrastructure.secrets.resolver import EnvSecretResolver
from app.modules.auth.dependencies import require_permissions
from app.modules.auth.models import User
from app.modules.providers.config_service import (
    activate_config_version,
    create_config_version,
    list_config_history,
    record_health_check_result,
    serialize_provider,
    write_provider_audit_log,
)
from app.modules.providers.health import health_tracker
from app.modules.providers.schemas import (
    ConfigVersionCreateRequest,
    ConfigVersionResponse,
    ProviderCreateRequest,
    ProviderHealthResponse,
    ProviderModelCreateRequest,
    ProviderModelResponse,
    ProviderModelUpdateRequest,
    ProviderResponse,
    ProviderUpdateRequest,
)

router = APIRouter(prefix="/admin/providers", tags=["Admin - AI Providers"])


async def _get_provider_or_404(db: AsyncSession, provider_id: UUID) -> tuple[AIProvider, SecretReference | None]:
    res = await db.execute(select(AIProvider).where(AIProvider.id == provider_id))
    provider = res.scalar_one_or_none()
    if provider is None:
        raise AppError("provider_not_found", "Provider not found.", status_code=404)
    secret_ref = None
    if provider.secret_reference_id:
        sr_res = await db.execute(select(SecretReference).where(SecretReference.id == provider.secret_reference_id))
        secret_ref = sr_res.scalar_one_or_none()
    return provider, secret_ref


@router.get("/configurations/history", response_model=list[ConfigVersionResponse])
async def get_configuration_history(
    _user: User = Depends(require_permissions("providers:read")),
    db: AsyncSession = Depends(get_db_session),
) -> list[ConfigVersionResponse]:
    rows = await list_config_history(db)
    return [
        ConfigVersionResponse(
            id=r.id,
            version_number=r.version_number,
            is_active=r.is_active,
            notes=r.notes,
            snapshot=r.snapshot,
            created_by_user_id=r.created_by_user_id,
            created_at=r.created_at,
        )
        for r in rows
    ]


@router.post("/configurations", response_model=ConfigVersionResponse, status_code=201)
async def create_configuration(
    payload: ConfigVersionCreateRequest,
    user: User = Depends(require_permissions("providers:write")),
    db: AsyncSession = Depends(get_db_session),
) -> ConfigVersionResponse:
    row = await create_config_version(
        db,
        actor_user_id=user.id,
        notes=payload.notes,
        activate_immediately=payload.activate_immediately,
    )
    return ConfigVersionResponse(
        id=row.id,
        version_number=row.version_number,
        is_active=row.is_active,
        notes=row.notes,
        snapshot=row.snapshot,
        created_by_user_id=row.created_by_user_id,
        created_at=row.created_at,
    )


@router.post("/configurations/{version}/activate", response_model=ConfigVersionResponse)
async def activate_configuration(
    version: int,
    user: User = Depends(require_permissions("providers:write")),
    db: AsyncSession = Depends(get_db_session),
) -> ConfigVersionResponse:
    row = await activate_config_version(db, version_number=version, actor_user_id=user.id)
    return ConfigVersionResponse(
        id=row.id,
        version_number=row.version_number,
        is_active=row.is_active,
        notes=row.notes,
        snapshot=row.snapshot,
        created_by_user_id=row.created_by_user_id,
        created_at=row.created_at,
    )


@router.get("", response_model=list[ProviderResponse])
async def list_providers(
    _user: User = Depends(require_permissions("providers:read")),
    db: AsyncSession = Depends(get_db_session),
) -> list[ProviderResponse]:
    res = await db.execute(select(AIProvider).order_by(AIProvider.category, AIProvider.priority))
    providers = list(res.scalars().all())
    out: list[ProviderResponse] = []
    for p in providers:
        sr = None
        if p.secret_reference_id:
            sr_res = await db.execute(select(SecretReference).where(SecretReference.id == p.secret_reference_id))
            sr = sr_res.scalar_one_or_none()
        out.append(serialize_provider(p, sr))
    return out


@router.post("", response_model=ProviderResponse, status_code=201)
async def create_provider(
    payload: ProviderCreateRequest,
    user: User = Depends(require_permissions("providers:write")),
    db: AsyncSession = Depends(get_db_session),
) -> ProviderResponse:
    existing = await db.execute(
        select(AIProvider).where(AIProvider.category == payload.category, AIProvider.slug == payload.slug)
    )
    if existing.scalar_one_or_none():
        raise AppError("provider_exists", "Provider with this category and slug already exists.", status_code=409)

    secret_ref: SecretReference | None = None
    if payload.secret_reference_uri:
        ref_name = payload.secret_reference_name or f"{payload.category}_{payload.slug}_key"
        sr_res = await db.execute(select(SecretReference).where(SecretReference.name == ref_name))
        secret_ref = sr_res.scalar_one_or_none()
        if secret_ref is None:
            secret_ref = SecretReference(
                name=ref_name,
                reference_uri=payload.secret_reference_uri,
                description=f"Secret reference for {payload.display_name}",
            )
            db.add(secret_ref)
            await db.flush()

    provider = AIProvider(
        slug=payload.slug,
        display_name=payload.display_name,
        category=payload.category,
        endpoint_url=payload.endpoint_url,
        secret_reference_id=secret_ref.id if secret_ref else None,
        priority=payload.priority,
        is_primary=payload.is_primary,
        is_fallback=payload.is_fallback,
        is_enabled=payload.is_enabled,
        concurrency_limit=payload.concurrency_limit,
        timeout_seconds=payload.timeout_seconds,
        config_json=payload.config_json,
    )
    db.add(provider)
    await db.flush()
    await write_provider_audit_log(
        db,
        actor_user_id=user.id,
        action="provider.create",
        resource_type="provider",
        resource_id=str(provider.id),
        details={"slug": provider.slug, "category": provider.category},
    )
    await db.commit()
    await db.refresh(provider)
    return serialize_provider(provider, secret_ref)


@router.get("/{provider_id}", response_model=ProviderResponse)
async def get_provider(
    provider_id: UUID,
    _user: User = Depends(require_permissions("providers:read")),
    db: AsyncSession = Depends(get_db_session),
) -> ProviderResponse:
    provider, secret_ref = await _get_provider_or_404(db, provider_id)
    return serialize_provider(provider, secret_ref)


@router.patch("/{provider_id}", response_model=ProviderResponse)
async def update_provider(
    provider_id: UUID,
    payload: ProviderUpdateRequest,
    user: User = Depends(require_permissions("providers:write")),
    db: AsyncSession = Depends(get_db_session),
) -> ProviderResponse:
    provider, secret_ref = await _get_provider_or_404(db, provider_id)
    if provider.row_version != payload.expected_version:
        raise AppError(
            "version_conflict",
            "Provider was modified concurrently. Refresh and retry with the latest row_version.",
            status_code=409,
            details={"current_version": provider.row_version, "expected_version": payload.expected_version},
        )

    for field_name in (
        "display_name",
        "endpoint_url",
        "priority",
        "is_primary",
        "is_fallback",
        "is_enabled",
        "concurrency_limit",
        "timeout_seconds",
        "config_json",
    ):
        value = getattr(payload, field_name)
        if value is not None:
            setattr(provider, field_name, value)

    if payload.secret_reference_uri:
        ref_name = payload.secret_reference_name or f"{provider.category}_{provider.slug}_key"
        sr_res = await db.execute(select(SecretReference).where(SecretReference.name == ref_name))
        secret_ref = sr_res.scalar_one_or_none()
        if secret_ref is None:
            secret_ref = SecretReference(name=ref_name, reference_uri=payload.secret_reference_uri)
            db.add(secret_ref)
            await db.flush()
        else:
            secret_ref.reference_uri = payload.secret_reference_uri
        provider.secret_reference_id = secret_ref.id

    provider.row_version += 1
    await write_provider_audit_log(
        db,
        actor_user_id=user.id,
        action="provider.update",
        resource_type="provider",
        resource_id=str(provider.id),
        details={"slug": provider.slug, "new_version": provider.row_version},
    )
    await db.commit()
    await db.refresh(provider)
    return serialize_provider(provider, secret_ref)


@router.delete("/{provider_id}", status_code=204)
async def delete_provider(
    provider_id: UUID,
    user: User = Depends(require_permissions("providers:write")),
    db: AsyncSession = Depends(get_db_session),
) -> Response:
    provider, _ = await _get_provider_or_404(db, provider_id)
    await write_provider_audit_log(
        db,
        actor_user_id=user.id,
        action="provider.delete",
        resource_type="provider",
        resource_id=str(provider.id),
        details={"slug": provider.slug, "category": provider.category},
    )
    await db.delete(provider)
    await db.commit()
    return Response(status_code=204)


@router.post("/{provider_id}/test", response_model=ProviderHealthResponse)
async def test_provider(
    provider_id: UUID,
    _user: User = Depends(require_permissions("providers:write")),
    db: AsyncSession = Depends(get_db_session),
) -> ProviderHealthResponse:
    provider, secret_ref = await _get_provider_or_404(db, provider_id)
    resolver = EnvSecretResolver()
    configured = False
    if secret_ref is not None:
        try:
            configured = bool(resolver.resolve(secret_ref.reference_uri))
        except ValueError:
            configured = False

    status = "healthy" if configured else "degraded"
    detail = "secret_reference_resolved" if configured else "secret_reference_missing_or_unset"
    snap = (
        health_tracker.record_success(provider.slug, latency_ms=0.0, detail=detail)
        if configured
        else health_tracker.record_failure(provider.slug, detail=detail)
    )
    await record_health_check_result(
        db, provider=provider, status=status, latency_ms=0.0, error_message=None if configured else detail
    )
    return ProviderHealthResponse(
        provider_id=provider.id,
        slug=provider.slug,
        category=provider.category,  # type: ignore[arg-type]
        status=status,
        latency_ms=snap.last_latency_ms,
        error_rate=snap.error_rate,
        consecutive_failures=snap.consecutive_failures,
        last_success_at=snap.last_success_at,
        last_failure_at=snap.last_failure_at,
        detail=detail,
    )


@router.get("/{provider_id}/health", response_model=ProviderHealthResponse)
async def get_provider_health(
    provider_id: UUID,
    _user: User = Depends(require_permissions("providers:read")),
    db: AsyncSession = Depends(get_db_session),
) -> ProviderHealthResponse:
    provider, _ = await _get_provider_or_404(db, provider_id)
    snap = health_tracker.get(provider.slug)
    return ProviderHealthResponse(
        provider_id=provider.id,
        slug=provider.slug,
        category=provider.category,  # type: ignore[arg-type]
        status=snap.status if snap.total_requests > 0 else provider.health_status,
        latency_ms=snap.last_latency_ms,
        error_rate=snap.error_rate,
        consecutive_failures=snap.consecutive_failures,
        last_success_at=snap.last_success_at,
        last_failure_at=snap.last_failure_at,
        detail=snap.last_detail,
    )


@router.get("/{provider_id}/models", response_model=list[ProviderModelResponse])
async def list_provider_models(
    provider_id: UUID,
    _user: User = Depends(require_permissions("providers:read")),
    db: AsyncSession = Depends(get_db_session),
) -> list[ProviderModelResponse]:
    await _get_provider_or_404(db, provider_id)
    res = await db.execute(select(ProviderModel).where(ProviderModel.provider_id == provider_id))
    return [
        ProviderModelResponse(
            id=m.id,
            provider_id=m.provider_id,
            model_identifier=m.model_identifier,
            supported_languages=m.supported_languages,
            supports_streaming=m.supports_streaming,
            supports_tool_calling=m.supports_tool_calling,
            max_tokens=m.max_tokens,
            is_active=m.is_active,
            created_at=m.created_at,
            updated_at=m.updated_at,
        )
        for m in res.scalars().all()
    ]


@router.post("/{provider_id}/models", response_model=ProviderModelResponse, status_code=201)
async def create_provider_model(
    provider_id: UUID,
    payload: ProviderModelCreateRequest,
    user: User = Depends(require_permissions("providers:write")),
    db: AsyncSession = Depends(get_db_session),
) -> ProviderModelResponse:
    await _get_provider_or_404(db, provider_id)
    model = ProviderModel(
        provider_id=provider_id,
        model_identifier=payload.model_identifier,
        supported_languages=payload.supported_languages,
        supports_streaming=payload.supports_streaming,
        supports_tool_calling=payload.supports_tool_calling,
        max_tokens=payload.max_tokens,
        is_active=payload.is_active,
    )
    db.add(model)
    await db.flush()
    await write_provider_audit_log(
        db,
        actor_user_id=user.id,
        action="provider.model.create",
        resource_type="provider_model",
        resource_id=str(model.id),
        details={"provider_id": str(provider_id), "model_identifier": model.model_identifier},
    )
    await db.commit()
    await db.refresh(model)
    return ProviderModelResponse(
        id=model.id,
        provider_id=model.provider_id,
        model_identifier=model.model_identifier,
        supported_languages=model.supported_languages,
        supports_streaming=model.supports_streaming,
        supports_tool_calling=model.supports_tool_calling,
        max_tokens=model.max_tokens,
        is_active=model.is_active,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


@router.patch("/{provider_id}/models/{model_id}", response_model=ProviderModelResponse)
async def update_provider_model(
    provider_id: UUID,
    model_id: UUID,
    payload: ProviderModelUpdateRequest,
    user: User = Depends(require_permissions("providers:write")),
    db: AsyncSession = Depends(get_db_session),
) -> ProviderModelResponse:
    await _get_provider_or_404(db, provider_id)
    res = await db.execute(
        select(ProviderModel).where(ProviderModel.id == model_id, ProviderModel.provider_id == provider_id)
    )
    model = res.scalar_one_or_none()
    if model is None:
        raise AppError("model_not_found", "Provider model not found.", status_code=404)

    for field_name in ("supported_languages", "supports_streaming", "supports_tool_calling", "max_tokens", "is_active"):
        val = getattr(payload, field_name)
        if val is not None:
            setattr(model, field_name, val)

    await write_provider_audit_log(
        db,
        actor_user_id=user.id,
        action="provider.model.update",
        resource_type="provider_model",
        resource_id=str(model.id),
        details={"provider_id": str(provider_id), "is_active": model.is_active},
    )
    await db.commit()
    await db.refresh(model)
    return ProviderModelResponse(
        id=model.id,
        provider_id=model.provider_id,
        model_identifier=model.model_identifier,
        supported_languages=model.supported_languages,
        supports_streaming=model.supports_streaming,
        supports_tool_calling=model.supports_tool_calling,
        max_tokens=model.max_tokens,
        is_active=model.is_active,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )
