from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from app.modules.channels.base import ChannelType


class CreateConversationRequest(BaseModel):
    channel: ChannelType = ChannelType.WEBSITE_CHAT
    language: str = Field(default="en", max_length=10)


class SendMessageRequest(BaseModel):
    content: str = Field(min_length=1, max_length=8000)
    channel: ChannelType = ChannelType.WEBSITE_CHAT
    language: str | None = Field(default=None, max_length=10)


class ConversationResponse(BaseModel):
    id: UUID
    customer_id: UUID
    primary_channel: str
    language: str
    status: str
    human_handoff_active: bool
    created_at: datetime


class MessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    sender_type: str
    channel: str
    content: str
    language: str | None
    created_at: datetime


class SendMessageResponse(BaseModel):
    customer_message: MessageResponse
    assistant_message: MessageResponse
    escalated_to_human: bool
    provider_slug: str | None = None
    model: str | None = None
    tool_actions: list[dict[str, Any]] = Field(default_factory=list)
