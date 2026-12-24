import json
import logging
from dataclasses import dataclass, field

from app.modules.agent.memory import ConversationMemory
from app.modules.agent.policies import (
    enforce_booking_confirmation_safety,
    sanitize_user_input,
    should_escalate_to_human,
)
from app.modules.agent.prompts.concierge import build_system_prompt
from app.modules.agent.tools.base import ToolExecutionContext, ToolExecutionResult, ToolRegistry
from app.modules.channels.base import NormalizedChannelEvent
from app.modules.providers.base import ProviderCategory
from app.modules.providers.exceptions import ProviderError
from app.modules.providers.llm.base import ChatMessage, LLMAdapter, LLMRequest
from app.modules.providers.registry import ProviderRegistry, provider_registry

logger = logging.getLogger("moroova.agent.orchestrator")


@dataclass(frozen=True)
class AgentTurnResult:
    reply_text: str
    language: str
    provider_slug: str | None = None
    model: str | None = None
    tool_results: list[ToolExecutionResult] = field(default_factory=list)
    escalated_to_human: bool = False
    prompt_injection_flagged: bool = False


class ConciergeOrchestrator:
    """Central AI concierge orchestrator independent of any specific LLM vendor."""

    def __init__(
        self,
        *,
        registry: ProviderRegistry | None = None,
        max_tool_steps: int = 4,
    ) -> None:
        self._registry = registry or provider_registry
        self._max_tool_steps = max_tool_steps

    async def handle_event(
        self,
        event: NormalizedChannelEvent,
        *,
        memory: ConversationMemory,
        tool_registry: ToolRegistry,
        granted_permissions: frozenset[str] = frozenset({"trip:write"}),
    ) -> AgentTurnResult:
        cleaned_text, injection_flagged = sanitize_user_input(event.content)
        memory.language = event.language or memory.language
        memory.append_message("user", cleaned_text)

        if should_escalate_to_human(cleaned_text):
            memory.human_handoff_active = True
            handoff_reply = (
                "I'm connecting you with a MOROOVA travel specialist who will take over shortly. "
                "Your trip context has been preserved so you won't need to repeat anything."
            )
            memory.append_message("assistant", handoff_reply)
            return AgentTurnResult(
                reply_text=handoff_reply,
                language=memory.language,
                escalated_to_human=True,
                prompt_injection_flagged=injection_flagged,
            )

        registered = self._registry.resolve(
            ProviderCategory.LLM,
            language=memory.language,
        ) or self._registry.resolve(ProviderCategory.LLM)
        if registered is None or not isinstance(registered.adapter, LLMAdapter):
            fallback_msg = (
                "Our AI concierge is temporarily unavailable while providers are being configured. "
                "Please try again shortly or request a human specialist."
            )
            return AgentTurnResult(
                reply_text=fallback_msg,
                language=memory.language,
                prompt_injection_flagged=injection_flagged,
            )

        adapter: LLMAdapter = registered.adapter
        system_prompt = build_system_prompt(memory.language, memory.render_context_block())
        working_messages: list[ChatMessage] = [
            ChatMessage(role="system", content=system_prompt),
            *memory.recent_messages,
        ]
        tool_defs = tool_registry.list_definitions()
        tool_results: list[ToolExecutionResult] = []
        has_verified_confirmation = False
        used_model = ""
        final_text = ""

        exec_ctx = ToolExecutionContext(
            customer_id=event.customer_id,
            conversation_id=event.conversation_id,
            language=memory.language,
            granted_permissions=granted_permissions,
        )

        try:
            for _step in range(self._max_tool_steps):
                response = await adapter.generate(
                    LLMRequest(messages=working_messages, tools=tool_defs)
                )
                used_model = response.model
                if not response.tool_calls:
                    final_text = response.content
                    break

                for tc in response.tool_calls:
                    result = await tool_registry.execute(tc.name, tc.arguments, exec_ctx)
                    tool_results.append(result)
                    if result.has_verified_booking_confirmation:
                        has_verified_confirmation = True
                    working_messages.append(
                        ChatMessage(
                            role="tool",
                            name=tc.name,
                            tool_call_id=tc.id,
                            content=json.dumps(
                                {"success": result.success, "data": result.data, "error": result.error},
                                ensure_ascii=False,
                            ),
                        )
                    )
            else:
                final_text = (
                    "I gathered the information needed, though I reached my step limit. "
                    "Please let me know how you'd like to continue."
                )
        except ProviderError as exc:
            logger.warning("LLM provider error during orchestration: slug=%s err=%s", adapter.slug, exc.message)
            return AgentTurnResult(
                reply_text="I'm having trouble connecting right now. Please try again in a moment.",
                language=memory.language,
                provider_slug=adapter.slug,
                tool_results=tool_results,
                prompt_injection_flagged=injection_flagged,
            )

        safe_reply = enforce_booking_confirmation_safety(
            final_text,
            has_verified_confirmation=has_verified_confirmation,
        )
        memory.append_message("assistant", safe_reply)

        return AgentTurnResult(
            reply_text=safe_reply,
            language=memory.language,
            provider_slug=adapter.slug,
            model=used_model,
            tool_results=tool_results,
            escalated_to_human=memory.human_handoff_active,
            prompt_injection_flagged=injection_flagged,
        )
