import asyncio
import json
import logging
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

from app.modules.agent.handoff.service import HandoffService, HandoffTicket
from app.modules.agent.intent import IntentCategory, IntentClassification, classify_intents
from app.modules.agent.memory import ConversationMemory
from app.modules.agent.metrics import agent_metrics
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


class ConversationCancellationRegistry:
    """Tracks cancellation events per active conversation turn (voice/barge-in ready)."""

    def __init__(self) -> None:
        self._events: dict[UUID, asyncio.Event] = {}

    def begin(self, conversation_id: UUID) -> asyncio.Event:
        evt = asyncio.Event()
        self._events[conversation_id] = evt
        return evt

    def cancel(self, conversation_id: UUID) -> bool:
        evt = self._events.get(conversation_id)
        if evt is not None:
            evt.set()
            return True
        return False

    def clear(self, conversation_id: UUID) -> None:
        self._events.pop(conversation_id, None)


cancellation_registry = ConversationCancellationRegistry()


@dataclass(frozen=True)
class AgentStreamEvent:
    event_type: str  # intent, tool_result, token, handoff, cancelled, done
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AgentTurnResult:
    reply_text: str
    language: str
    intent: IntentClassification | None = None
    provider_slug: str | None = None
    model: str | None = None
    tool_results: list[ToolExecutionResult] = field(default_factory=list)
    escalated_to_human: bool = False
    handoff_ticket: HandoffTicket | None = None
    cancelled: bool = False
    prompt_injection_flagged: bool = False
    total_tokens: int = 0


class ConciergeOrchestrator:
    """Central AI concierge orchestrator independent of any specific LLM vendor or channel."""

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
        classification = classify_intents(cleaned_text, fallback_language=event.language or memory.language)
        memory.language = classification.detected_language
        memory.append_message("user", cleaned_text)

        cancel_event = cancellation_registry.begin(event.conversation_id)
        try:
            if should_escalate_to_human(cleaned_text) or classification.primary_intent == IntentCategory.HUMAN_ASSISTANCE:
                memory.human_handoff_active = True
                ticket = HandoffService.create_ticket(
                    customer_id=event.customer_id,
                    conversation_id=event.conversation_id,
                    channel=event.channel.value,
                    customer_request=cleaned_text,
                    summary=memory.summary or memory.render_context_block(),
                    reason="customer_requested_human",
                    trip_snapshot={
                        "destination_city": memory.trip.destination_city,
                        "start_date": memory.trip.start_date,
                        "end_date": memory.trip.end_date,
                        "party_size": memory.trip.party_size,
                    },
                )
                handoff_reply = (
                    "I'm connecting you with a MOROOVA travel specialist who will take over shortly. "
                    "Your trip context has been preserved so you won't need to repeat anything."
                )
                memory.append_message("assistant", handoff_reply)
                agent_metrics.record_turn(
                    intent=classification.primary_intent.value,
                    language=memory.language,
                    handoff=True,
                )
                return AgentTurnResult(
                    reply_text=handoff_reply,
                    language=memory.language,
                    intent=classification,
                    escalated_to_human=True,
                    handoff_ticket=ticket,
                    prompt_injection_flagged=injection_flagged,
                )

            registered = self._registry.resolve(
                ProviderCategory.LLM, language=memory.language
            ) or self._registry.resolve(ProviderCategory.LLM)
            if registered is None or not isinstance(registered.adapter, LLMAdapter):
                fallback_msg = (
                    "Our AI concierge is temporarily unavailable while providers are being configured. "
                    "Please try again shortly or request a human specialist."
                )
                return AgentTurnResult(
                    reply_text=fallback_msg,
                    language=memory.language,
                    intent=classification,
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
            total_tokens = 0

            exec_ctx = ToolExecutionContext(
                customer_id=event.customer_id,
                conversation_id=event.conversation_id,
                language=memory.language,
                granted_permissions=granted_permissions,
            )

            try:
                for _step in range(self._max_tool_steps):
                    if cancel_event.is_set():
                        return AgentTurnResult(
                            reply_text="",
                            language=memory.language,
                            intent=classification,
                            provider_slug=adapter.slug,
                            cancelled=True,
                            prompt_injection_flagged=injection_flagged,
                        )
                    response = await adapter.generate(
                        LLMRequest(messages=working_messages, tools=tool_defs)
                    )
                    used_model = response.model
                    total_tokens += response.usage.total_tokens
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
                agent_metrics.total_errors += 1
                return AgentTurnResult(
                    reply_text="I'm having trouble connecting right now. Please try again in a moment.",
                    language=memory.language,
                    intent=classification,
                    provider_slug=adapter.slug,
                    tool_results=tool_results,
                    prompt_injection_flagged=injection_flagged,
                )

            safe_reply = enforce_booking_confirmation_safety(
                final_text, has_verified_confirmation=has_verified_confirmation
            )
            memory.append_message("assistant", safe_reply)
            agent_metrics.record_turn(
                intent=classification.primary_intent.value,
                language=memory.language,
                provider_slug=adapter.slug,
                tokens=total_tokens,
                handoff=memory.human_handoff_active,
                tool_count=len(tool_results),
                tool_failures=sum(1 for r in tool_results if not r.success),
            )
            return AgentTurnResult(
                reply_text=safe_reply,
                language=memory.language,
                intent=classification,
                provider_slug=adapter.slug,
                model=used_model,
                tool_results=tool_results,
                escalated_to_human=memory.human_handoff_active,
                prompt_injection_flagged=injection_flagged,
                total_tokens=total_tokens,
            )
        finally:
            cancellation_registry.clear(event.conversation_id)

    async def stream_event(
        self,
        event: NormalizedChannelEvent,
        *,
        memory: ConversationMemory,
        tool_registry: ToolRegistry,
        granted_permissions: frozenset[str] = frozenset({"trip:write"}),
    ) -> AsyncIterator[AgentStreamEvent]:
        """Voice- and chat-ready incremental event stream wrapping the central turn pipeline."""
        turn = await self.handle_event(
            event,
            memory=memory,
            tool_registry=tool_registry,
            granted_permissions=granted_permissions,
        )
        if turn.intent:
            yield AgentStreamEvent(
                event_type="intent",
                payload={
                    "primary_intent": turn.intent.primary_intent.value,
                    "all_intents": [i.value for i in turn.intent.all_intents],
                    "language": turn.intent.detected_language,
                    "is_code_switched": turn.intent.is_code_switched,
                },
            )
        for tr in turn.tool_results:
            yield AgentStreamEvent(
                event_type="tool_result",
                payload={"tool_name": tr.tool_name, "success": tr.success, "data": tr.data},
            )
        if turn.cancelled:
            yield AgentStreamEvent(event_type="cancelled", payload={})
            return
        if turn.escalated_to_human:
            yield AgentStreamEvent(
                event_type="handoff",
                payload={"ticket_id": str(turn.handoff_ticket.ticket_id) if turn.handoff_ticket else None},
            )
        if turn.reply_text:
            yield AgentStreamEvent(event_type="token", payload={"delta": turn.reply_text})
        yield AgentStreamEvent(
            event_type="done",
            payload={"provider_slug": turn.provider_slug, "model": turn.model, "total_tokens": turn.total_tokens},
        )
