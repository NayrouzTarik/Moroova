import time

import httpx

from app.modules.providers._http import map_httpx_exception, raise_for_provider_status
from app.modules.providers.base import ProviderHealthResult
from app.modules.providers.exceptions import ProviderAuthError
from app.modules.providers.llm.base import LLMAdapter, LLMRequest, LLMResponse, TokenUsage


class GoogleGeminiLLMAdapter(LLMAdapter):
    """Google Gemini generateContent REST adapter."""

    slug = "google"
    DEFAULT_MODEL = "gemini-2.0-flash"

    def __init__(
        self,
        *,
        api_key: str | None,
        base_url: str = "https://generativelanguage.googleapis.com/v1beta",
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._client = client

    def _require_key(self) -> str:
        if not self._api_key:
            raise ProviderAuthError("Google AI API key is not configured.", provider_slug=self.slug)
        return self._api_key

    async def generate(self, request: LLMRequest) -> LLMResponse:
        api_key = self._require_key()
        model = request.model or self.DEFAULT_MODEL
        url = f"{self._base_url}/models/{model}:generateContent"

        system_parts = [{"text": m.content} for m in request.messages if m.role == "system"]
        contents = [
            {
                "role": "model" if m.role == "assistant" else "user",
                "parts": [{"text": m.content}],
            }
            for m in request.messages
            if m.role != "system"
        ]
        payload: dict = {
            "contents": contents,
            "generationConfig": {
                "temperature": request.temperature,
                "maxOutputTokens": request.max_tokens,
            },
        }
        if system_parts:
            payload["systemInstruction"] = {"parts": system_parts}
        if request.response_json_schema is not None:
            payload["generationConfig"]["responseMimeType"] = "application/json"

        try:
            if self._client is not None:
                resp = await self._client.post(
                    url, params={"key": api_key}, json=payload, timeout=request.timeout_seconds
                )
            else:
                async with httpx.AsyncClient() as client:
                    resp = await client.post(
                        url, params={"key": api_key}, json=payload, timeout=request.timeout_seconds
                    )
        except httpx.HTTPError as exc:
            raise map_httpx_exception(exc, provider_slug=self.slug) from exc

        raise_for_provider_status(resp, provider_slug=self.slug)
        data = resp.json()
        candidates = data.get("candidates") or [{}]
        parts = candidates[0].get("content", {}).get("parts") or [{}]
        text = parts[0].get("text", "")
        meta = data.get("usageMetadata") or {}
        usage = TokenUsage(
            prompt_tokens=int(meta.get("promptTokenCount", 0)),
            completion_tokens=int(meta.get("candidatesTokenCount", 0)),
            total_tokens=int(meta.get("totalTokenCount", 0)),
        )
        return LLMResponse(
            content=text,
            usage=usage,
            provider_slug=self.slug,
            model=model,
            finish_reason=candidates[0].get("finishReason"),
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
