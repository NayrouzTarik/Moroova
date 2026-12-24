# MOROOVA — Conversation & Three-Tier Memory Model

## Memory Categories
1. **Conversation Memory** (`conversations`, `messages`): Ephemeral turn history, active channel, detected language, current planning stage, unresolved questions.
2. **Trip Memory** (`trips`, `itineraries`): Structured trip plan (destinations, dates, travelers, budget, currency, constraints) decoupled from chat prose.
3. **Customer Preferences & Memory Entries** (`customer_preferences`, `memory_entries`): Reusable cross-trip preferences with explicit `source` (`user_provided` vs `ai_inferred`) and `confidence` score (`0.00`–`1.00`).

## Customer Privacy Controls
- `GET /api/v1/customers/me/memory` — inspect all stored preferences & memory entries.
- `PATCH /api/v1/customers/me/preferences` — update/correct preferences.
- `DELETE /api/v1/customers/me/memory` — delete stored preferences and memory entries.

No embeddings or vector database are introduced prematurely; structured relational memory is the source of truth.
