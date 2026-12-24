# MOROOVA — Back Office Security

- **Zero Trust ready:** `admin.*` sits behind Cloudflare Access in staging/production, in addition to FastAPI JWT + RBAC.
- **Backend-enforced RBAC:** Every `/api/v1/admin/*` route uses `require_permissions(...)`. UI hiding is convenience only.
- **Secret Protection:** Provider API keys are never stored in plaintext in PostgreSQL and never returned by APIs.
- **Audit Logging:** Every mutating admin action (`supplier.create`, `supplier.update`, `provider.*`, `auth.register`) logs actor ID, action, resource type/ID, trace ID, and sanitized metadata.
- **Privacy:** Customer password hashes, refresh tokens, and raw credentials are strictly excluded from all admin projections.
