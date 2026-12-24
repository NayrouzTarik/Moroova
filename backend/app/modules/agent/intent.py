import re
from dataclasses import dataclass, field
from enum import StrEnum


class IntentCategory(StrEnum):
    GENERAL_CONVERSATION = "general_conversation"
    DISCOVER_MOROCCO = "discover_morocco"
    DESTINATION_INFO = "destination_info"
    TRIP_PLANNING = "trip_planning"
    ITINERARY_CREATION = "itinerary_creation"
    ACCOMMODATION_SEARCH = "accommodation_search"
    TRANSPORT_SEARCH = "transport_search"
    ACTIVITIES_EXCURSIONS = "activities_excursions"
    RESTAURANT_DISCOVERY = "restaurant_discovery"
    WELLNESS_EXPERIENCES = "wellness_experiences"
    BUDGET_ESTIMATION = "budget_estimation"
    BOOKING_INQUIRY = "booking_inquiry"
    EXISTING_BOOKING_ASSISTANCE = "existing_booking_assistance"
    BOOKING_CANCELLATION = "booking_cancellation"
    TRAVEL_INFORMATION = "travel_information"
    CUSTOMER_PREFERENCES = "customer_preferences"
    HUMAN_ASSISTANCE = "human_assistance"


_INTENT_RULES: list[tuple[IntentCategory, re.Pattern[str]]] = [
    (
        IntentCategory.HUMAN_ASSISTANCE,
        re.compile(r"\b(human|real person|operator|agent humain|conseiller|موظف|إنسان)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.BOOKING_CANCELLATION,
        re.compile(r"\b(cancel|refund|annuler|rembours|إلغاء|نلغي)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.EXISTING_BOOKING_ASSISTANCE,
        re.compile(r"\b(my booking|reservation status|ma r[eé]servation|حجزي)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.BOOKING_INQUIRY,
        re.compile(r"\b(book|reserve|r[eé]server|confirm|حجز|نحجز|bghit nreserve)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.ACCOMMODATION_SEARCH,
        re.compile(r"\b(riad|hotel|h[oô]tel|stay|accommodation|lodging|فندق|رياض|villa|camp)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.TRANSPORT_SEARCH,
        re.compile(r"\b(transport|driver|transfer|airport|chauffeur|car|train|voiture|نقل|مطار|طوموبيل)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.ACTIVITIES_EXCURSIONS,
        re.compile(r"\b(excursion|desert|camel|quad|tour|activity|activities|sahara|atlas|نشاط|صحراء|رحلة)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.RESTAURANT_DISCOVERY,
        re.compile(r"\b(restaurant|food|eat|dinner|lunch|tagine|cuisine|مطعم|أكل|ماكلة)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.WELLNESS_EXPERIENCES,
        re.compile(r"\b(hammam|spa|massage|wellness|حمام|سبا)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.BUDGET_ESTIMATION,
        re.compile(r"\b(budget|cost|price|how much|combien|prix|ثمن|ميزانية|شحال)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.ITINERARY_CREATION,
        re.compile(r"\b(itinerary|schedule|day by day|itin[eé]raire|programme|برنامج)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.TRIP_PLANNING,
        re.compile(r"\b(plan|days in|weekend|trip|voyage|sejour|s[eé]jour|سفر|رحلة)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.CUSTOMER_PREFERENCES,
        re.compile(r"\b(i prefer|i like|allergic|vegetarian|halal|preference|préfère|كنفضل)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.DESTINATION_INFO,
        re.compile(r"\b(marrakech|fes|fès|chefchaouen|essaouira|rabat|casablanca|tangier|tanger|agadir|merzouga)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.DISCOVER_MOROCCO,
        re.compile(r"\b(discover|recommend|where to go|best places|d[eé]couvrir|مغرب|المغرب)\b", re.IGNORECASE),
    ),
    (
        IntentCategory.TRAVEL_INFORMATION,
        re.compile(r"\b(visa|weather|currency|dirham|safety|sim card|m[eé]t[eé]o|فيزا|طقس)\b", re.IGNORECASE),
    ),
]

_ARABIC_SCRIPT_RE = re.compile(r"[\u0600-\u06FF]")
_DARIJA_LATIN_MARKERS = re.compile(
    r"\b(salam|labas|bghit|ch7al|shhal|wach|fin|dyal|mzyan|bzaf|khoya|khti|marrakch|3afak|nreserve)\b",
    re.IGNORECASE,
)
_DARIJA_ARABIC_MARKERS = re.compile(r"(بغيت|شحال|واش|فين|ديال|مزيان|بزاف|عافاك|لاباس)")
_FRENCH_MARKERS = re.compile(
    r"\b(bonjour|salut|merci|voudrais|voyage|hôtel|réserver|combien|avec|pour|dans|weekend|semaine|itinéraire|un|une|le|la|les)\b|\sà\s",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class IntentClassification:
    primary_intent: IntentCategory
    all_intents: list[IntentCategory] = field(default_factory=list)
    detected_language: str = "en"
    is_code_switched: bool = False
    requires_multi_step_planning: bool = False


def detect_language(text: str, *, fallback: str = "en") -> tuple[str, bool]:
    """Lightweight deterministic language detector supporting en, fr, ar, ary, and code-switching."""
    has_arabic = bool(_ARABIC_SCRIPT_RE.search(text))
    has_darija_ar = bool(_DARIJA_ARABIC_MARKERS.search(text))
    has_darija_lat = bool(_DARIJA_LATIN_MARKERS.search(text))
    has_french = bool(_FRENCH_MARKERS.search(text))

    if has_darija_ar:
        return "ary", has_french
    if has_arabic:
        return "ar", has_french
    if has_darija_lat and has_french:
        return "ary", True
    if has_darija_lat:
        return "ary", False
    if has_french:
        return "fr", False
    return fallback, False


def classify_intents(text: str, *, fallback_language: str = "en") -> IntentClassification:
    matched: list[IntentCategory] = []
    for category, pattern in _INTENT_RULES:
        if pattern.search(text):
            matched.append(category)

    if not matched:
        matched = [IntentCategory.GENERAL_CONVERSATION]

    detected_lang, is_code_switched = detect_language(text, fallback=fallback_language)
    multi_step = len(matched) >= 2 and IntentCategory.HUMAN_ASSISTANCE not in matched

    return IntentClassification(
        primary_intent=matched[0],
        all_intents=matched,
        detected_language=detected_lang,
        is_code_switched=is_code_switched,
        requires_multi_step_planning=multi_step,
    )
