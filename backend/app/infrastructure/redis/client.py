from redis.asyncio import Redis

from app.core.config import get_settings

_redis_client: Redis | None = None


def get_redis_client() -> Redis:
    global _redis_client
    if _redis_client is None:
        settings = get_settings()
        _redis_client = Redis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis_client


async def check_redis_health() -> tuple[bool, str]:
    try:
        client = get_redis_client()
        await client.ping()
        return True, "redis:ok"
    except Exception as exc:  # pragma: no cover - runtime connectivity check
        return False, f"redis:error:{exc.__class__.__name__}"


async def close_redis_client() -> None:
    global _redis_client
    if _redis_client is not None:
        await _redis_client.aclose()
        _redis_client = None
