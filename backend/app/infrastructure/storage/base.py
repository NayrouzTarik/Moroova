from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class StoredObject:
    bucket: str
    key: str
    content_type: str
    size_bytes: int
    url: str | None = None


class StorageBackend(ABC):
    """Replaceable object-storage interface (Cloudflare R2, S3, or local disk)."""

    @abstractmethod
    def put_object(
        self,
        *,
        bucket: str,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
    ) -> StoredObject:
        raise NotImplementedError

    @abstractmethod
    def get_presigned_url(
        self,
        *,
        bucket: str,
        key: str,
        expires_in_seconds: int = 900,
    ) -> str:
        raise NotImplementedError

    @abstractmethod
    def delete_object(self, *, bucket: str, key: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def health_check(self) -> tuple[bool, str]:
        raise NotImplementedError
