import base64
import time

import httpx

from app.modules.providers._http import map_httpx_exception, raise_for_provider_status
from app.modules.providers.base import ProviderHealthResult
from app.modules.providers.exceptions import ProviderAuthError
from app.modules.providers.stt.base import STTAdapter, STTRequest, STTResult


class GoogleSTTAdapter(STTAdapter):
    """Google Cloud Speech-to-Text v1 REST adapter."""

    slug = "google"
    DEFAULT_MODEL = "default"

    def __init__(
        self,
        *,
        api_key: str | None,
        endpoint_url: str = "https://speech.googleapis.com/v1/speech:recognize",
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._endpoint_url = endpoint_url
        self._client = client

    def _require_key(self) -> str:
        if not self._api_key:
            raise ProviderAuthError("Google STT API key is not configured.", provider_slug=self.slug)
        return self._api_key

    async def transcribe(self, request: STTRequest) -> STTResult:
        api_key = self._require_key()
        payload = {
            "config": {
                "languageCode": request.language or "en-US",
                "enableAutomaticPunctuation": True,
                "enableWordTimeOffsets": request.timestamps,
            },
            "audio": {"content": base64.b64encode(request.audio_bytes).decode("ascii")},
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
        results = resp.json().get("results") or []
        transcript_parts = []
        confidence = None
        if results:
            alt = (results[0].get("alternatives") or [{}])[0]
            transcript_parts.append(alt.get("transcript", ""))
            confidence = alt.get("confidence")

        return STTResult(
            text=" ".join(p for p in transcript_parts if p),
            language=request.language,
            confidence=confidence,
            provider_slug=self.slug,
            model=request.model or self.DEFAULT_MODEL,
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
