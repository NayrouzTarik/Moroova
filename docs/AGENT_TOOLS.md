# MOROOVA — Agent Tool Registry & Contracts

The LLM **never** accesses PostgreSQL, Redis, secrets, or payment systems directly. All actions pass through `AgentTool` subclasses registered in `ToolRegistry` (`backend/app/modules/agent/tools/base.py`).

## Currently Implemented Tools (`domain_tools.py`)
| Tool | Permission Tier | Required Permission | Data Source |
| --- | --- | --- | --- |
| `get_customer_preferences` | `read_only` | — | Customer memory |
| `discover_destinations` | `read_only` | — | `curated_phase3_sample` (live integrations in Phase 6) |
| `update_trip_draft` | `reversible_write` | `trip:write` | Active trip memory |
| `request_human_handoff` | `reversible_write` | — | Escalates & creates handoff ticket |

## Future Tools (Phase 6–7)
- Live accommodation, transport, activity, restaurant, and wellness discovery adapters.
- Booking tools wired strictly to the Phase 1 11-state `BookingStatus` state machine requiring `ActionTier.SENSITIVE_CONSEQUENTIAL` explicit user approval.
