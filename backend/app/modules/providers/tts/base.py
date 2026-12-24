from abc import abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass

from app.modules.providers.base import BaseProviderAdapter, ProviderCategory


@dataclass(frozen=True)
class TTSRequest:
    text: str
    voice_id: str | None = None
    language: str | None = None
    model: str | None = None
    audio_format: str = "mp3"
    sample_rate_hz: int = 24000
    speaking_rate: float = 1.0
    timeout_seconds: float = 30.0


@dataclass(frozen=True)
class TTSResult:
    audio_bytes: bytes
    content_type: str
    sample_rate_hz: int | None = None
    provider_slug: str = ""
    model: str = ""
    voice_id: str = ""


class TTSAdapter(BaseProviderAdapter):
    """Common Text-to-Speech interface."""

    category: ProviderCategory = ProviderCategory.TTS

    @abstractmethod
    async def synthesize(self, request: TTSRequest) -> TTSResult:
        raise NotImplementedError

    async def stream_synthesize(self, request: TTSRequest) -> AsyncIterator[bytes]:
        result = await self.synthesize(request)
        yield result.audio_bytes
