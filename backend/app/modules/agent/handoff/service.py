from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4


@dataclass
class HandoffTicket:
    customer_id: UUID
    conversation_id: UUID
    channel: str
    customer_request: str
    summary: str
    reason: str
    trip_snapshot: dict[str, Any] = field(default_factory=dict)
    attempted_actions: list[str] = field(default_factory=list)
    status: str = "pending"
    ticket_id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class HandoffService:
    """Builds structured human handoff tickets preserving full context."""

    @staticmethod
    def create_ticket(
        *,
        customer_id: UUID,
        conversation_id: UUID,
        channel: str,
        customer_request: str,
        summary: str,
        reason: str,
        trip_snapshot: dict[str, Any] | None = None,
        attempted_actions: list[str] | None = None,
    ) -> HandoffTicket:
        return HandoffTicket(
            customer_id=customer_id,
            conversation_id=conversation_id,
            channel=channel,
            customer_request=customer_request,
            summary=summary,
            reason=reason,
            trip_snapshot=trip_snapshot or {},
            attempted_actions=attempted_actions or [],
        )
