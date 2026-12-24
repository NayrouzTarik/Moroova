from dataclasses import dataclass

from app.modules.providers.base import BaseProviderAdapter, ProviderCategory
from app.modules.providers.capabilities import ProviderCapabilities


@dataclass
class RegisteredProvider:
    adapter: BaseProviderAdapter
    capabilities: ProviderCapabilities
    priority: int = 100
    is_primary: bool = False
    is_fallback: bool = False
    is_enabled: bool = True


class ProviderRegistry:
    """Central dynamic registry for STT, TTS, and LLM providers.

    Business logic resolves providers through this registry, never importing
    provider-specific SDKs directly.
    """

    def __init__(self) -> None:
        self._entries: dict[ProviderCategory, dict[str, RegisteredProvider]] = {
            ProviderCategory.STT: {},
            ProviderCategory.TTS: {},
            ProviderCategory.LLM: {},
        }
        self.active_version: int = 1

    def register(
        self,
        adapter: BaseProviderAdapter,
        capabilities: ProviderCapabilities,
        *,
        priority: int = 100,
        is_primary: bool = False,
        is_fallback: bool = False,
        is_enabled: bool = True,
    ) -> None:
        self._entries[adapter.category][adapter.slug] = RegisteredProvider(
            adapter=adapter,
            capabilities=capabilities,
            priority=priority,
            is_primary=is_primary,
            is_fallback=is_fallback,
            is_enabled=is_enabled,
        )

    def resolve(
        self,
        category: ProviderCategory,
        *,
        language: str | None = None,
        require_streaming: bool = False,
        require_tool_calling: bool = False,
    ) -> RegisteredProvider | None:
        candidates = [
            entry
            for entry in self._entries[category].values()
            if entry.is_enabled
            and (not language or not entry.capabilities.supported_languages or language in entry.capabilities.supported_languages)
            and (not require_streaming or entry.capabilities.supports_streaming)
            and (not require_tool_calling or entry.capabilities.supports_tool_calling)
        ]
        if not candidates:
            return None
        candidates.sort(key=lambda e: (not e.is_primary, not e.is_fallback, e.priority))
        return candidates[0]

    def list_by_category(self, category: ProviderCategory) -> list[RegisteredProvider]:
        return sorted(self._entries[category].values(), key=lambda e: (not e.is_primary, e.priority))


provider_registry = ProviderRegistry()
