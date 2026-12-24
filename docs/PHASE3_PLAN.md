# MOROOVA — Phase 3 Implementation Plan (AI Concierge & Agent Orchestration)

## Goal
Build the central, multilingual, provider-independent AI concierge orchestration layer inside `backend/app/modules/` so customers can converse naturally about Morocco trips across unified channels without the LLM ever touching the database, secrets, or unconfirmed bookings.

## Deliverables
1. **Multichannel Normalization** (`backend/app/modules/channels/base.py`): `NormalizedChannelEvent`, `ChannelType`.
2. **Conversation Memory & Context** (`backend/app/modules/agent/memory.py`): distinguishes temporary conversation context from persistent customer preferences, active trip metadata, and human handoff state.
3. **Safety Policies & Guardrails** (`backend/app/modules/agent/policies.py`): booking confirmation guard, prompt-injection sanitization, human handoff detection.
4. **Typed Domain Tool Registry** (`backend/app/modules/agent/tools/`):
   - `base.py`: `AgentTool`, `ToolExecutionContext`, `ToolExecutionResult`, `ToolRegistry` (Pydantic validation, RBAC permission check, timeout, structured logging).
   - `domain_tools.py`: initial typed tools (`get_customer_preferences`, `update_trip_draft`, `discover_destinations`, `request_human_handoff`) with clear mocked/discovery labels where live marketplace APIs arrive in Phase 6.
5. **Multilingual System Prompts** (`backend/app/modules/agent/prompts/concierge.py`): English (`en`), French (`fr`), Arabic (`ar`), Moroccan Darija (`ary`), plus code-switching guidance.
6. **Central Agent Orchestrator** (`backend/app/modules/agent/orchestrator.py`): resolves LLM via `ProviderRegistry`, executes tool-calling loop with bounded iterations (`max_tool_steps`), enforces policies, and returns structured `AgentTurnResult`.
7. **Conversations API** (`backend/app/modules/conversations/`): `schemas.py` & `router.py` exposing `/api/v1/conversations` endpoints wired into `/api/v1`.
8. **Automated Tests** (`tests/backend/test_phase3_agent.py`): fully mocked, testing channel normalization, tool validation & permissions, booking safety policy, human handoff, multilingual prompt selection, and multi-step tool orchestration.
