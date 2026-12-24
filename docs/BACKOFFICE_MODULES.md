# MOROOVA — Back Office Modules

1. **Overview** (`/`) — Live KPIs (customers, conversations, trips, itineraries, bookings, handoffs), channel/language breakdown, recent audit activity, system status.
2. **Customers** (`/customers`) — Searchable, paginated customer list with language, currency, contact/trip/conversation counts.
3. **Conversations** (`/conversations`) — Filterable conversation log (channel, language, handoff status) with drill-down transcript viewer (`/conversations/[id]`).
4. **AI & Providers** (`/providers`) — Full dynamic management over existing Phase 2 `/api/v1/admin/providers` endpoints (list, health test, enable/disable, config version history & rollback).
5. **Trips & Itineraries** (`/trips`) — Trip inventory, status, travelers, budget, destination, customer association.
6. **Suppliers** (`/suppliers`) — Internal supplier directory CRUD (create, review, verify, suspend, archive).
7. **Bookings** (`/bookings`) — Booking lifecycle table showing status machine states, references, amounts, and event counts.
8. **Analytics** (`/analytics`) — Real SQL aggregations (channels, languages, trip statuses, provider usage).
9. **System Health** (`/health`) — Live `/api/v1/health/ready` checks (PostgreSQL, Redis, Storage) + provider statuses + Phase 6 voice-metrics readiness slot.
10. **Settings & Access** (`/settings`) — Admin users list, roles, system settings, and immutable `audit_logs` viewer.
