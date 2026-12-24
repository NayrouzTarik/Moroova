from pathlib import Path

from app.infrastructure.storage.base import StorageBackend, StoredObject


class LocalStorageBackend(StorageBackend):
    """Filesystem storage adapter for local development & automated tests."""

    def __init__(self, base_path: str) -> None:
        self.base_path = Path(base_path).resolve()
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _resolve_safe(self, bucket: str, key: str) -> Path:
        target = (self.base_path / bucket / key).resolve()
        if not str(target).startswith(str(self.base_path)):
            raise ValueError("Invalid object key path traversal detected.")
        return target

    def put_object(
        self,
        *,
        bucket: str,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
    ) -> StoredObject:
        target = self._resolve_safe(bucket, key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return StoredObject(
            bucket=bucket,
            key=key,
            content_type=content_type,
            size_bytes=len(data),
            url=str(target),
        )

    def get_presigned_url(
        self,
        *,
        bucket: str,
        key: str,
        expires_in_seconds: int = 900,
    ) -> str:
        _ = expires_in_seconds
        target = self._resolve_safe(bucket, key)
        return f"file://{target}"

    def delete_object(self, *, bucket: str, key: str) -> None:
        target = self._resolve_safe(bucket, key)
        if target.exists():
            target.unlink()

    def health_check(self) -> tuple[bool, str]:
        return self.base_path.exists(), f"local:{self.base_path}"
