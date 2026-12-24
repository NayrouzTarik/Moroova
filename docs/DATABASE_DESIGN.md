# MOROOVA — Initial PostgreSQL Database Design

All tables use **UUID primary keys** (`uuid4`), timezone-aware `created_at` / `updated_at` timestamps, explicit foreign keys, indexes on lookup columns, and soft deletion (`deleted_at`) where business history must be preserved.

## Domain Overview

| Domain | Tables |
| --- | --- |
| **Auth & RBAC** | `users`, `roles`, `permissions`, `role_permissions`, `user_roles`, `sessions`, `audit_logs` |
| **Customers** | `customers`, `customer_profiles`, `customer_preferences`, `customer_contacts`, `customer_consents` |
| **Conversations** | `conversations`, `conversation_channels`, `messages`, `conversation_summaries`, `attachments` |
| **AI Providers** | `secret_references`, `providers`, `provider_models`, `provider_capabilities`, `provider_config_versions`, `provider_health_checks`, `provider_usage` |
| **Trips** | `trips`, `trip_members`, `itineraries`, `itinerary_items`, `saved_places`, `saved_services` |
| **Marketplace** | `service_categories`, `suppliers`, `supplier_users`, `supplier_services`, `service_images`, `service_prices`, `service_availability`, `external_provider_mappings` |
| **Bookings** | `bookings`, `booking_items`, `booking_events`, `booking_payments`, `booking_cancellations` |
| **Voice** | `voice_sessions`, `voice_events`, `voice_provider_sessions`, `voice_session_metrics` |
| **Notifications** | `notification_templates`, `notifications`, `notification_delivery_logs` |
| **Administration** | `system_settings`, `feature_flags`, `integration_configs`, `admin_audit_logs` |

## Key Design Decisions

1. **No giant JSON blobs:** `JSONB` is reserved strictly for genuinely flexible provider-specific payloads, capability maps, and metadata. Core queryable fields (dates, currency, status, language, channel, customer_id) are strongly typed columns.
2. **Encrypted secret references only:** `providers` / `secret_references` store vault/env reference keys (e.g., `env://DEEPGRAM_API_KEY` or `vault://prod/ai/deepgram`), never raw API keys.
3. **Explicit Booking State Machine:** `bookings.status` uses a constrained enum matching the 11 lifecycle states (`searched`, `availability_verified`, `customer_approved`, `booking_pending`, `confirmed`, `failed`, `expired`, `cancel_pending`, `cancelled`, `refund_pending`, `refunded`), with an `idempotency_key` unique index and append-only `booking_events`.
4. **Cross-Channel Identity:** `customer_contacts` maps phone numbers (E.164), WhatsApp IDs, and emails to a single `customer_id`, enabling seamless website ↔ WhatsApp continuity.
5. **Versioned AI Configuration:** `provider_config_versions` captures immutable snapshots of active provider routing (primary/fallback per category & language) so live voice calls stay pinned while new sessions adopt updates safely.
