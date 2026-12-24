from app.core.config import Settings, get_settings
from app.infrastructure.storage.base import StorageBackend
from app.infrastructure.storage.local import LocalStorageBackend
from app.infrastructure.storage.r2 import R2StorageBackend


def create_storage_backend(settings: Settings | None = None) -> StorageBackend:
    cfg = settings or get_settings()
    if cfg.storage_backend == "r2":
        return R2StorageBackend(
            endpoint_url=cfg.r2_endpoint_url,
            access_key_id=cfg.r2_access_key_id,
            secret_access_key=cfg.r2_secret_access_key,
            region=cfg.r2_region,
            public_base_url=cfg.r2_public_base_url,
        )
    return LocalStorageBackend(cfg.storage_local_path)
