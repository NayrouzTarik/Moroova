from abc import abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass, field

from app.modules.providers.base import BaseProviderAdapter, ProviderCategory


@dataclass(frozen=True)
class STTWordTimestamp:
    word: str
    start_seconds: float
    end_seconds: float
    confidence: float | None = None


@dataclass(frozen=True)
class STTRequest:
    audio_bytes: bytes
    content_type: str = "audio/wav"
    language: str | None = None
    model: str | None = None
    timestamps: bool = False
    timeout_seconds: float = 30.0


@dataclass(frozen=True)
class STTResult:
    text: str
    language: str | None = None
    confidence: float | None = None
    timestamps: list[STTWordTimestamp] = field(default_factory=list)
    provider_slug: str = ""
    model: str = ""


@dataclass(frozen=True)
class STTChunk:
    text: str
    is_final: bool
    confidence: float | None = None


class STTAdapter(BaseProviderAdapter):
    """Common Speech-to-Text interface."""

    category: ProviderCategory = ProviderCategory.STT

    @abstractmethod
    async def transcribe(self, request: STTRequest) -> STTResult:
        raise NotImplementedError

    async def stream_transcribe(
        self, audio_stream: AsyncIterator[bytes], *, language: str | None = None, model: str | None = None
    ) -> AsyncIterator[STTChunk]:
        raise NotImplementedError("Streaming transcription is not implemented for this adapter.")
        yield  # pragma: no cover
