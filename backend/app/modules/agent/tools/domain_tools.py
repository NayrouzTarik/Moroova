from typing import Any

from pydantic import BaseModel, Field

from app.modules.agent.memory import ConversationMemory
from app.modules.agent.tools.base import AgentTool, ToolExecutionContext, ToolExecutionResult, ToolRegistry

# Clearly labeled discovery sample data until Phase 6 live marketplace integrations.
_CURATED_DESTINATIONS: dict[str, dict[str, Any]] = {
    "marrakech": {
        "name": "Marrakech",
        "region": "Marrakech-Safi",
        "highlights": ["Medina & Jemaa el-Fnaa", "Traditional riads", "Atlas day trips", "Hammam & spa"],
        "data_source": "curated_phase3_sample",
    },
    "fes": {
        "name": "Fes",
        "region": "Fes-Meknes",
        "highlights": ["Historic Fes el-Bali", "Artisan tanneries", "Culinary workshops"],
        "data_source": "curated_phase3_sample",
    },
    "chefchaouen": {
        "name": "Chefchaouen",
        "region": "Tanger-Tetouan-Al Hoceima",
        "highlights": ["Blue Medina", "Rif Mountain hikes", "Photography walks"],
        "data_source": "curated_phase3_sample",
    },
    "essaouira": {
        "name": "Essaouira",
        "region": "Marrakech-Safi",
        "highlights": ["Coastal ramparts", "Fresh seafood", "Kitesurfing & wind sports"],
        "data_source": "curated_phase3_sample",
    },
    "merzouga": {
        "name": "Merzouga (Sahara)",
        "region": "Draa-Tafilalet",
        "highlights": ["Erg Chebbi dunes", "Desert camps", "Stargazing & camel treks"],
        "data_source": "curated_phase3_sample",
    },
}


class EmptyInput(BaseModel):
    pass


class DiscoverDestinationsInput(BaseModel):
    query: str = Field(default="", max_length=120)
    limit: int = Field(default=3, ge=1, le=5)


class UpdateTripDraftInput(BaseModel):
    destination_city: str | None = Field(default=None, max_length=120)
    start_date: str | None = Field(default=None, max_length=32)
    end_date: str | None = Field(default=None, max_length=32)
    party_size: int | None = Field(default=None, ge=1, le=50)
    currency: str | None = Field(default=None, min_length=3, max_length=3)


class HumanHandoffInput(BaseModel):
    reason: str = Field(min_length=3, max_length=500)


class GetCustomerPreferencesTool(AgentTool):
    name = "get_customer_preferences"
    description = "Read the active customer's persistent travel preferences and active trip summary."
    input_schema = EmptyInput

    def __init__(self, memory: ConversationMemory) -> None:
        self._memory = memory

    async def execute(self, params: BaseModel, context: ToolExecutionContext) -> ToolExecutionResult:
        _ = (params, context)
        return ToolExecutionResult(
            tool_name=self.name,
            success=True,
            data={
                "language": self._memory.language,
                "budget_tier": self._memory.preferences.budget_tier,
                "accommodation_styles": self._memory.preferences.accommodation_styles,
                "interests": self._memory.preferences.interests,
                "dietary_restrictions": self._memory.preferences.dietary_restrictions,
            },
        )


class DiscoverDestinationsTool(AgentTool):
    name = "discover_destinations"
    description = "Discover Moroccan destinations matching a traveller's query (curated discovery data)."
    input_schema = DiscoverDestinationsInput

    async def execute(self, params: BaseModel, context: ToolExecutionContext) -> ToolExecutionResult:
        _ = context
        assert isinstance(params, DiscoverDestinationsInput)
        q = params.query.strip().lower()
        matches = [
            dest
            for key, dest in _CURATED_DESTINATIONS.items()
            if not q or q in key or q in dest["name"].lower() or any(q in h.lower() for h in dest["highlights"])
        ]
        if not matches:
            matches = list(_CURATED_DESTINATIONS.values())
        return ToolExecutionResult(
            tool_name=self.name,
            success=True,
            data={"destinations": matches[: params.limit], "source_note": "curated_phase3_sample"},
        )


class UpdateTripDraftTool(AgentTool):
    name = "update_trip_draft"
    description = "Update the customer's active trip draft details (destination, dates, party size, currency)."
    input_schema = UpdateTripDraftInput
    required_permission = "trip:write"

    def __init__(self, memory: ConversationMemory) -> None:
        self._memory = memory

    async def execute(self, params: BaseModel, context: ToolExecutionContext) -> ToolExecutionResult:
        _ = context
        assert isinstance(params, UpdateTripDraftInput)
        if params.destination_city is not None:
            self._memory.trip.destination_city = params.destination_city
        if params.start_date is not None:
            self._memory.trip.start_date = params.start_date
        if params.end_date is not None:
            self._memory.trip.end_date = params.end_date
        if params.party_size is not None:
            self._memory.trip.party_size = params.party_size
        if params.currency is not None:
            self._memory.trip.currency = params.currency.upper()
        return ToolExecutionResult(
            tool_name=self.name,
            success=True,
            data={
                "destination_city": self._memory.trip.destination_city,
                "start_date": self._memory.trip.start_date,
                "end_date": self._memory.trip.end_date,
                "party_size": self._memory.trip.party_size,
                "currency": self._memory.trip.currency,
            },
        )


class RequestHumanHandoffTool(AgentTool):
    name = "request_human_handoff"
    description = "Escalate the conversation to a human MOROOVA travel operator."
    input_schema = HumanHandoffInput

    def __init__(self, memory: ConversationMemory) -> None:
        self._memory = memory

    async def execute(self, params: BaseModel, context: ToolExecutionContext) -> ToolExecutionResult:
        _ = context
        assert isinstance(params, HumanHandoffInput)
        self._memory.human_handoff_active = True
        return ToolExecutionResult(
            tool_name=self.name,
            success=True,
            data={"handoff_requested": True, "reason": params.reason},
        )


def build_default_tool_registry(memory: ConversationMemory) -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(GetCustomerPreferencesTool(memory))
    registry.register(DiscoverDestinationsTool())
    registry.register(UpdateTripDraftTool(memory))
    registry.register(RequestHumanHandoffTool(memory))
    return registry
