from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum


class ProviderCategory(StrEnum):
    STT = "stt"
    TTS = "tts"
    LLM = "llm"


@dataclass(frozen=True)
class ProviderHealthResult:
    provider_slug: str
    category: ProviderCategory
    healthy: bool
    latency_ms: float | None = None
    detail: str = ""


class BaseProviderAdapter(ABC):
    """Common interface for replaceable AI providers (STT, TTS, LLM)."""

    category: ProviderCategory
    slug: str

    @abstractmethod
    async def health_check(self) -> ProviderHealthResult:
        raise NotImplementedError
