# MOROOVA — Agent Security & Safety Model

## Action Permission Tiers (`policies.py`)
1. **`read_only`** — Safe discovery/retrieval tools.
2. **`reversible_write`** — Draft trip or preference updates (RBAC-checked via `ToolExecutionContext.granted_permissions`).
3. **`sensitive_consequential`** — Bookings, confirmations, cancellations, payments, external messages. Always gated by `is_sensitive_action_authorized(..., explicit_user_approval=...)`.

## Defenses Implemented
- **No fabricated confirmations:** `enforce_booking_confirmation_safety` appends a safety warning whenever an LLM claims a booking is confirmed without a verified booking-engine confirmation flag.
- **Prompt-injection flagging:** Detects instruction-override, secret-exfiltration, fake-confirm, and cross-customer probing patterns.
- **Tenant & customer isolation:** Every `/conversations`, `/customers/me`, and `/trips` endpoint scopes queries strictly to the authenticated user's `customer_id`.
- **Content-free metrics:** `agent_metrics` tracks counts/intents/languages/tokens without storing private message text.
- **Zero secret exposure:** Prompts and public endpoints never expose credentials, API keys, or internal chain-of-thought.
