# MOROOVA — Phase 1 Implementation Plan (Foundation)

## Goal
Deliver a working, tested development foundation connecting FastAPI, PostgreSQL 16, Redis 7, S3-compatible object storage (MinIO locally / Cloudflare R2 in staging & prod), authentication/RBAC, provider registry skeleton, and scaffolded Next.js `web` and `admin` applications.

## Deliverables
1. **Architecture & Cloudflare Blueprint** (`docs/ARCHITECTURE.md`, `docs/CLOUDFLARE_INFRASTRUCTURE.md`, `docs/DATABASE_DESIGN.md`).
2. **Monorepo Scaffold & Docker Compose** (`docker-compose.yml`, `.env.example`, `.gitignore`, `README.md`).
3. **FastAPI Modular Backend Foundation** (`backend/`):
   - Core configuration (`pydantic-settings`), structured JSON logging, correlation/trace ID middleware, unified error responses.
   - Database layer (`SQLAlchemy 2.0` + `Alembic` initial migration covering all core domains).
   - Redis client & health checks.
   - Storage adapter abstraction (`base.py`, `r2.py`, `local.py`, `factory.py`).
   - Secret reference resolver (`infrastructure/secrets/`).
   - Provider registry skeleton (`modules/providers/`).
   - Auth & RBAC (`modules/auth/`): register, login, refresh, logout, `/me`, role/permission guards, audit logs.
   - Health endpoints: `/api/v1/health`, `/api/v1/health/live`, `/api/v1/health/ready`.
4. **Go Voice Gateway Skeleton** (`services/whatsapp-voice/`): clean replaceable interface & Dockerfile (implementation in Phase 5).
5. **Frontend Scaffolds**:
   - `apps/web`: Next.js + TypeScript + CSS Modules public website shell with Morocco-inspired design tokens.
   - `apps/admin`: Next.js + TypeScript + CSS Modules admin dashboard shell.
   - `packages/shared-types`: shared TypeScript types matching backend schemas.
6. **Automated Tests**: Unit tests covering config, auth hashing/JWT, storage factory, provider registry, booking state machine, and health endpoints.

## Exit Criteria
- All Python unit tests pass.
- Alembic initial migration is valid and ready to apply to PostgreSQL.
- `docker compose config` validates cleanly.
- Clear instructions to launch locally and proceed to **Phase 2 — Provider Infrastructure**.
