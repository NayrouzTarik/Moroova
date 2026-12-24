# MOROOVA — Cloudflare-First Infrastructure & Deployment Blueprint

This document covers the Cloudflare-first edge, networking, security, storage, and hybrid compute deployment strategy.

---

## 1. Cloudflare Architecture Diagram

```mermaid
flowchart LR
    subgraph Users["Global Travellers & Operators"]
        U_WEB["Traveller Browser"]
        U_ADM["Admin Browser"]
        U_WA["WhatsApp User"]
    end

    subgraph Edge["Cloudflare Edge"]
        DNS["Cloudflare DNS (Full Strict TLS)"]
        WAF["WAF + DDoS + Bot Mgmt + Rate Limit"]
        ACCESS["Cloudflare Access (Zero Trust)<br/>for admin.* & internal tools"]
        WORKER["Cloudflare Worker<br/>(Webhooks, Edge Validation, Routing)"]
        PAGES_WEB["Next.js Web<br/>(OpenNext on Workers)"]
        PAGES_ADM["Next.js Admin<br/>(OpenNext on Workers)"]
        R2_PUB["R2 Public Bucket<br/>(assets.moroova.ma)"]
        R2_PRIV["R2 Private Bucket<br/>(Signed URLs only)"]
    end

    subgraph Origin["Container Compute (Fly.io / Railway / Hetzner / AWS)"]
        TUNNEL["Cloudflare Tunnel / Origin Firewall"]
        API["FastAPI Backend Cluster"]
        CEL["Celery Workers"]
        GO_GW["Go WhatsApp Voice Gateway<br/>(Direct TLS/UDP as required)"]
        PG[("Managed PostgreSQL")]
        RD[("Managed Redis")]
    end

    U_WEB --> DNS --> WAF --> PAGES_WEB
    U_ADM --> DNS --> ACCESS --> PAGES_ADM
    U_WEB --> WAF --> R2_PUB
    U_WA --> WORKER --> TUNNEL --> API
    PAGES_WEB --> WAF --> TUNNEL --> API
    PAGES_ADM --> ACCESS --> TUNNEL --> API
    U_WA -.->|Call / Media| GO_GW
    GO_GW <--> API
    API <--> PG & RD & R2_PRIV & R2_PUB
    CEL <--> PG & RD & R2_PRIV
```

---

## 2. Service Placement Matrix

### Runs ON Cloudflare
| Service | Role | Notes |
| --- | --- | --- |
| **Cloudflare DNS** | Authoritative DNS, SSL/TLS (`Full (strict)`) | Separate records per env (`dev`, `staging`, `prod`) |
| **CDN & Cache Rules** | Static assets, destination media, public catalog | **Never** cache `/api/v1/auth/*`, conversations, bookings, or payments |
| **WAF / DDoS / Rate Limiting** | Edge abuse protection, security headers | Backend independently enforces auth, RBAC, and validation |
| **Cloudflare Access** | Zero Trust gate on `admin.*` and monitoring UI | Defense-in-depth before FastAPI RBAC |
| **Cloudflare R2** | Primary S3-compatible object storage | Private by default; public bucket only for approved media |
| **Cloudflare Workers** | Lightweight webhook ingestion, URL signing, redirects | Not used for FastAPI, long AI orchestration, or raw audio |
| **Next.js Frontends** | `apps/web` & `apps/admin` via OpenNext adapter | Compatibility verified per release (SSR, headers, middleware) |

### Runs on External Container Compute
| Service | Why External |
| --- | --- |
| **FastAPI Backend** | Python ecosystem (SQLAlchemy, Pydantic, AI SDKs, WebSockets, streaming) |
| **Celery Workers** | Long-running background jobs, PDFs, reconciliation, scheduled tasks |
| **Go Voice Gateway (MeowCaller)** | Persistent WhatsApp voice socket, bounded low-latency audio streaming |
| **PostgreSQL 16** | Managed relational source of truth with PITR & connection pooling |
| **Redis 7** | Temporary session metadata, distributed locks, rate-limit counters, Celery broker |

---

## 3. Origin Connectivity Strategy

- Origin servers are **never directly exposed** to arbitrary public internet traffic.
- Recommended options (portable):
  1. **Cloudflare Tunnel (`cloudflared`)** for private admin services, internal observability tools, and outbound-only origin connectivity to FastAPI.
  2. **Authenticated Origin Pulls + Strict IP Allowlist** (Cloudflare IP ranges only) if using a cloud load balancer.
