import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import TypeVar

from app.modules.providers.exceptions import (
    ProviderCircuitOpenError,
    ProviderError,
    ProviderTimeoutError,
)

T = TypeVar("T")


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 3
    base_delay_seconds: float = 0.25
    max_delay_seconds: float = 4.0
    backoff_multiplier: float = 2.0

    def delay_for_attempt(self, attempt: int) -> float:
        return min(
            self.max_delay_seconds,
            self.base_delay_seconds * (self.backoff_multiplier ** max(attempt - 1, 0)),
        )


@dataclass
class CircuitBreaker:
    """Simple async-safe circuit breaker per provider."""

    failure_threshold: int = 5
    recovery_timeout_seconds: float = 30.0
    _consecutive_failures: int = field(default=0, init=False)
    _opened_at: float | None = field(default=None, init=False)

    @property
    def is_open(self) -> bool:
        if self._opened_at is None:
            return False
        if (time.monotonic() - self._opened_at) >= self.recovery_timeout_seconds:
            return False  # half-open probe allowed
        return True

    def record_success(self) -> None:
        self._consecutive_failures = 0
        self._opened_at = None

    def record_failure(self) -> None:
        self._consecutive_failures += 1
        if self._consecutive_failures >= self.failure_threshold:
            self._opened_at = time.monotonic()

    def ensure_closed(self, provider_slug: str) -> None:
        if self.is_open:
            raise ProviderCircuitOpenError(
                f"Circuit breaker is open for provider '{provider_slug}'.",
                provider_slug=provider_slug,
            )


class ConcurrencyGuard:
    """Bounds simultaneous requests to a given provider."""

    def __init__(self, limit: int = 10) -> None:
        self.limit = max(1, limit)
        self._semaphore = asyncio.Semaphore(self.limit)

    async def __aenter__(self) -> "ConcurrencyGuard":
        await self._semaphore.acquire()
        return self

    async def __aexit__(self, *_args: object) -> None:
        self._semaphore.release()


async def execute_with_reliability(
    fn: Callable[[], Awaitable[T]],
    *,
    provider_slug: str,
    timeout_seconds: float = 30.0,
    retry_policy: RetryPolicy | None = None,
    circuit_breaker: CircuitBreaker | None = None,
    concurrency_guard: ConcurrencyGuard | None = None,
    idempotent: bool = True,
) -> T:
    policy = retry_policy or RetryPolicy(max_attempts=1)
    max_attempts = policy.max_attempts if idempotent else 1

    last_error: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        if circuit_breaker:
            circuit_breaker.ensure_closed(provider_slug)
        try:
            if concurrency_guard:
                async with concurrency_guard:
                    result = await asyncio.wait_for(fn(), timeout=timeout_seconds)
            else:
                result = await asyncio.wait_for(fn(), timeout=timeout_seconds)
            if circuit_breaker:
                circuit_breaker.record_success()
            return result
        except asyncio.TimeoutError as exc:
            last_error = ProviderTimeoutError(
                f"Provider '{provider_slug}' timed out after {timeout_seconds}s.",
                provider_slug=provider_slug,
            )
            if circuit_breaker:
                circuit_breaker.record_failure()
        except ProviderError as exc:
            last_error = exc
            if circuit_breaker and exc.retryable:
                circuit_breaker.record_failure()
            if not exc.retryable:
                raise
        if attempt < max_attempts:
            await asyncio.sleep(policy.delay_for_attempt(attempt))

    assert last_error is not None
    raise last_error


async def execute_with_fallback(
    candidates: list[tuple[str, Callable[[], Awaitable[T]]]],
    *,
    timeout_seconds: float = 30.0,
    retry_policy: RetryPolicy | None = None,
    breakers: dict[str, CircuitBreaker] | None = None,
) -> tuple[str, T]:
    """Execute against ordered (slug, coro_factory) candidates, returning (used_slug, result)."""
    if not candidates:
        raise ProviderError("No provider candidates available for fallback execution.")

    last_error: Exception | None = None
    for slug, factory in candidates:
        breaker = breakers.get(slug) if breakers else None
        try:
            result = await execute_with_reliability(
                factory,
                provider_slug=slug,
                timeout_seconds=timeout_seconds,
                retry_policy=retry_policy,
                circuit_breaker=breaker,
            )
            return slug, result
        except ProviderError as exc:
            last_error = exc
            continue

    assert last_error is not None
    raise last_error
