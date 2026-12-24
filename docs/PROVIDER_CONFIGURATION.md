# MOROOVA — Provider Configuration & Operations Guide

## 1. Secret References (Never Plaintext)
Store only reference URIs in `secret_references`:
- `env://DEEPGRAM_API_KEY`
- `env://ASSEMBLYAI_API_KEY`
- `env://GOOGLE_AI_API_KEY`
- `env://GOOGLE_CLOUD_TTS_KEY`
- `env://GOOGLE_CLOUD_STT_KEY`
- `env://GROQ_API_KEY`
- `env://ELEVENLABS_API_KEY`
- `env://CARTESIA_API_KEY`

API responses always return a masked indicator (`configured: true/false`, `reference_name`, never the secret value).

## 2. Admin API Endpoints (`/api/v1/admin/providers`)
All endpoints require authentication and RBAC permissions (`providers:read` / `providers:write`, or `owner` role).

| Method | Path | Permission | Purpose |
| --- | --- | --- | --- |
| `GET` | `/api/v1/admin/providers` | `providers:read` | List registered providers (masked credentials) |
| `POST` | `/api/v1/admin/providers` | `providers:write` | Register a new provider |
| `GET` | `/api/v1/admin/providers/{provider_id}` | `providers:read` | Get provider details |
| `PATCH` | `/api/v1/admin/providers/{provider_id}` | `providers:write` | Update provider (uses `expected_version` optimistic lock) |
| `DELETE` | `/api/v1/admin/providers/{provider_id}` | `providers:write` | Disable/delete a provider |
| `POST` | `/api/v1/admin/providers/{provider_id}/test` | `providers:write` | Execute health/connectivity check |
| `GET` | `/api/v1/admin/providers/{provider_id}/health` | `providers:read` | Retrieve latest health metrics |
| `GET` | `/api/v1/admin/providers/{provider_id}/models` | `providers:read` | List models for provider |
| `POST` | `/api/v1/admin/providers/{provider_id}/models` | `providers:write` | Register a model |
| `PATCH` | `/api/v1/admin/providers/{provider_id}/models/{model_id}` | `providers:write` | Update/activate/deactivate a model |
| `POST` | `/api/v1/admin/providers/configurations` | `providers:write` | Create a new immutable config snapshot |
| `GET` | `/api/v1/admin/providers/configurations/history` | `providers:read` | List config version history |
| `POST` | `/api/v1/admin/providers/configurations/{version}/activate` | `providers:write` | Atomically activate or roll back to a version |

## 3. Optimistic Locking & Rollback
- `PATCH /api/v1/admin/providers/{provider_id}` accepts `expected_version`. If another admin modified the record concurrently, the API returns `409 Conflict` (`version_conflict`).
- Every configuration activation runs inside a single database transaction, deactivates the previous version, marks the target version active, refreshes the in-memory `ProviderRegistry` version, and writes an `AuditLog` entry.
