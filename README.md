# MOROOVA — AI-Powered Morocco Travel Concierge

Production-oriented, multilingual, year-round Moroccan travel concierge platform built with a **Cloudflare-first hybrid architecture**.

## Architecture at a Glance
- **Frontend (`apps/web`, `apps/admin`)**: Next.js, React, TypeScript, CSS Modules. Independently deployable (Cloudflare Workers / OpenNext compatible).
- **Main Backend (`backend/`)**: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, Celery. Modular monolith.
- **Voice Gateway (`services/whatsapp-voice/`)**: Isolated Go service wrapping a replaceable voice-provider interface (MeowCaller adapter candidate for Phase 5).
- **Data & Storage**: PostgreSQL 16 (source of truth), Redis 7 (session metadata/cache/locks/broker), Cloudflare R2 (object storage; MinIO locally).
- **Edge & Security**: Cloudflare DNS, WAF, DDoS protection, CDN, R2, Workers for lightweight webhook/edge tasks.

## Documentation
- [System Architecture](docs/ARCHITECTURE.md)
- [Cloudflare Infrastructure Blueprint](docs/CLOUDFLARE_INFRASTRUCTURE.md)
- [Database Design](docs/DATABASE_DESIGN.md)
- [Phase 1 Implementation Plan](docs/PHASE1_PLAN.md)

## Quick Start (Local Development)

```bash
cp .env.example .env
docker compose up --build -d
docker compose exec backend alembic upgrade head
```

### Local URLs
| Service | URL |
| --- | --- |
| Public Website | http://localhost:3000 |
| Admin Dashboard | http://localhost:3001 |
| FastAPI Docs (OpenAPI) | http://localhost:8000/docs |
| Backend Health (Ready) | http://localhost:8000/api/v1/health/ready |
| MinIO Console (local R2) | http://localhost:9001 |

## Current Status
**Phase 1 — Foundation** implemented: monorepo, Docker Compose, Cloudflare/architecture docs, FastAPI modular backend, SQLAlchemy/Alembic initial schema, storage/secrets/provider abstractions, JWT auth + RBAC, health checks, frontend shells, and unit tests.
