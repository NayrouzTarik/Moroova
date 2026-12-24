from functools import lru_cache
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "MOROOVA"
    app_version: str = "0.1.0"
    app_env: Literal["development", "staging", "production", "test"] = "development"
    app_debug: bool = False
    api_v1_prefix: str = "/api/v1"

    # Security
    secret_key: str = "dev-insecure-secret-key-change-in-production-32bytes"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 14

    # CORS
    cors_origins: str = "http://localhost:3000,http://localhost:3001"

    # Database
    database_url: str = "postgresql+asyncpg://moroova:moroova_dev_password@localhost:5432/moroova"
    database_url_sync: str = "postgresql+psycopg://moroova:moroova_dev_password@localhost:5432/moroova"
    db_pool_size: int = 10
    db_max_overflow: int = 20

    # Redis & Celery
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # Storage (Cloudflare R2 or local)
    storage_backend: Literal["local", "r2"] = "local"
    storage_local_path: str = ".local-storage"
    r2_endpoint_url: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_public_bucket: str = "moroova-dev-public"
    r2_private_bucket: str = "moroova-dev-private"
    r2_region: str = "auto"
    r2_public_base_url: str = ""

    # Observability
    log_level: str = "INFO"
    log_json: bool = False
    otel_exporter_otlp_endpoint: str = ""

    # Voice Gateway (Phase 5)
    voice_gateway_url: str = "http://localhost:8090"
    voice_gateway_internal_token: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @field_validator("secret_key")
    @classmethod
    def validate_secret_key(cls, value: str) -> str:
        if len(value) < 16:
            raise ValueError("SECRET_KEY must be at least 16 characters long.")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
