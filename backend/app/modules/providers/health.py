from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass
class ProviderHealthSnapshot:
    slug: str
    total_requests: int = 0
    failed_requests: int = 0
    consecutive_failures: int = 0
    last_latency_ms: float | None = None
    last_success_at: datetime | None = None
    last_failure_at: datetime | None = None
    last_detail: str = ""

    @property
    def error_rate(self) -> float:
        if self.total_requests == 0:
            return 0.0
        return round(self.failed_requests / self.total_requests, 4)

    @property
    def status(self) -> str:
        if self.total_requests == 0:
            return "unknown"
        if self.consecutive_failures >= 5:
            return "unhealthy"
        if self.consecutive_failures >= 1:
            return "degraded"
        return "healthy"


class ProviderHealthTracker:
    """In-memory rolling health metrics tracker keyed by provider slug."""

    def __init__(self) -> None:
        self._snapshots: dict[str, ProviderHealthSnapshot] = {}

    def _get(self, slug: str) -> ProviderHealthSnapshot:
        if slug not in self._snapshots:
            self._snapshots[slug] = ProviderHealthSnapshot(slug=slug)
        return self._snapshots[slug]

    def record_success(self, slug: str, *, latency_ms: float | None = None, detail: str = "ok") -> ProviderHealthSnapshot:
        snap = self._get(slug)
        snap.total_requests += 1
        snap.consecutive_failures = 0
        snap.last_latency_ms = latency_ms
        snap.last_success_at = datetime.now(timezone.utc)
        snap.last_detail = detail
        return snap

    def record_failure(self, slug: str, *, detail: str = "error") -> ProviderHealthSnapshot:
        snap = self._get(slug)
        snap.total_requests += 1
        snap.failed_requests += 1
        snap.consecutive_failures += 1
        snap.last_failure_at = datetime.now(timezone.utc)
        snap.last_detail = detail
        return snap

    def get(self, slug: str) -> ProviderHealthSnapshot:
        return self._get(slug)


health_tracker = ProviderHealthTracker()
