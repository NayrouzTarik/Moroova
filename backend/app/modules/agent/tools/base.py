import asyncio
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ValidationError

from app.modules.providers.llm.base import ToolDefinition

logger = logging.getLogger("moroova.agent.tools")


@dataclass(frozen=True)
class ToolExecutionContext:
    customer_id: UUID
    conversation_id: UUID
    language: str
    granted_permissions: frozenset[str] = field(default_factory=frozenset)
    idempotency_key: str | None = None


@dataclass(frozen=True)
class ToolExecutionResult:
    tool_name: str
    success: bool
    data: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    has_verified_booking_confirmation: bool = False


class AgentTool(ABC):
    """Typed, permission-checked tool interface callable by the AI orchestrator.

    The LLM never accesses PostgreSQL, Redis, secrets, or payment systems directly.
    """

    name: str
    description: str
    input_schema: type[BaseModel]
    required_permission: str | None = None
    timeout_seconds: float = 10.0

    def to_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name=self.name,
            description=self.description,
            parameters_schema=self.input_schema.model_json_schema(),
        )

    @abstractmethod
    async def execute(self, params: BaseModel, context: ToolExecutionContext) -> ToolExecutionResult:
        raise NotImplementedError


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, AgentTool] = {}

    def register(self, tool: AgentTool) -> None:
        self._tools[tool.name] = tool

    def list_definitions(self) -> list[ToolDefinition]:
        return [tool.to_definition() for tool in self._tools.values()]

    async def execute(
        self,
        name: str,
        raw_arguments: dict[str, Any],
        context: ToolExecutionContext,
    ) -> ToolExecutionResult:
        tool = self._tools.get(name)
        if tool is None:
            return ToolExecutionResult(tool_name=name, success=False, error=f"Unknown tool '{name}'.")

        if tool.required_permission and tool.required_permission not in context.granted_permissions:
            logger.warning("Tool permission denied: tool=%s customer=%s", name, context.customer_id)
            return ToolExecutionResult(
                tool_name=name,
                success=False,
                error=f"Permission '{tool.required_permission}' required for tool '{name}'.",
            )

        try:
            validated = tool.input_schema.model_validate(raw_arguments)
        except ValidationError as exc:
            return ToolExecutionResult(
                tool_name=name,
                success=False,
                error=f"Invalid tool arguments: {exc.error_count()} validation error(s).",
            )

        try:
            result = await asyncio.wait_for(
                tool.execute(validated, context),
                timeout=tool.timeout_seconds,
            )
            logger.info("Tool executed: tool=%s success=%s", name, result.success)
            return result
        except asyncio.TimeoutError:
            return ToolExecutionResult(
                tool_name=name,
                success=False,
                error=f"Tool '{name}' timed out after {tool.timeout_seconds}s.",
            )
