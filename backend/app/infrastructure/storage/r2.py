import boto3
from botocore.client import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.infrastructure.storage.base import StorageBackend, StoredObject


class R2StorageBackend(StorageBackend):
    """Cloudflare R2 (S3-compatible) storage adapter."""

    def __init__(
        self,
        *,
        endpoint_url: str,
        access_key_id: str,
        secret_access_key: str,
        region: str = "auto",
        public_base_url: str = "",
    ) -> None:
        self.public_base_url = public_base_url.rstrip("/")
        self.client = boto3.client(
            "s3",
            endpoint_url=endpoint_url or None,
            aws_access_key_id=access_key_id,
            aws_secret_access_key=secret_access_key,
            region_name=region,
            config=Config(signature_version="s3v4"),
        )

    def put_object(
        self,
        *,
        bucket: str,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
    ) -> StoredObject:
        self.client.put_object(
            Bucket=bucket,
            Key=key,
            Body=data,
            ContentType=content_type,
        )
        url = f"{self.public_base_url}/{key}" if self.public_base_url else None
        return StoredObject(
            bucket=bucket,
            key=key,
            content_type=content_type,
            size_bytes=len(data),
            url=url,
        )

    def get_presigned_url(
        self,
        *,
        bucket: str,
        key: str,
        expires_in_seconds: int = 900,
    ) -> str:
        return self.client.generate_presigned_url(
            "get_object",
            Params={"Bucket": bucket, "Key": key},
            ExpiresIn=expires_in_seconds,
        )

    def delete_object(self, *, bucket: str, key: str) -> None:
        self.client.delete_object(Bucket=bucket, Key=key)

    def health_check(self) -> tuple[bool, str]:
        try:
            self.client.list_buckets()
            return True, "r2:connected"
        except (BotoCoreError, ClientError) as exc:
            return False, f"r2:error:{exc.__class__.__name__}"
