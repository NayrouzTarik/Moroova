from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field

ProviderCategoryLiteral = Literal["stt", "tts", "llm"]


class CredentialStatus(BaseModel):
    reference_name: str | None = None
    configured: bool = False
    masked_hint: str | None = None


class ProviderCreateRequest(BaseModel):
    slug: str = Field(min_length=2, max_length=64, pattern=r"^[a-z0-9_-]+$")
    display_name: str = Field(min_length=2, max_length=120)
    category: ProviderCategoryLiteral
    endpoint_url: str | None = Field(default=None, max_length=512)
    secret_reference_uri: str | None = Field(default=None, max_length=255)
    secret_reference_name: str | None = Field(default=None, max_length=120)
    priority: int = Field(default=100, ge=1, le=10000)
    is_primary: bool = False
    is_fallback: bool = False
    is_enabled: bool = False
    concurrency_limit: int = Field(default=10, ge=1, le=1000)
    timeout_seconds: int = Field(default=30, ge=1, le=300)
    config_json: dict[str, Any] = Field(default_factory=dict)


class ProviderUpdateRequest(BaseModel):
    expected_version: int = Field(ge=1)
    display_name: str | None = Field(default=None, min_length=2, max_length=120)
    endpoint_url: str | None = Field(default=None, max_length=512)
    secret_reference_uri: str | None = Field(default=None, max_length=255)
    secret_reference_name: str | None = Field(default=None, max_length=120)
    priority: int | None = Field(default=None, ge=1, le=10000)
    is_primary: bool | None = None
    is_fallback: bool | None = None
    is_enabled: bool | None = None
    concurrency_limit: int | None = Field(default=None, ge=1, le=1000)
    timeout_seconds: int | None = Field(default=None, ge=1, le=300)
    config_json: dict[str, Any] | None = None


class ProviderModelCreateRequest(BaseModel):
    model_identifier: str = Field(min_length=1, max_length=120)
    supported_languages: list[str] = Field(default_factory=list)
    supports_streaming: bool = False
    supports_tool_calling: bool = False
    supports_structured_output: bool = False
    max_tokens: int | None = Field(default=None, ge=1)
    is_active: bool = False


class ProviderModelUpdateRequest(BaseModel):
    supported_languages: list[str] | None = None
    supports_streaming: bool | None = None
    supports_tool_calling: bool | None = None
    supports_structured_output: bool | None = None
    max_tokens: int | None = Field(default=None, ge=1)
    is_active: bool | None = None


class ProviderModelResponse(BaseModel):
    id: UUID
    provider_id: UUID
    model_identifier: str
    supported_languages: list[str]
    supports_streaming: bool
    supports_tool_calling: bool
    max_tokens: int | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ProviderResponse(BaseModel):
    id: UUID
    slug: str
    display_name: str
    category: ProviderCategoryLiteral
    endpoint_url: str | None
    priority: int
    is_primary: bool
    is_fallback: bool
    is_enabled: bool
    concurrency_limit: int
    timeout_seconds: int
    health_status: str
    row_version: int
    credentials: CredentialStatus
    config_json: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class ProviderHealthResponse(BaseModel):
    provider_id: UUID
    slug: str
    category: ProviderCategoryLiteral
    status: str
    latency_ms: float | None = None
    error_rate: float = 0.0
    consecutive_failures: int = 0
    last_success_at: datetime | None = None
    last_failure_at: datetime | None = None
    detail: str = ""


class ConfigVersionCreateRequest(BaseModel):
    notes: str | None = Field(default=None, max_length=1000)
    activate_immediately: bool = False


class ConfigVersionResponse(BaseModel):
    id: UUID
    version_number: int
    is_active: bool
    notes: str | None
    snapshot: dict[str, Any]
    created_by_user_id: UUID | None
    created_at: datetime
