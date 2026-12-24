import time

import httpx

from app.modules.providers._http import map_httpx_exception, raise_for_provider_status
from app.modules.providers.base import ProviderHealthResult
from app.modules.providers.exceptions import ProviderAuthError
from app.modules.providers.stt.base import STTAdapter, STTRequest, STTResult, STTWordTimestamp


class DeepgramSTTAdapter(STTAdapter):
    """Deepgram REST STT adapter (batch/pre-recorded; live WS streaming added in Phase 5)."""

    slug = "deepgram"
    DEFAULT_MODEL = "nova-2"

    def __init__(
        self,
        *,
        api_key: str | None,
        endpoint_url: str = "https://api.deepgram.com/v1/listen",
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._endpoint_url = endpoint_url.rstrip("/")
        self._client = client

    def _require_key(self) -> str:
        if not self._api_key:
            raise ProviderAuthError("Deepgram API key is not configured.", provider_slug=self.slug)
        return self._api_key

    async def transcribe(self, request: STTRequest) -> STTResult:
        api_key = self._require_key()
        model = request.model or self.DEFAULT_MODEL
        params: dict[str, str] = {"model": model, "punctuate": "true"}
        if request.language:
            params["language"] = request.language

        headers = {"Authorization": f"Token {api_key}", "Content-Type": request.content_type}
        try:
            if self._client is not None:
                resp = await self._client.post(
                    self._endpoint_url, params=params, headers=headers,
                    content=request.audio_bytes, timeout=request.timeout_seconds,
                )
            else:
                async with httpx.AsyncClient() as client:
                    resp = await client.post(
                        self._endpoint_url, params=params, headers=headers,
                        content=request.audio_bytes, timeout=request.timeout_seconds,
                    )
        except httpx.HTTPError as exc:
            raise map_httpx_exception(exc, provider_slug=self.slug) from exc

        raise_for_provider_status(resp, provider_slug=self.slug)
        data = resp.json()
        alt = data.get("results", {}).get("channels", [{}])[0].get("alternatives", [{}])[0]
        words = [
            STTWordTimestamp(
                word=w.get("word", ""),
                start_seconds=float(w.get("start", 0.0)),
                end_seconds=float(w.get("end", 0.0)),
                confidence=w.get("confidence"),
            )
            for w in (alt.get("words") or [])
        ] if request.timestamps else []

        return STTResult(
            text=alt.get("transcript", ""),
            language=request.language,
            confidence=alt.get("confidence"),
            timestamps=words,
            provider_slug=self.slug,
            model=model,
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
