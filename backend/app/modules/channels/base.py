from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class ChannelType(StrEnum):
    WEBSITE_CHAT = "website_chat"
    WEBSITE_VOICE = "website_voice"
    WHATSAPP_MESSAGE = "whatsapp_message"
    WHATSAPP_VOICE = "whatsapp_voice"


class MessageType(StrEnum):
    TEXT = "text"
    AUDIO = "audio"
    IMAGE = "image"
    DOCUMENT = "document"
    SYSTEM = "system"


class NormalizedChannelEvent(BaseModel):
    """Unified internal event format shared across web chat, web voice, and WhatsApp."""

    event_id: UUID = Field(default_factory=uuid4)
    customer_id: UUID
    conversation_id: UUID
    channel: ChannelType
    message_type: MessageType = MessageType.TEXT
    language: str = Field(default="en", max_length=10)
    content: str = Field(min_length=1, max_length=8000)
    metadata: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
