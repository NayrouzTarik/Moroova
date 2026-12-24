# MOROOVA — Phase 5 Implementation Plan (Back Office & Operations Platform)

## Short Audit of Existing Implementation
### Already Present (Reused)
- **Backend:** FastAPI modular monolith with JWT + RBAC (`users`, `roles`, `permissions`, `sessions`, `audit_logs`), Phase 2 `/api/v1/admin/providers/*` (13 endpoints, versioned configs, masked secrets, optimistic locking, health tracker), Phase 3 `conversations`, `messages`, `human_handoffs`, `trips`, `itineraries`, `memory_entries`, `customers`, `suppliers`, `bookings`, `booking_events`, `voice_sessions`, `system_settings`, `feature_flags`, and `/api/v1/health/ready`.
- **Admin Frontend (`apps/admin`):** Minimal Phase 1 shell (`page.tsx` with static sidebar labels and status cards). Logo & favicons already present.

### Missing (Added in Phase 5)
- **Backend Operations API (`backend/app/modules/admin/router.py`):** Real SQL-aggregated `/api/v1/admin/{overview,customers,conversations,trips,suppliers,bookings,analytics,audit-logs,users,system-health}` — all strictly RBAC-protected (`require_permissions(...)` / `owner` bypass), paginated, zero fake metrics.
- **Full Admin Dashboard (`apps/admin`):** Persistent collapsible sidebar with all 10 modules, real login gate (`/login`), shared typed API client (`src/lib/adminApi.ts`), MOROOVA brand tokens (warm ivory canvas, midnight slate sidebar, terracotta/gold/turquoise operational accents), zero fake charts/numbers.
- **Deferred Honestly:** Live WebRTC/WhatsApp voice monitoring (Phase 6), supplier self-service portal & live inventory feeds (future phase), payment/refund execution (future phase).

## Deliverables
1. Backend RBAC-protected operations router (`backend/app/modules/admin/router.py`) mounted at `/api/v1/admin`.
2. Automated backend tests (`tests/backend/test_phase5_backoffice.py`).
3. Complete 10-module Next.js admin application (`apps/admin`).
4. Documentation: `BACKOFFICE_ARCHITECTURE.md`, `BACKOFFICE_MODULES.md`, `BACKOFFICE_API_REFERENCE.md`, `BACKOFFICE_SECURITY.md`, `PHASE5_IMPLEMENTATION_REPORT.md`.
