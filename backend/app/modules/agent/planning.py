from typing import Any

from pydantic import BaseModel, Field


class ItineraryItemDraft(BaseModel):
    time_slot: str  # morning, afternoon, evening
    title: str
    category: str  # destination, accommodation, activity, restaurant, transport, wellness
    city: str
    notes: str = ""
    data_source: str = "curated_phase3_sample"


class ItineraryDayDraft(BaseModel):
    day_number: int = Field(ge=1)
    city: str
    theme: str
    items: list[ItineraryItemDraft] = Field(default_factory=list)


class TripPlan(BaseModel):
    title: str = "Morocco Adventure"
    destinations: list[str] = Field(default_factory=list)
    start_date: str | None = None
    end_date: str | None = None
    duration_days: int | None = Field(default=None, ge=1, le=90)
    travelers: int | None = Field(default=None, ge=1, le=50)
    budget_amount: float | None = Field(default=None, ge=0)
    currency: str = "EUR"
    interests: list[str] = Field(default_factory=list)
    accommodation_preferences: list[str] = Field(default_factory=list)
    transportation_preferences: list[str] = Field(default_factory=list)
    activity_preferences: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    status: str = "draft"


_CITY_THEMES: dict[str, list[tuple[str, str, str]]] = {
    "marrakech": [
        ("morning", "Explore the historic Medina & souks", "destination"),
        ("afternoon", "Optional hammam & spa session", "wellness"),
        ("evening", "Dinner near Jemaa el-Fnaa (booking not yet made)", "restaurant"),
    ],
    "merzouga": [
        ("morning", "Private transfer toward Erg Chebbi dunes", "transport"),
        ("afternoon", "Sunset camel trek in the Sahara", "activity"),
        ("evening", "Overnight desert camp experience (availability unverified)", "accommodation"),
    ],
    "fes": [
        ("morning", "Guided walk in Fes el-Bali", "destination"),
        ("afternoon", "Visit traditional artisan quarters", "activity"),
        ("evening", "Traditional Moroccan tasting dinner", "restaurant"),
    ],
    "chefchaouen": [
        ("morning", "Walk through the Blue Medina", "destination"),
        ("afternoon", "Rif Mountain viewpoint hike", "activity"),
        ("evening", "Relaxed local terrace dinner", "restaurant"),
    ],
    "essaouira": [
        ("morning", "Coastal ramparts & fishing port walk", "destination"),
        ("afternoon", "Optional surf or kitesurf session", "activity"),
        ("evening", "Fresh coastal seafood dinner", "restaurant"),
    ],
}


class TripPlanningEngine:
    """Structured planning helper that never fabricates availability, prices, or confirmations."""

    @staticmethod
    def missing_fields(plan: TripPlan) -> list[str]:
        missing: list[str] = []
        if not plan.destinations:
            missing.append("destinations")
        if not plan.start_date and not plan.duration_days:
            missing.append("dates_or_duration")
        if not plan.travelers:
            missing.append("travelers")
        if plan.budget_amount is None:
            missing.append("budget")
        return missing

    @staticmethod
    def apply_patch(plan: TripPlan, updates: dict[str, Any]) -> TripPlan:
        data = plan.model_dump()
        for key, value in updates.items():
            if key in data and value is not None:
                data[key] = value
        return TripPlan.model_validate(data)

    @staticmethod
    def add_destination(plan: TripPlan, city: str) -> TripPlan:
        normalized = city.strip()
        if normalized and normalized.lower() not in {d.lower() for d in plan.destinations}:
            plan.destinations.append(normalized)
        return plan

    @staticmethod
    def remove_destination(plan: TripPlan, city: str) -> TripPlan:
        target = city.strip().lower()
        plan.destinations = [d for d in plan.destinations if d.lower() != target]
        return plan

    @staticmethod
    def build_sample_itinerary(plan: TripPlan) -> list[ItineraryDayDraft]:
        cities = plan.destinations or ["Marrakech"]
        days = plan.duration_days or max(len(cities), 3)
        itinerary: list[ItineraryDayDraft] = []
        for idx in range(days):
            city = cities[idx % len(cities)]
            templates = _CITY_THEMES.get(
                city.lower(),
                [
                    ("morning", f"Discover {city} highlights", "destination"),
                    ("afternoon", f"Local cultural experience in {city}", "activity"),
                    ("evening", f"Dinner recommendation in {city}", "restaurant"),
                ],
            )
            itinerary.append(
                ItineraryDayDraft(
                    day_number=idx + 1,
                    city=city,
                    theme=f"Day {idx + 1} in {city}",
                    items=[
                        ItineraryItemDraft(
                            time_slot=slot,
                            title=title,
                            category=category,
                            city=city,
                            notes="Sample suggestion only — verify live availability & pricing before booking.",
                        )
                        for slot, title, category in templates
                    ],
                )
            )
        return itinerary
