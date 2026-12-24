# MOROOVA — High-Level System Architecture

> **AI-Powered Morocco Travel Concierge** — Year-round, multilingual travel discovery, planning, voice/chat concierge, and booking platform.

---

## 1. Architectural Philosophy

MOROOVA starts as a **modular monolith** in Python (FastAPI) with a **single isolated Go service** for the WhatsApp voice gateway (MeowCaller adapter) and two independently deployable **Next.js** frontends. We avoid premature microservices; modules communicate through well-defined Python interfaces and internal events so high-load domains can be extracted later only when measurable bottlenecks justify it.

### Three Logical Planes

| Plane | Components | Responsibility |
| --- | --- | --- |
| **Control Plane** | FastAPI API, Auth/RBAC, Customers, Conversations, Agent Orchestrator, Provider Registry, Bookings, Admin | Business logic, identity, state transitions, tool execution, configuration versioning |
| **Real-Time Media Plane** | Go WhatsApp Voice Gateway (MeowCaller), Website WebRTC Gateway, Streaming STT/TTS | Low-latency bidirectional audio, barge-in, turn detection, per-session cancellation |
| **Background Processing Plane** | Celery Workers (Redis broker), Beat scheduler | Notifications, emails, analytics, itinerary PDFs, reconciliation jobs, retention cleanup |

---

## 2. System Architecture Diagram

```mermaid
flowchart TB
    subgraph Clients["International Travellers & Staff"]
        WEB["Public Website (Next.js)"]
        ADM["Admin Dashboard (Next.js)"]
        WA_MSG["WhatsApp Messaging"]
        WA_CALL["WhatsApp Voice Calls"]
    end

    subgraph CF["Cloudflare Edge Layer"]
        DNS["Cloudflare DNS + TLS"]
        WAF["WAF / DDoS / Rate Limiting"]
        CDN["CDN (Static & Public Media)"]
        WK["Workers (Edge Routing / Webhooks)"]
        R2[("Cloudflare R2 Object Storage")]
    end

    subgraph Compute["External Compute Plane (Containers)"]
        API["FastAPI Modular Monolith<br/>(Control Plane)"]
        CEL["Celery Workers<br/>(Background Jobs)"]
        GO["Go Voice Gateway<br/>(MeowCaller Adapter)"]
    end

    subgraph Data["Data & State Layer"]
        PG[("PostgreSQL 16<br/>(Source of Truth)")]
        RD[("Redis 7<br/>(Session Meta, Cache, Locks, Broker)")]
    end

    subgraph AI["Configurable AI Providers (via Registry)"]
        STT["STT: Deepgram / AssemblyAI / Google"]
        LLM["LLM: Google Gemini / Groq"]
        TTS["TTS: Google / ElevenLabs / Cartesia / Deepgram"]
    end

    subgraph Ext["Marketplace & External Integrations"]
        ACC["Accommodation Partners"]
        TRN["Transport Suppliers"]
        ACT["Activities / Restaurants / Wellness"]
        PAY["Payment Providers (Isolated)"]
    end

    WEB & ADM --> DNS --> WAF --> CDN
    WA_MSG --> WK --> API
    WAF --> API
    WA_CALL --> GO
    GO <-->|Internal gRPC / WS Control & Audio Stream| API
    WEB <-->|WebSocket Chat / WebRTC Voice| API
    API <--> PG
    API <--> RD
    API <--> R2
    API --> CEL
    CEL <--> RD
    CEL <--> PG
    CEL <--> R2
    API --> STT & LLM & TTS
    API --> ACC & TRN & ACT & PAY
```

---

## 3. Component Communication & Data Flow

### 3.1 Multichannel Normalization
Every channel adapter (`website_chat`, `website_voice`, `whatsapp_message`, `whatsapp_voice`) normalizes incoming input into a typed `NormalizedChannelEvent`:

```json
{
  "event_id": "uuid",
  "customer_id": "uuid",
  "conversation_id": "uuid",
  "channel": "whatsapp_voice",
  "message_type": "audio",
  "language": "en",
  "content": "...",
  "metadata": {},
  "timestamp": "2026-12-24T18:50:00Z"
}
```

Because all channels resolve to the same `customer_id`, `conversation_id`, and `trip_id`, a traveller can start planning on the website in English, switch to WhatsApp in French or Arabic, and resume seamlessly without repeating context.

### 3.2 Real-Time Voice Streaming Pipeline
```
Audio In -> Bounded Buffer -> Streaming STT -> Turn/Barge-In Detection
         -> Agent Orchestrator -> Streaming LLM (with Tool Calling)
         -> Streaming TTS -> Bounded Buffer -> Audio Out
```
- **Session Affinity:** Active voice sessions stay pinned to the node that owns the media socket. Redis stores *session metadata and ownership* — never raw audio frames.
- **Admission Control:** Nodes stop accepting new voice sessions before saturation, protecting ongoing calls and offering graceful fallbacks (callback or chat).
- **Safe Provider Pinning:** Configuration changes are versioned. New sessions pick up the active version; live voice sessions stay on their initial providers unless an explicit safe failover is triggered.

