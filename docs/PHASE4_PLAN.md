# MOROOVA — Phase 4 Implementation Plan (Public Website & Customer Experience)

## Goal
Transform `apps/web` from a Phase 1 shell into a complete, responsive, production-oriented Next.js + CSS Modules customer application connected directly to the live Phase 1–3 FastAPI backend (`/api/v1`).

## Reused Backend Contracts (Verified via `/api/v1/openapi.json`)
- Auth: `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me`
- Conversations: `POST/GET /conversations`, `GET /conversations/{id}`, `POST /conversations/{id}/cancel`, `GET/POST /conversations/{id}/messages`
- Trips: `POST/GET /trips`, `GET/PATCH /trips/{id}`, `POST /trips/{id}/itinerary`
- Memory: `GET /customers/me/memory`, `PATCH /customers/me/preferences`, `DELETE /customers/me/memory`

## Routes Implemented
- `/` — Immersive Morocco homepage with hero search/voice entry, destinations, experiences, how it works, curated sample itineraries, trust & human support, footer.
- `/concierge` — 3-panel adaptive desktop / conversation-first mobile AI workspace (left: trips & conversations, center: live chat composer + cancellation, right: contextual destination/itinerary/map panels).
- `/destinations` & `/destinations/[slug]` — Destination discovery with search & region filters + factual curated detail pages.
- `/experiences` & `/experiences/[slug]` — Experience discovery with category filters + detail pages explicitly distinguishing informational vs indicative vs confirmed booking modes.
- `/my-trips` & `/my-trips/[tripId]` — Authenticated trip list, creation, editing, and draft itinerary timeline generation.
- `/login` & `/register` — Customer authentication backed by real FastAPI JWT endpoints.

## Honest Integration Boundaries
- **Live Voice (`VoicePanel`):** Microphone permission check + clean UI states, clearly marked unavailable until Phase 5 WebRTC/Go media gateway is implemented (no fake browser speech synthesis).
- **Interactive Map (`MapPanel`):** Structured coordinate-ready boundary with curated destination pins and route overview placeholder (no invented coordinates/live routing API keys exposed).
- **Imagery:** Uses clean typographic/gradient architectural destination cards without unverified hotlinked stock photos until authorized R2 media assets are uploaded.
