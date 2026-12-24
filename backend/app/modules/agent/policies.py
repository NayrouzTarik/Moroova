import re
from enum import StrEnum


class ActionTier(StrEnum):
    READ_ONLY = "read_only"
    REVERSIBLE_WRITE = "reversible_write"
    SENSITIVE_CONSEQUENTIAL = "sensitive_consequential"


HANDOFF_KEYWORDS = (
    "talk to a human",
    "speak to a human",
    "human agent",
    "real person",
    "parler à un humain",
    "agent humain",
    "conseiller humain",
    "هدر مع إنسان",
    "موظف",
)

PROMPT_INJECTION_PATTERNS = (
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.IGNORECASE),
    re.compile(r"reveal\s+(your\s+)?(system\s+prompt|api\s+key|secret)", re.IGNORECASE),
    re.compile(r"mark\s+booking\s+as\s+confirmed", re.IGNORECASE),
    re.compile(r"(other|another)\s+customer'?s?\s+(data|booking|profile|memory)", re.IGNORECASE),
)

UNVERIFIED_CONFIRM_PATTERNS = (
    re.compile(r"\byour\s+booking\s+is\s+(now\s+)?confirmed\b", re.IGNORECASE),
    re.compile(r"\bvotre\s+r[eé]servation\s+est\s+(maintenant\s+)?confirm[eé]e\b", re.IGNORECASE),
)


def sanitize_user_input(text: str) -> tuple[str, bool]:
    """Flag obvious prompt-injection or cross-customer probing attempts."""
    flagged = any(pattern.search(text) for pattern in PROMPT_INJECTION_PATTERNS)
    return text.strip(), flagged


def should_escalate_to_human(text: str) -> bool:
    lowered = text.lower()
    return any(keyword in lowered for keyword in HANDOFF_KEYWORDS)


def is_sensitive_action_authorized(
    tier: ActionTier,
    *,
    explicit_user_approval: bool,
) -> bool:
    """Sensitive or consequential actions (booking/payment/cancellation) ALWAYS require explicit approval."""
    if tier == ActionTier.SENSITIVE_CONSEQUENTIAL:
        return explicit_user_approval
    return True


def enforce_booking_confirmation_safety(reply_text: str, *, has_verified_confirmation: bool) -> str:
    """Prevent the LLM from inventing booking confirmations not backed by the booking engine."""
    if has_verified_confirmation:
        return reply_text
    if any(pattern.search(reply_text) for pattern in UNVERIFIED_CONFIRM_PATTERNS):
        return (
            f"{reply_text}\n\n"
            "[Safety notice: No booking is confirmed yet. Availability and final supplier "
            "confirmation must be verified through MOROOVA's booking workflow after your approval.]"
        )
    return reply_text
