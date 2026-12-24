from abc import abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any

from app.modules.providers.base import BaseProviderAdapter, ProviderCategory


@dataclass(frozen=True)
class ChatMessage:
    role: str  # "system", "user", "assistant", "tool"
    content: str
    name: str | None = None
    tool_call_id: str | None = None


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    parameters_schema: dict[str, Any]


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: dict[str, Any]


@dataclass(frozen=True)
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


@dataclass(frozen=True)
class LLMRequest:
    messages: list[ChatMessage]
    model: str | None = None
    temperature: float = 0.3
    max_tokens: int = 1024
    tools: list[ToolDefinition] = field(default_factory=list)
    response_json_schema: dict[str, Any] | None = None
    timeout_seconds: float = 45.0


@dataclass(frozen=True)
class LLMResponse:
    content: str
    tool_calls: list[ToolCall] = field(default_factory=list)
    usage: TokenUsage = field(default_factory=TokenUsage)
    provider_slug: str = ""
    model: str = ""
    finish_reason: str | None = None


@dataclass(frozen=True)
class LLMChunk:
    delta_text: str
    finish_reason: str | None = None


class LLMAdapter(BaseProviderAdapter):
    """Common Large Language Model interface."""

    category: ProviderCategory = ProviderCategory.LLM

    @abstractmethod
    async def generate(self, request: LLMRequest) -> LLMResponse:
        raise NotImplementedError

    async def stream_generate(self, request: LLMRequest) -> AsyncIterator[LLMChunk]:
        response = await self.generate(request)
        yield LLMChunk(delta_text=response.content, finish_reason=response.finish_reason or "stop")
