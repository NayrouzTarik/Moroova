import json
import time

import httpx

from app.modules.providers._http import map_httpx_exception, raise_for_provider_status
from app.modules.providers.base import ProviderHealthResult
from app.modules.providers.exceptions import ProviderAuthError
from app.modules.providers.llm.base import LLMAdapter, LLMRequest, LLMResponse, TokenUsage, ToolCall


class GroqLLMAdapter(LLMAdapter):
    """Groq OpenAI-compatible chat completions REST adapter."""

    slug = "groq"
    DEFAULT_MODEL = "llama-3.3-70b-versatile"

    def __init__(
        self,
        *,
        api_key: str | None,
        endpoint_url: str = "https://api.groq.com/openai/v1/chat/completions",
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._api_key = api_key
        self._endpoint_url = endpoint_url
        self._client = client

    def _require_key(self) -> str:
        if not self._api_key:
            raise ProviderAuthError("Groq API key is not configured.", provider_slug=self.slug)
        return self._api_key

    async def generate(self, request: LLMRequest) -> LLMResponse:
        api_key = self._require_key()
        model = request.model or self.DEFAULT_MODEL
        headers = {"Authorization": f"Bearer {api_key}"}
        payload: dict = {
            "model": model,
            "messages": [{"role": m.role, "content": m.content} for m in request.messages],
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
        }
        if request.tools:
            payload["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.parameters_schema,
                    },
                }
                for t in request.tools
            ]
        if request.response_json_schema is not None:
            payload["response_format"] = {"type": "json_object"}

        try:
            if self._client is not None:
                resp = await self._client.post(
                    self._endpoint_url, headers=headers, json=payload, timeout=request.timeout_seconds
                )
            else:
                async with httpx.AsyncClient() as client:
                    resp = await client.post(
                        self._endpoint_url, headers=headers, json=payload, timeout=request.timeout_seconds
                    )
        except httpx.HTTPError as exc:
            raise map_httpx_exception(exc, provider_slug=self.slug) from exc

        raise_for_provider_status(resp, provider_slug=self.slug)
        data = resp.json()
        choice = (data.get("choices") or [{}])[0]
        msg = choice.get("message") or {}
        tool_calls = [
            ToolCall(
                id=tc.get("id", ""),
                name=tc.get("function", {}).get("name", ""),
                arguments=json.loads(tc.get("function", {}).get("arguments") or "{}"),
            )
            for tc in (msg.get("tool_calls") or [])
        ]
        usage_raw = data.get("usage") or {}
        return LLMResponse(
            content=msg.get("content") or "",
            tool_calls=tool_calls,
            usage=TokenUsage(
                prompt_tokens=int(usage_raw.get("prompt_tokens", 0)),
                completion_tokens=int(usage_raw.get("completion_tokens", 0)),
                total_tokens=int(usage_raw.get("total_tokens", 0)),
            ),
            provider_slug=self.slug,
            model=model,
            finish_reason=choice.get("finish_reason"),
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
