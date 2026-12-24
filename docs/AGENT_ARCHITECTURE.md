# MOROOVA — Central AI Concierge Architecture

One central orchestrator (`backend/app/modules/agent/orchestrator.py`) serves **all channels** — `website_chat`, `website_voice`, `whatsapp_message`, and `whatsapp_voice` — through `NormalizedChannelEvent`.

## Request Lifecycle
1. Normalize incoming event (`channels/base.py`).
2. Load customer, conversation history, persistent preferences, and active trip context.
3. Run deterministic input sanitization (`policies.py`) and multi-intent + language classification (`intent.py`).
4. Escalate immediately via `HandoffService` if human assistance is requested (persisting a `human_handoffs` row).
5. Resolve active LLM adapter via Phase 2 `ProviderRegistry` (zero vendor SDK coupling).
6. Execute bounded tool-calling loop through `ToolRegistry` with Pydantic validation, RBAC permission checks, and timeouts.
7. Apply booking confirmation safety guard (`enforce_booking_confirmation_safety`).
8. Record content-free operational metrics (`agent_metrics`) and persist messages.
9. Return `AgentTurnResult` or stream `AgentStreamEvent` (`intent`, `tool_result`, `token`, `handoff`, `cancelled`, `done`) for voice/chat consumers.

## Voice & Phase 4 Readiness
- `stream_event(...)` exposes typed incremental events ready for Phase 4 website chat/voice UI and Phase 5 WebRTC/Go gateways.
- `ConversationCancellationRegistry` enables active-turn cancellation via `POST /api/v1/conversations/{conversation_id}/cancel` for barge-in/interruption.
