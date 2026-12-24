# MOROOVA — Back Office API Reference (`/api/v1/admin`)

All endpoints require Bearer JWT authentication and RBAC permission checks (`owner` role has full access).

| Method | Endpoint | Permission | Description |
| --- | --- | --- | --- |
| `GET` | `/admin/overview` | `admin:read` | Real aggregate counts, breakdowns, recent audit events |
| `GET` | `/admin/customers` | `customers:read` | Paginated/searchable customers with counts |
| `GET` | `/admin/customers/{id}` | `customers:read` | Customer profile, preferences, trips, conversations |
| `GET` | `/admin/conversations` | `conversations:read` | Filterable conversations (channel, language, handoff) |
| `GET` | `/admin/conversations/{id}` | `conversations:read` | Conversation details, messages, handoff tickets |
| `GET` | `/admin/trips` | `trips:read` | Paginated trips & itinerary counts |
| `GET` | `/admin/suppliers` | `suppliers:read` | Internal supplier listing |
| `POST` | `/admin/suppliers` | `suppliers:write` | Add internal supplier record |
| `PATCH` | `/admin/suppliers/{id}` | `suppliers:write` | Update supplier status/details |
| `GET` | `/admin/bookings` | `bookings:read` | Paginated bookings with lifecycle status |
| `GET` | `/admin/analytics` | `analytics:read` | SQL-aggregated distributions (channel, language, status) |
| `GET` | `/admin/audit-logs` | `audit:read` | Paginated immutable audit trail |
| `GET` | `/admin/users` | `users:read` | Admin/platform user listing with roles |
| `GET/POST/PATCH/DELETE` | `/admin/providers/*` | `providers:read`/`write` | Existing Phase 2 provider registry endpoints |
