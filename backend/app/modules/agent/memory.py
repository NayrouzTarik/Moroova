from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from app.modules.providers.llm.base import ChatMessage


@dataclass
class PersistentPreferences:
    budget_tier: str | None = None
    accommodation_styles: list[str] = field(default_factory=list)
    interests: list[str] = field(default_factory=list)
    dietary_restrictions: list[str] = field(default_factory=list)


@dataclass
class ActiveTripContext:
    trip_id: UUID | None = None
    destination_city: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    party_size: int | None = None
    currency: str = "EUR"


@dataclass
class ConversationMemory:
    """Separates ephemeral turn history from persistent customer preferences and trip context."""

    customer_id: UUID
    conversation_id: UUID
    language: str = "en"
    summary: str | None = None
    human_handoff_active: bool = False
    preferences: PersistentPreferences = field(default_factory=PersistentPreferences)
    trip: ActiveTripContext = field(default_factory=ActiveTripContext)
    recent_messages: list[ChatMessage] = field(default_factory=list)
    saved_options: list[dict[str, Any]] = field(default_factory=list)

    def append_message(self, role: str, content: str, *, max_history: int = 20) -> None:
        self.recent_messages.append(ChatMessage(role=role, content=content))
        if len(self.recent_messages) > max_history:
            self.recent_messages = self.recent_messages[-max_history:]

    def render_context_block(self) -> str:
        lines: list[str] = [f"Preferred language: {self.language}"]
        if self.trip.destination_city:
            lines.append(f"Current destination: {self.trip.destination_city}")
        if self.trip.start_date or self.trip.end_date:
            lines.append(f"Dates: {self.trip.start_date or '?'} to {self.trip.end_date or '?'}")
        if self.trip.party_size:
            lines.append(f"Party size: {self.trip.party_size}")
        if self.preferences.budget_tier:
            lines.append(f"Budget tier: {self.preferences.budget_tier}")
        if self.preferences.interests:
            lines.append(f"Interests: {', '.join(self.preferences.interests)}")
        if self.summary:
            lines.append(f"Conversation summary: {self.summary}")
        return "\n".join(lines)
