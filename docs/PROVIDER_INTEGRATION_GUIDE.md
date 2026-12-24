# MOROOVA — Adding a New AI Provider Adapter

To integrate a new STT, TTS, or LLM vendor without touching core business logic:

1. **Create the adapter file** under `backend/app/modules/providers/{stt|tts|llm}/{slug}.py`.
2. **Subclass the category base interface:**
   - `STTAdapter` (`transcribe`, `stream_transcribe`, `health_check`)
   - `TTSAdapter` (`synthesize`, `stream_synthesize`, `health_check`)
   - `LLMAdapter` (`generate`, `stream_generate`, `health_check`)
3. **Declare accurate capabilities** using `ProviderCapabilities` (streaming, tool calling, structured output, timestamps, supported languages). Do not advertise unsupported features.
4. **Resolve credentials via `SecretResolver`** at initialization or request time. Never log API keys, auth headers, or raw request headers containing tokens.
5. **Map vendor errors** to the typed exceptions in `exceptions.py` (`ProviderTimeoutError`, `ProviderRateLimitError`, `ProviderAuthError`, `ProviderUnavailableError`, `ProviderCapabilityError`).
6. **Add mocked unit tests** in `tests/backend/` covering happy path, timeout, error mapping, and capability flags.
7. **Register the provider** via the Admin API (`POST /api/v1/admin/providers`) or bootstrap loader with a secret reference URI.