### 3.3 AI Safety & Booking Integrity
- The LLM never accesses PostgreSQL, Redis, payment cards, or secret credentials directly.
- All actions run through typed Pydantic-validated domain tools with RBAC permission checks, execution timeouts, logging, and idempotency keys.
- Bookings follow a strict explicit state machine:
  `SEARCHED -> AVAILABILITY_VERIFIED -> CUSTOMER_APPROVED -> BOOKING_PENDING -> CONFIRMED` (plus `FAILED`, `EXPIRED`, `CANCEL_PENDING`, `CANCELLED`, `REFUND_PENDING`, `REFUNDED`).
- A booking is **never** marked `CONFIRMED` until the supplier or external provider confirms it.

---

## 4. Provider Registry Architecture

Located at `backend/app/modules/providers/`:

```
providers/
├── base.py            # Common base classes, ProviderCategory, HealthResult
├── capabilities.py    # Capability flags (streaming, tool_calling, languages, etc.)
├── registry.py        # Dynamic versioned registry with primary/fallback resolution
├── health.py          # Periodic and on-demand connectivity checks (Phase 2)
├── stt/               # deepgram.py, assemblyai.py, google.py (Phase 2)
├── tts/               # google.py, elevenlabs.py, cartesia.py, deepgram.py (Phase 2)
└── llm/               # google.py, groq.py (Phase 2)
```

- Credentials are stored as **secret references** (`secret_references` table), never plaintext API keys in PostgreSQL.
- The frontend never receives raw credentials.
- Configuration versions allow instant rollback and zero-downtime switching for new sessions.

---

## 5. Authentication & Authorization (RBAC)

- **Passwords:** Hashed with `bcrypt` / `argon2` (using `passlib[bcrypt]` or `bcrypt` directly in Phase 1).
- **Tokens:** Short-lived JWT Access Tokens (`15–30 min`) + rotatable Refresh Tokens (`7–30 days`) persisted by hash in the `sessions` table for server-side revocation.
- **Roles:**
  - `owner` — full platform control including billing, secrets, and destructive operations.
  - `admin` — manage providers, agents, suppliers, bookings, users, and settings.
  - `operator` — monitor conversations, intervene in human handoffs, manage bookings.
  - `support` — read/respond to customer conversations and view bookings.
  - `developer` — inspect provider configs, logs, traces, and health metrics.
  - `supplier` — scoped exclusively to their own supplier profile, services, and bookings.
  - `customer` — scoped exclusively to their own profile, trips, conversations, and bookings.
- **Backend Enforcement:** Every protected endpoint uses FastAPI dependencies (`require_permissions(...)`, `get_current_user`) — never relying on frontend hiding.
- **Audit Logging:** All administrative mutations emit structured records to `audit_logs` / `admin_audit_logs`.

---

## 6. Final Monorepo Structure

```text
MOROOVA/
├── apps/
│   ├── web/                       # Next.js customer website (CSS Modules)
│   └── admin/                     # Next.js admin dashboard (CSS Modules)
├── services/
│   └── whatsapp-voice/            # Go + MeowCaller isolated voice gateway
├── packages/
│   ├── shared-types/              # Shared TypeScript API/domain contracts
│   └── api-client/                # Typed fetch/WS client (Phase 3+)
├── backend/
│   ├── alembic/                   # Database migrations
│   ├── alembic.ini
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py                # FastAPI entrypoint
│       ├── core/                  # Config, security, logging, exceptions, middleware
│       ├── api/
│       │   └── v1/                # Versioned REST & WS routers
│       ├── infrastructure/
│       │   ├── database/          # SQLAlchemy engine, session, Base
│       │   ├── redis/             # Redis client & health
│       │   ├── storage/           # Storage abstraction (base, r2, local, factory)
│       │   ├── secrets/           # Secret provider abstraction (env/vault ref)
│       │   └── messaging/         # Notification/queue adapters (Phase 3+)
│       ├── modules/
│       │   ├── auth/              # Users, roles, permissions, sessions, JWT
│       │   ├── customers/         # Profiles, preferences, contacts, consents
│       │   ├── conversations/     # Conversations, messages, summaries, channels
│       │   ├── agent/             # Orchestrator, prompts, memory, tools (Phase 3)
│       │   ├── providers/         # Provider registry, capabilities, base interfaces
│       │   ├── speech/            # STT/TTS session abstractions (Phase 2/5)
│       │   ├── channels/          # Multichannel normalization (Phase 3/5)
│       │   ├── trips/             # Trips, itineraries, saved items
│       │   ├── suppliers/         # Suppliers, services, pricing, availability
│       │   ├── bookings/          # State machine, items, events, payments
│       │   ├── voice/             # Voice sessions, events, metrics
│       │   ├── notifications/     # Templates, deliveries
│       │   ├── admin/             # Settings, feature flags, audit logs
│       │   └── observability/     # Health, metrics, tracing helpers
│       └── workers/               # Celery app & background tasks
├── infrastructure/
│   ├── docker/
│   ├── nginx/
│   ├── monitoring/
│   └── cloudflare/                # Workers / Wrangler configs (Phase 1+)
├── tests/
│   └── backend/                   # Unit & integration tests
├── docs/                          # Architecture, Cloudflare, DB, Phase plans
├── docker-compose.yml
├── .env.example
└── README.md
```
