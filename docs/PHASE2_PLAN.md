# MOROOVA — Phase 2 Implementation Plan (AI Provider Infrastructure)

## Goal
Build a production-oriented, dynamic, versioned, and secure AI Provider Infrastructure inside `backend/app/modules/providers/` supporting STT, TTS, and LLM providers without hardcoding any vendor into MOROOVA's core business logic or future AI concierge agent.

## Reused Phase 1 Components
- `backend/app/modules/providers/{base.py,capabilities.py,registry.py}` (extended in place; no duplicate `app/providers/` folder).
- `backend/app/infrastructure/secrets/resolver.py` (`EnvSecretResolver` for secret references).
- `backend/app/infrastructure/database/models.py` (`SecretReference`, `AIProvider`, `ProviderModel`, `ProviderConfigVersion`).
- `backend/app/modules/auth/dependencies.py` (`require_permissions`) and `AuditLog`.
- `backend/app/core/{exceptions.py,logging.py,config.py}`.

## Deliverables
1. **Typed Interfaces & Exceptions** (`exceptions.py`, `schemas.py`, `stt/base.py`, `tts/base.py`, `llm/base.py`).
2. **Reliability Layer** (`reliability.py`): bounded retries with exponential backoff, per-provider circuit breaker, concurrency semaphore, and fallback executor.
3. **Health Monitoring** (`health.py`): in-memory + DB-backed health snapshot tracker (latency, error rate, consecutive failures, last success/failure).
4. **Initial Provider Adapters** (async `httpx`):
   - STT: `deepgram.py`, `assemblyai.py`, `google.py`
   - TTS: `google.py`, `elevenlabs.py`, `cartesia.py`, `deepgram.py`
   - LLM: `google.py`, `groq.py`
5. **Dynamic Versioned Configuration Service** (`config_service.py`) with optimistic locking and rollback.
6. **RBAC-Protected Admin API** (`router.py`) mounted at `/api/v1/admin/providers`.
7. **Database Extension & Migration** (`0002_phase2_providers.py`): `provider_health_checks`, `provider_usage`, `provider_capabilities`, and `row_version` on `providers`.
8. **Evaluation Readiness** (`evaluation.py`): structured evaluation dataset & metric schema for Darija, MSA, French, English, and code-switching.
9. **Automated Tests** (`tests/backend/test_phase2_providers.py`) — fully mocked, zero paid API keys required.
10. **Documentation**: `PROVIDER_ARCHITECTURE.md`, `PROVIDER_CONFIGURATION.md`, `PROVIDER_INTEGRATION_GUIDE.md`, `BRAND_AND_UI_DIRECTION.md`.
