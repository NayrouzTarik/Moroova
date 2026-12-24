import asyncio
import base64
import json
import sys
from pathlib import Path

import httpx
import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[2] / "backend"
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.modules.providers.config_service import mask_credential_hint  # noqa: E402
from app.modules.providers.evaluation import compute_word_error_rate  # noqa: E402
from app.modules.providers.exceptions import (  # noqa: E402
    ProviderAuthError,
    ProviderCircuitOpenError,
    ProviderRateLimitError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)
from app.modules.providers.health import ProviderHealthTracker  # noqa: E402
from app.modules.providers.llm.base import ChatMessage, LLMRequest, ToolDefinition  # noqa: E402
from app.modules.providers.llm.google import GoogleGeminiLLMAdapter  # noqa: E402
from app.modules.providers.llm.groq import GroqLLMAdapter  # noqa: E402
from app.modules.providers.reliability import (  # noqa: E402
    CircuitBreaker,
    ConcurrencyGuard,
    RetryPolicy,
    execute_with_fallback,
    execute_with_reliability,
)
from app.modules.providers.stt.assemblyai import AssemblyAISTTAdapter  # noqa: E402
from app.modules.providers.stt.base import STTRequest  # noqa: E402
from app.modules.providers.stt.deepgram import DeepgramSTTAdapter  # noqa: E402
from app.modules.providers.stt.google import GoogleSTTAdapter  # noqa: E402
from app.modules.providers.tts.base import TTSRequest  # noqa: E402
from app.modules.providers.tts.cartesia import CartesiaTTSAdapter  # noqa: E402
from app.modules.providers.tts.deepgram import DeepgramTTSAdapter  # noqa: E402
from app.modules.providers.tts.elevenlabs import ElevenLabsTTSAdapter  # noqa: E402
from app.modules.providers.tts.google import GoogleTTSAdapter  # noqa: E402


def _mock_client(handler) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


def test_mask_credential_hint_never_exposes_secret() -> None:
    assert mask_credential_hint(None) is None
    assert mask_credential_hint("short") == "******"
    hint = mask_credential_hint("sk-live-secret-9876")
    assert hint == "******9876"
    assert "sk-live" not in hint


def test_health_tracker_transitions() -> None:
    tracker = ProviderHealthTracker()
    assert tracker.get("groq").status == "unknown"

    tracker.record_success("groq", latency_ms=42.5)
    assert tracker.get("groq").status == "healthy"

    tracker.record_failure("groq", detail="timeout")
    assert tracker.get("groq").status == "degraded"
    assert tracker.get("groq").error_rate == 0.5

    for _ in range(4):
        tracker.record_failure("groq", detail="503")
    assert tracker.get("groq").status == "unhealthy"
    assert tracker.get("groq").consecutive_failures == 5


def test_word_error_rate_computation() -> None:
    assert compute_word_error_rate("salam labas", "salam labas") == 0.0
    assert compute_word_error_rate("welcome to marrakech", "welcome in marrakech") == round(1 / 3, 4)


@pytest.mark.asyncio
async def test_stt_adapters_mocked() -> None:
    dg_client = _mock_client(
        lambda _r: httpx.Response(
            200,
            json={
                "results": {
                    "channels": [
                        {
                            "alternatives": [
                                {
                                    "transcript": "Bonjour Marrakech",
                                    "confidence": 0.97,
                                    "words": [{"word": "Bonjour", "start": 0.0, "end": 0.4, "confidence": 0.99}],
                                }
                            ]
                        }
                    ]
                }
            },
        )
    )
    res = await DeepgramSTTAdapter(api_key="dg-key", client=dg_client).transcribe(
        STTRequest(audio_bytes=b"wav", language="fr", timestamps=True)
    )
    assert res.text == "Bonjour Marrakech"
    assert len(res.timestamps) == 1

    def aai_handler(req: httpx.Request) -> httpx.Response:
        if req.url.path.endswith("/upload"):
            return httpx.Response(200, json={"upload_url": "https://cdn.example/a.wav"})
        return httpx.Response(200, json={"text": "Salam", "language_code": "ar", "confidence": 0.9})

    res_aai = await AssemblyAISTTAdapter(api_key="aai-key", client=_mock_client(aai_handler)).transcribe(
        STTRequest(audio_bytes=b"wav", language="ar")
    )
    assert res_aai.text == "Salam"

    g_client = _mock_client(
        lambda _r: httpx.Response(
            200, json={"results": [{"alternatives": [{"transcript": "Hello Atlas", "confidence": 0.95}]}]}
        )
    )
    res_g = await GoogleSTTAdapter(api_key="g-key", client=g_client).transcribe(
        STTRequest(audio_bytes=b"wav", language="en-US")
    )
    assert res_g.text == "Hello Atlas"


