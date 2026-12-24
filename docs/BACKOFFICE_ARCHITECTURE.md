# MOROOVA — Back Office Architecture

- **Frontend:** `apps/admin` (Next.js App Router, React 19, TypeScript, CSS Modules). Independently deployable to Cloudflare Workers (OpenNext) behind **Cloudflare Access** Zero Trust.
- **Backend:** Extends existing FastAPI modular monolith via `backend/app/modules/admin/router.py` (`/api/v1/admin/*`). Reuses Phase 2 provider router (`/api/v1/admin/providers/*`) and existing SQLAlchemy 2.0 models (zero duplicate tables).
- **Security:** Every endpoint enforces backend RBAC (`require_permissions(...)`). Credentials and secret values are never returned to the browser. Sensitive mutations emit `AuditLog` entries.
- **Honesty Principle:** Every KPI, chart bar, table row, and health indicator queries PostgreSQL/Redis/Storage live. Empty datasets display crisp empty states rather than fabricated numbers.
