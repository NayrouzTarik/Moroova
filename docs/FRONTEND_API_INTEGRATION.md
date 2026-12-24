# MOROOVA — Frontend API Integration

All communication with FastAPI flows through `apps/web/src/lib/api.ts`:
- Base URL: `process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1"`
- Automatically attaches `X-Trace-Id` correlation header on every request.
- Attaches `Authorization: Bearer <access_token>` when authenticated.
- Surfaces structured `ApiError` objects (`code`, `message`, `status`, `traceId`) from MOROOVA's unified backend error format — **never** fakes success when the backend is unreachable or returns an error.
- Reuses exact Phase 1–3 endpoints verified via `/api/v1/openapi.json`.

## Token Storage Note
Development uses in-memory state with optional `sessionStorage` persistence scoped to the tab so sessions survive navigation without long-lived `localStorage` exposure. Production deployment behind Cloudflare will layer HttpOnly SameSite cookies via a backend cookie option or edge session handler.
