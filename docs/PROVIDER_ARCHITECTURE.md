# MOROOVA — AI Provider Architecture

## 1. Design Goals
- **Zero vendor lock-in:** Core modules and the future AI agent talk *only* to `STTAdapter`, `TTSAdapter`, and `LLMAdapter` resolved through `ProviderRegistry`.
- **Dynamic switching:** Admins can register, test, enable, disable, promote, and roll back providers at runtime using immutable `provider_config_versions` snapshots.
- **Session safety:** New sessions read the latest active configuration version; existing live voice sessions stay pinned to their initial provider bundle unless a controlled failover is explicitly triggered.
- **Security first:** PostgreSQL stores only `secret_references` URIs (`env://...`, future `vault://...`), never plaintext API keys. Credentials are never returned by APIs or written to logs.

## 2. Module Layout (`backend/app/modules/providers/`)

```text
backend/app/modules/providers/
├── base.py            # ProviderCategory, ProviderHealthResult, BaseProviderAdapter
├── capabilities.py    # ProviderCapabilities flags
├── exceptions.py      # Typed provider error hierarchy
├── schemas.py         # Pydantic request/response & runtime DTOs
├── reliability.py     # RetryPolicy, CircuitBreaker, ConcurrencyGuard, fallback runner
├── health.py          # ProviderHealthTracker (latency, errors, consecutive failures)
├── registry.py        # Dynamic versioned ProviderRegistry
├── evaluation.py      # Multilingual / Darija evaluation schemas & benchmark helpers
├── config_service.py  # Versioned DB config snapshots, activation, rollback, audit logs
├── router.py          # RBAC-protected /api/v1/admin/providers endpoints
├── stt/
│   ├── base.py        # STTAdapter, STTRequest, STTResult, STTChunk
│   ├── deepgram.py    # Deepgram REST adapter (streaming flagged explicitly)
│   ├── assemblyai.py  # AssemblyAI async upload/transcript adapter
│   └── google.py      # Google Cloud Speech-to-Text REST adapter
├── tts/
│   ├── base.py        # TTSAdapter, TTSRequest, TTSResult, TTSChunk
│   ├── google.py      # Google Cloud Text-to-Speech REST adapter
│   ├── elevenlabs.py  # ElevenLabs REST synthesis + streaming adapter
│   ├── cartesia.py    # Cartesia Bytes REST adapter
│   └── deepgram.py    # Deepgram Aura REST adapter
└── llm/
    ├── base.py        # LLMAdapter, LLMRequest, LLMResponse, LLMChunk, ToolCall
    ├── google.py      # Google Gemini generateContent / SSE streaming adapter
    └── groq.py        # Groq OpenAI-compatible chat completions adapter
```

## 3. Multilingual & Darija Readiness
MOROOVA targets Moroccan Darija (`ary`), Modern Standard Arabic (`ar`), French (`fr`), English (`en`), and Arabic/French code-switching.
- Provider capability metadata explicitly separates advertised language tags from *verified* quality scores.
- `evaluation.py` defines sample records and metrics (WER/CER, latency, naturalness, code-switching accuracy) so providers can be compared objectively before being promoted to primary for any language.
