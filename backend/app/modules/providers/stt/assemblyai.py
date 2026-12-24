import time

import httpx

from app.modules.providers._http import map_httpx_exception, raise_for_provider_status
from app.modules.providers.base import ProviderHealthResult
from app.modules.providers.exceptions import ProviderAuthError
from app.modules.providers.stt.base import STTAdapter, STTRequest, STTResult


class AssemblyAISTTAdapter(STTAdapter):
    """AssemblyAI REST upload + transcription job submission adapter."""

    slug = "assemblyai"
    DEFAULT_MODEL = "best"

    def __init__(
        self,
        *,
        api_key: str | None,
        base_url: str = "https://api.assemblyai.com/v2",
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._client = client

    def _require_key(self) -> str:
        if not self._api_key:
            raise ProviderAuthError("AssemblyAI API key is not configured.", provider_slug=self.slug)
        return self._api_key

    async def transcribe(self, request: STTRequest) -> STTResult:
        api_key = self._require_key()
        headers = {"Authorization": api_key}
        model = request.model or self.DEFAULT_MODEL

        async def _run(client: httpx.AsyncClient) -> STTResult:
            upload_resp = await client.post(
                f"{self._base_url}/upload",
                headers=headers,
                content=request.audio_bytes,
                timeout=request.timeout_seconds,
            )
            raise_for_provider_status(upload_resp, provider_slug=self.slug)
            audio_url = upload_resp.json()["upload_url"]

            payload: dict = {"audio_url": audio_url}
            if request.language:
                payload["language_code"] = request.language
            tx_resp = await client.post(
                f"{self._base_url}/transcript",
                headers=headers,
                json=payload,
                timeout=request.timeout_seconds,
            )
            raise_for_provider_status(tx_resp, provider_slug=self.slug)
            body = tx_resp.json()
            return STTResult(
                text=body.get("text") or "",
                language=body.get("language_code") or request.language,
                confidence=body.get("confidence"),
                provider_slug=self.slug,
                model=model,
            )

        try:
            if self._client is not None:
                return await _run(self._client)
            async with httpx.AsyncClient() as client:
                return await _run(client)
        except httpx.HTTPError as exc:
            raise map_httpx_exception(exc, provider_slug=self.slug) from exc

    async def health_check(self) -> ProviderHealthResult:
        if not self._api_key:
            return ProviderHealthResult(self.slug, self.category, False, detail="missing_credentials")
        started = time.perf_counter()
        return ProviderHealthResult(
            self.slug, self.category, True,
            latency_ms=round((time.perf_counter() - started) * 1000, 2),
            detail="credentials_present",
        )
