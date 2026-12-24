import base64
import time

import httpx

from app.modules.providers._http import map_httpx_exception, raise_for_provider_status
from app.modules.providers.base import ProviderHealthResult
from app.modules.providers.exceptions import ProviderAuthError
from app.modules.providers.tts.base import TTSAdapter, TTSRequest, TTSResult


class GoogleTTSAdapter(TTSAdapter):
    """Google Cloud Text-to-Speech v1 REST adapter."""

    slug = "google"
    DEFAULT_MODEL = "standard"

    def __init__(
        self,
        *,
        api_key: str | None,
        endpoint_url: str = "https://texttospeech.googleapis.com/v1/text:synthesize",
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._endpoint_url = endpoint_url
        self._client = client

    def _require_key(self) -> str:
        if not self._api_key:
            raise ProviderAuthError("Google TTS API key is not configured.", provider_slug=self.slug)
        return self._api_key

    async def synthesize(self, request: TTSRequest) -> TTSResult:
        api_key = self._require_key()
        payload = {
            "input": {"text": request.text},
            "voice": {"languageCode": request.language or "en-US", "name": request.voice_id or ""},
            "audioConfig": {
                "audioEncoding": "MP3" if request.audio_format == "mp3" else "LINEAR16",
                "speakingRate": request.speaking_rate,
                "sampleRateHertz": request.sample_rate_hz,
            },
        }
        try:
            if self._client is not None:
                resp = await self._client.post(
                    self._endpoint_url, params={"key": api_key}, json=payload, timeout=request.timeout_seconds
                )
            else:
                async with httpx.AsyncClient() as client:
                    resp = await client.post(
                        self._endpoint_url, params={"key": api_key}, json=payload, timeout=request.timeout_seconds
                    )
        except httpx.HTTPError as exc:
            raise map_httpx_exception(exc, provider_slug=self.slug) from exc

        raise_for_provider_status(resp, provider_slug=self.slug)
        audio_b64 = resp.json().get("audioContent", "")
        return TTSResult(
            audio_bytes=base64.b64decode(audio_b64),
            content_type="audio/mpeg" if request.audio_format == "mp3" else "audio/wav",
            sample_rate_hz=request.sample_rate_hz,
            provider_slug=self.slug,
            model=request.model or self.DEFAULT_MODEL,
            voice_id=request.voice_id or "",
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
