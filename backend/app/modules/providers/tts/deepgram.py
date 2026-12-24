import time

import httpx

from app.modules.providers._http import map_httpx_exception, raise_for_provider_status
from app.modules.providers.base import ProviderHealthResult
from app.modules.providers.exceptions import ProviderAuthError
from app.modules.providers.tts.base import TTSAdapter, TTSRequest, TTSResult


class DeepgramTTSAdapter(TTSAdapter):
    """Deepgram Aura REST TTS adapter."""

    slug = "deepgram"
    DEFAULT_MODEL = "aura-asteria-en"

    def __init__(
        self,
        *,
        api_key: str | None,
        endpoint_url: str = "https://api.deepgram.com/v1/speak",
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._endpoint_url = endpoint_url
        self._client = client

    def _require_key(self) -> str:
        if not self._api_key:
            raise ProviderAuthError("Deepgram API key is not configured.", provider_slug=self.slug)
        return self._api_key

    async def synthesize(self, request: TTSRequest) -> TTSResult:
        api_key = self._require_key()
        model = request.model or request.voice_id or self.DEFAULT_MODEL
        headers = {"Authorization": f"Token {api_key}"}
        params = {"model": model}
        payload = {"text": request.text}
        try:
            if self._client is not None:
                resp = await self._client.post(
                    self._endpoint_url, params=params, headers=headers, json=payload, timeout=request.timeout_seconds
                )
            else:
                async with httpx.AsyncClient() as client:
                    resp = await client.post(
                        self._endpoint_url, params=params, headers=headers, json=payload, timeout=request.timeout_seconds
                    )
        except httpx.HTTPError as exc:
            raise map_httpx_exception(exc, provider_slug=self.slug) from exc

        raise_for_provider_status(resp, provider_slug=self.slug)
        return TTSResult(
            audio_bytes=resp.content,
            content_type=resp.headers.get("content-type", "audio/mpeg"),
            sample_rate_hz=request.sample_rate_hz,
            provider_slug=self.slug,
            model=model,
            voice_id=model,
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
