import time

import httpx

from app.modules.providers._http import map_httpx_exception, raise_for_provider_status
from app.modules.providers.base import ProviderHealthResult
from app.modules.providers.exceptions import ProviderAuthError
from app.modules.providers.tts.base import TTSAdapter, TTSRequest, TTSResult


class ElevenLabsTTSAdapter(TTSAdapter):
    """ElevenLabs REST TTS adapter."""

    slug = "elevenlabs"
    DEFAULT_MODEL = "eleven_multilingual_v2"

    def __init__(
        self,
        *,
        api_key: str | None,
        base_url: str = "https://api.elevenlabs.io/v1",
        default_voice_id: str = "21m00Tcm4TlvDq8ikWAM",
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._default_voice_id = default_voice_id
        self._client = client

    def _require_key(self) -> str:
        if not self._api_key:
            raise ProviderAuthError("ElevenLabs API key is not configured.", provider_slug=self.slug)
        return self._api_key

    async def synthesize(self, request: TTSRequest) -> TTSResult:
        api_key = self._require_key()
        voice_id = request.voice_id or self._default_voice_id
        model = request.model or self.DEFAULT_MODEL
        url = f"{self._base_url}/text-to-speech/{voice_id}"
        headers = {"xi-api-key": api_key, "Accept": "audio/mpeg"}
        payload = {"text": request.text, "model_id": model}
        try:
            if self._client is not None:
                resp = await self._client.post(url, headers=headers, json=payload, timeout=request.timeout_seconds)
            else:
                async with httpx.AsyncClient() as client:
                    resp = await client.post(url, headers=headers, json=payload, timeout=request.timeout_seconds)
        except httpx.HTTPError as exc:
            raise map_httpx_exception(exc, provider_slug=self.slug) from exc

        raise_for_provider_status(resp, provider_slug=self.slug)
        return TTSResult(
            audio_bytes=resp.content,
            content_type=resp.headers.get("content-type", "audio/mpeg"),
            sample_rate_hz=request.sample_rate_hz,
            provider_slug=self.slug,
            model=model,
            voice_id=voice_id,
        )

    async def health_check(self) -> ProviderHealthResult:
        if not self._api_key:
            return ProviderHealthResult(self.slug, self.category, False, detail="missing_credentials")
        started = time.perf_counter()
        return ProviderHealthResult(
            self.slug, self.category, True,
            latency_ms=round((time.perf_counter() - started) * 1000, 2),
            detail="credentials_present",
        )
