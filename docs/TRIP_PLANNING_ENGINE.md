# MOROOVA — Trip Planning Engine

Implemented in `backend/app/modules/agent/planning.py`:
- **`TripPlan`**: Typed Pydantic model holding title, destinations, dates, duration, travelers, budget, currency, interests, preferences, constraints, and status.
- **`TripPlanningEngine.missing_fields(plan)`**: Computes only missing essentials so the concierge never re-asks known facts.
- **`apply_patch` / `add_destination` / `remove_destination`**: Supports natural iterative changes without rebuilding the trip.
- **`build_sample_itinerary(plan)`**: Produces structured `ItineraryDayDraft` items explicitly marked `curated_phase3_sample` (never fabricating live availability or pricing).

REST API: `POST/GET /api/v1/trips`, `GET/PATCH /api/v1/trips/{trip_id}`, `POST /api/v1/trips/{trip_id}/itinerary`.