@pytest.mark.asyncio
async def test_tts_adapters_mocked() -> None:
    audio_raw = b"fake-mp3-bytes"
    g_client = _mock_client(
        lambda _r: httpx.Response(200, json={"audioContent": base64.b64encode(audio_raw).decode("ascii")})
    )
    assert (await GoogleTTSAdapter(api_key="g-key", client=g_client).synthesize(TTSRequest(text="Hi"))).audio_bytes == audio_raw

    bin_client = _mock_client(lambda _r: httpx.Response(200, content=audio_raw, headers={"content-type": "audio/mpeg"}))
    assert (await ElevenLabsTTSAdapter(api_key="el-key", client=bin_client).synthesize(TTSRequest(text="Hi"))).audio_bytes == audio_raw
    assert (await CartesiaTTSAdapter(api_key="c-key", client=bin_client).synthesize(TTSRequest(text="Hi"))).audio_bytes == audio_raw
    assert (await DeepgramTTSAdapter(api_key="dg-key", client=bin_client).synthesize(TTSRequest(text="Hi"))).audio_bytes == audio_raw


@pytest.mark.asyncio
async def test_llm_adapters_and_tool_calling_mocked() -> None:
    groq_client = _mock_client(
        lambda _r: httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": "",
                            "tool_calls": [
                                {
                                    "id": "call_1",
                                    "function": {"name": "search_riads", "arguments": json.dumps({"city": "Marrakech"})},
                                }
                            ],
                        },
                        "finish_reason": "tool_calls",
                    }
                ],
                "usage": {"prompt_tokens": 12, "completion_tokens": 8, "total_tokens": 20},
            },
        )
    )
    groq_res = await GroqLLMAdapter(api_key="gr-key", client=groq_client).generate(
        LLMRequest(
            messages=[ChatMessage(role="user", content="Find a riad in Marrakech")],
            tools=[ToolDefinition(name="search_riads", description="Search riads", parameters_schema={"type": "object"})],
        )
    )
    assert groq_res.tool_calls[0].name == "search_riads"
    assert groq_res.tool_calls[0].arguments == {"city": "Marrakech"}
    assert groq_res.usage.total_tokens == 20

    gemini_client = _mock_client(
        lambda _r: httpx.Response(
            200,
            json={
                "candidates": [{"content": {"parts": [{"text": "Marhaba!"}]}, "finishReason": "STOP"}],
                "usageMetadata": {"promptTokenCount": 5, "candidatesTokenCount": 2, "totalTokenCount": 7},
            },
        )
    )
    gem_res = await GoogleGeminiLLMAdapter(api_key="gm-key", client=gemini_client).generate(
        LLMRequest(messages=[ChatMessage(role="system", content="You are MOROOVA."), ChatMessage(role="user", content="Hi")])
    )
    assert gem_res.content == "Marhaba!"
    assert gem_res.usage.total_tokens == 7


@pytest.mark.asyncio
async def test_error_mapping_and_missing_credentials() -> None:
    with pytest.raises(ProviderAuthError):
        await DeepgramSTTAdapter(api_key=None).transcribe(STTRequest(audio_bytes=b"wav"))

    rate_client = _mock_client(lambda _r: httpx.Response(429, text="Too many requests"))
    with pytest.raises(ProviderRateLimitError):
        await GroqLLMAdapter(api_key="k", client=rate_client).generate(
            LLMRequest(messages=[ChatMessage(role="user", content="hi")])
        )

    srv_client = _mock_client(lambda _r: httpx.Response(503, text="Unavailable"))
    with pytest.raises(ProviderUnavailableError):
        await GoogleGeminiLLMAdapter(api_key="k", client=srv_client).generate(
            LLMRequest(messages=[ChatMessage(role="user", content="hi")])
        )


@pytest.mark.asyncio
async def test_retry_timeout_circuit_breaker_and_fallback() -> None:
    attempts = 0

    async def flaky() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise ProviderUnavailableError("temp", provider_slug="primary")
        return "ok"

    result = await execute_with_reliability(
        flaky,
        provider_slug="primary",
        retry_policy=RetryPolicy(max_attempts=3, base_delay_seconds=0.01),
    )
    assert result == "ok"
    assert attempts == 3

    async def slow() -> str:
        await asyncio.sleep(0.2)
        return "late"

    with pytest.raises(ProviderTimeoutError):
        await execute_with_reliability(slow, provider_slug="slow", timeout_seconds=0.02)

    breaker = CircuitBreaker(failure_threshold=2, recovery_timeout_seconds=60.0)
    breaker.record_failure()
    breaker.record_failure()
    with pytest.raises(ProviderCircuitOpenError):
        breaker.ensure_closed("broken")

    async def fail_fn() -> str:
        raise ProviderUnavailableError("down", provider_slug="a")

    async def ok_fn() -> str:
        return "fallback-ok"

    used, value = await execute_with_fallback([("a", fail_fn), ("b", ok_fn)])
    assert used == "b"
    assert value == "fallback-ok"

    guard = ConcurrencyGuard(limit=2)
    async with guard:
        assert True
