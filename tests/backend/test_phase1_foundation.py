import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[2] / "backend"
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.infrastructure.secrets.resolver import EnvSecretResolver  # noqa: E402
from app.infrastructure.storage.local import LocalStorageBackend  # noqa: E402
from app.modules.bookings.state_machine import (  # noqa: E402
    BookingStatus,
    InvalidBookingTransitionError,
    assert_valid_transition,
)
from app.modules.providers.base import (  # noqa: E402
    BaseProviderAdapter,
    ProviderCategory,
    ProviderHealthResult,
)
from app.modules.providers.capabilities import ProviderCapabilities  # noqa: E402
from app.modules.providers.registry import ProviderRegistry  # noqa: E402


class _DummyLLM(BaseProviderAdapter):
    category = ProviderCategory.LLM

    def __init__(self, slug: str) -> None:
        self.slug = slug

    async def health_check(self) -> ProviderHealthResult:
        return ProviderHealthResult(
            provider_slug=self.slug,
            category=self.category,
            healthy=True,
            detail="ok",
        )


def test_booking_state_machine_allows_valid_flow() -> None:
    assert_valid_transition(BookingStatus.SEARCHED, BookingStatus.AVAILABILITY_VERIFIED)
    assert_valid_transition(BookingStatus.AVAILABILITY_VERIFIED, BookingStatus.CUSTOMER_APPROVED)
    assert_valid_transition(BookingStatus.CUSTOMER_APPROVED, BookingStatus.BOOKING_PENDING)
    assert_valid_transition(BookingStatus.BOOKING_PENDING, BookingStatus.CONFIRMED)


def test_booking_state_machine_blocks_direct_llm_confirm() -> None:
    with pytest.raises(InvalidBookingTransitionError):
        assert_valid_transition(BookingStatus.SEARCHED, BookingStatus.CONFIRMED)


def test_provider_registry_resolves_primary_and_fallback() -> None:
    registry = ProviderRegistry()
    registry.register(
        _DummyLLM("groq"),
        ProviderCapabilities(supports_streaming=True, supports_tool_calling=True, supported_languages=("en", "fr")),
        priority=20,
        is_fallback=True,
    )
    registry.register(
        _DummyLLM("google"),
        ProviderCapabilities(supports_streaming=True, supports_tool_calling=True, supported_languages=("en", "fr", "ar")),
        priority=10,
        is_primary=True,
    )

    resolved_en = registry.resolve(ProviderCategory.LLM, language="en", require_streaming=True)
    assert resolved_en is not None
    assert resolved_en.adapter.slug == "google"

    resolved_ar = registry.resolve(ProviderCategory.LLM, language="ar", require_tool_calling=True)
    assert resolved_ar is not None
    assert resolved_ar.adapter.slug == "google"


def test_local_storage_put_url_delete_and_traversal_block() -> None:
    with TemporaryDirectory() as tmp:
        storage = LocalStorageBackend(tmp)
        stored = storage.put_object(
            bucket="moroova-dev-private",
            key="itineraries/test/hello.txt",
            data=b"salaam",
            content_type="text/plain",
        )
        assert stored.size_bytes == 6
        assert storage.get_presigned_url(bucket="moroova-dev-private", key="itineraries/test/hello.txt").startswith("file://")
        storage.delete_object(bucket="moroova-dev-private", key="itineraries/test/hello.txt")

        with pytest.raises(ValueError):
            storage.put_object(bucket="moroova-dev-private", key="../../escape.txt", data=b"nope")


def test_env_secret_resolver(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MOROOVA_TEST_KEY", "super-secret")
    resolver = EnvSecretResolver()
    assert resolver.resolve("env://MOROOVA_TEST_KEY") == "super-secret"
    with pytest.raises(ValueError):
        resolver.resolve("plaintext://bad")
