# MOROOVA — AI-Powered Morocco Travel Concierge

Production-oriented, multilingual, year-round Moroccan travel concierge platform built with a **Zero-Server Hybrid, Cloudflare-first architecture**.

## Architecture at a Glance
- **Edge & Delivery (Cloudflare):** DNS, TLS, WAF, DDoS protection, CDN, Cloudflare R2 object storage, lightweight Workers (`infrastructure/cloudflare/`).
- **Frontends (`apps/web`, `apps/admin`):** Next.js, React, TypeScript, CSS Modules — independently deployable (OpenNext / Cloudflare Workers compatible).
- **Main Backend (`backend/`):** Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, Celery — modular monolith.
- **Voice Gateway (`services/whatsapp-voice/`):** Isolated Go service wrapping a replaceable `VoiceProvider` interface (MeowCaller candidate for Phase 5).
- **Data & State:** PostgreSQL 16 (source of truth), Redis 7 (session metadata, locks, cache, Celery broker), Cloudflare R2 (local filesystem adapter in Docker dev; optional MinIO via `--profile r2-local`).

## Documentation
- [System Architecture](docs/ARCHITECTURE.md)
- [Cloudflare Infrastructure Blueprint](docs/CLOUDFLARE_INFRASTRUCTURE.md)
- [Database Design](docs/DATABASE_DESIGN.md)
- [Provider Architecture](docs/PROVIDER_ARCHITECTURE.md) · [Configuration](docs/PROVIDER_CONFIGURATION.md) · [Integration Guide](docs/PROVIDER_INTEGRATION_GUIDE.md)
- [Agent Architecture](docs/AGENT_ARCHITECTURE.md) · [Tools](docs/AGENT_TOOLS.md) · [Conversation & Memory](docs/CONVERSATION_AND_MEMORY.md) · [Trip Planning](docs/TRIP_PLANNING_ENGINE.md) · [Security](docs/AGENT_SECURITY.md)
- [Brand & UI Direction](docs/BRAND_AND_UI_DIRECTION.md)
- Phase Plans: [Phase 1](docs/PHASE1_PLAN.md) · [Phase 2](docs/PHASE2_PLAN.md) · [Phase 3](docs/PHASE3_PLAN.md)

## Local Startup (Docker / WSL)

```bash
cp -n .env.example .env
docker compose up --build -d
docker compose exec backend alembic upgrade head
```

Optional local MinIO (R2 S3 emulator):
```bash
docker compose --profile r2-local up -d
```

### Local URLs
| Service | URL |
| --- | --- |
| Public Website (`apps/web`) | http://localhost:3000 |
| Admin Dashboard (`apps/admin`) | http://localhost:3001 |
| FastAPI Docs (OpenAPI) | http://localhost:8000/docs |
| Readiness Check | http://localhost:8000/api/v1/health/ready |
| PostgreSQL 16 | `localhost:5432` |
| Redis 7 | `localhost:6379` |

## Database Migrations

```bash
docker compose exec backend alembic current
docker compose exec backend alembic upgrade head
# Rollback one revision (only when safe):
docker compose exec backend alembic downgrade -1
```

Applied revisions: `0001_initial`, `0002_phase2_providers`, `0003_phase3_agent`.

## Tests

```bash
py -m pytest tests/backend/ -v
```

## Available API Endpoints (`/api/v1`)
- **Health:** `GET /health`, `GET /health/live`, `GET /health/ready`
- **Auth & RBAC:** `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me`
- **Admin AI Providers (RBAC):** `GET/POST /admin/providers`, `GET/PATCH/DELETE /admin/providers/{id}`, `POST /admin/providers/{id}/test`, `GET /admin/providers/{id}/health`, `GET/POST /admin/providers/{id}/models`, `PATCH /admin/providers/{id}/models/{model_id}`, `POST /admin/providers/configurations`, `GET /admin/providers/configurations/history`, `POST /admin/providers/configurations/{version}/activate`
- **Conversations & Concierge:** `POST/GET /conversations`, `GET /conversations/{id}`, `POST /conversations/{id}/cancel`, `GET/POST /conversations/{id}/messages`
- **Customers & Memory:** `GET /customers/me/memory`, `PATCH /customers/me/preferences`, `DELETE /customers/me/memory`
- **Trips & Itineraries:** `POST/GET /trips`, `GET/PATCH /trips/{id}`, `POST /trips/{id}/itinerary`

## Current Status — Phase 3 Complete
- **Phase 1 (Foundation):** Complete — monorepo, Docker Compose, Postgres/Redis/storage/secrets abstractions, JWT+RBAC auth, booking state machine.
- **Phase 2 (AI Provider Infrastructure):** Complete — STT/TTS/LLM interfaces, 9 async `httpx` adapters (Deepgram, AssemblyAI, Google, ElevenLabs, Cartesia, Groq), dynamic versioned registry, circuit breaker/retry/fallback, health tracker, RBAC admin API.
- **Phase 3 (AI Concierge Engine):** Complete — central multi-channel orchestrator, 17-category multi-intent & language/code-switch detector (`en`, `fr`, `ar`, `ary`), three-tier structured memory, planning engine, typed tool registry, action permission tiers, booking confirmation safety guard, human handoff service, streaming/cancellation interfaces, REST APIs, and 24 passing unit tests.
- **Explicitly Deferred / Sample Data:** Discovery & draft itinerary items are labeled `curated_phase3_sample` until Phase 6 live marketplace integrations. Live WebRTC & Go/MeowCaller audio pipelines arrive in Phase 5. Real booking execution arrives in Phase 7.