- WebSockets work seamlessly through Cloudflare proxy for chat control. For real-time **WebRTC media** (UDP), `voice.moroova.ma` should be **DNS-only** (grey-clouded) or backed by a dedicated TURN/SFU media gateway so UDP traffic is not proxied through ordinary HTTP CDN edges.

---

## 4. DNS & Subdomain Structure

Replace `moroova.example` with the final production domain:

| Subdomain | Target | Proxy Mode | Purpose |
| --- | --- | --- | --- |
| `www.moroova.example` | Next.js Web (Workers / OpenNext) | Proxied | Public customer website |
| `admin.moroova.example` | Next.js Admin + CF Access | Proxied | Internal operations dashboard |
| `api.moroova.example` | FastAPI Backend (via Tunnel / LB) | Proxied | Versioned REST API & chat WS |
| `webhooks.moroova.example` | Cloudflare Worker | Proxied | Signature verification & fan-out |
| `voice.moroova.example` | Voice Media Gateway / SFU | DNS-only / Dedicated | WebRTC & Go voice gateway signaling |
| `assets.moroova.example` | R2 Public Bucket | Proxied + Cached | Public destination & supplier photos |
| `media.moroova.example` | Signed URL Worker -> R2 Private | Proxied (No Cache) | Authorized private documents/audio |

Staging uses `staging.` prefixes (e.g., `staging-api.moroova.example`, `staging.moroova.example`).

---

## 5. R2 Bucket Strategy

Separate buckets per environment and sensitivity level:

- `moroova-dev-public` / `moroova-dev-private` (or local MinIO in Docker Compose)
- `moroova-staging-public` / `moroova-staging-private`
- `moroova-prod-public` — destination photos, supplier gallery, activity images (served via `assets.*` with long immutable cache headers)
- `moroova-prod-private` — customer documents, generated itinerary PDFs, authorized voice recordings (accessed **only** via short-lived presigned URLs)

Object key convention:
`{domain}/{entity_id}/{yyyy}/{mm}/{uuid}.{ext}`

Lifecycle policies:
- Authorized voice recordings: auto-expire per retention policy (default 30 days unless legally required otherwise).
- Temporary exports: auto-expire after 7 days.

---

## 6. Frontend Deployment Compatibility (Next.js on Cloudflare)

Both `apps/web` and `apps/admin` are evaluated against `@opennextjs/cloudflare` (Workers runtime):
- Avoid Node-only native addons inside Server Components / Route Handlers.
- Use `fetch`-based typed API clients pointing to `NEXT_PUBLIC_API_URL`.
- Real-time chat/voice WebSockets connect directly to `NEXT_PUBLIC_WS_URL` (`api.*` / `voice.*`), not through Next.js Route Handlers.
- Keep `images.unoptimized` or use Cloudflare Images / R2 resized variants so image optimization works portably.

---

## 7. Secrets & Environment Management

- **Zero secrets in Git** or frontend bundles (`NEXT_PUBLIC_*` contains only public URLs/flags).
- **Development:** `.env` (gitignored, copied from `.env.example`) + mock AI keys or personal dev keys.
- **Staging / Production:**
  - Cloudflare Workers/Pages: Wrangler encrypted secrets (`wrangler secret put`).
  - Container compute: Platform secret manager / Vault injected at runtime.
  - AI Provider API keys: Stored as **references** in PostgreSQL (`secret_references`), resolved at runtime by `infrastructure/secrets/` adapter.

---

## 8. Deployment Pipeline (CI/CD)

Five independent pipelines triggered by path filters:
1. `apps/web/**` → lint → typecheck → build → OpenNext deploy → smoke check.
2. `apps/admin/**` → lint → typecheck → build → OpenNext deploy → smoke check.
3. `backend/**` → ruff/format → mypy/lint → pytest (unit + integration) → Docker build → Alembic migration check → container deploy → `/api/v1/health/ready` check → rollback on failure.
4. `services/whatsapp-voice/**` → `go vet` → `go test` → Docker build → rolling drain-aware deploy.
5. `infrastructure/cloudflare/**` → `wrangler deploy --dry-run` → deploy.

---

## 9. Cost & Scaling Considerations

- **Early stage:** Cloudflare Free/Pro + R2 (zero egress fees!) drastically cuts image/media bandwidth costs compared to S3.
- **Scaling bottleneck awareness:**
  - R2 handles high static read concurrency effortlessly.
  - FastAPI scales horizontally behind a load balancer once stateless (all session state lives in PostgreSQL/Redis).
  - Voice concurrency is governed by **both** server resources and external STT/TTS/LLM rate limits plus WhatsApp account-level limits. Test progressively (5 → 10 → 25 → 50 → 100 sessions) before claiming capacity.
