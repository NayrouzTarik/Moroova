from collections import Counter
from dataclasses import dataclass, field


@dataclass
class AgentMetricsCollector:
    """Content-free operational metrics for the AI concierge engine."""

    total_requests: int = 0
    total_errors: int = 0
    total_handoffs: int = 0
    total_tool_executions: int = 0
    total_tool_failures: int = 0
    total_fallbacks: int = 0
    total_tokens: int = 0
    intent_counts: Counter[str] = field(default_factory=Counter)
    language_counts: Counter[str] = field(default_factory=Counter)
    provider_counts: Counter[str] = field(default_factory=Counter)

    def record_turn(
        self,
        *,
        intent: str,
        language: str,
        provider_slug: str | None = None,
        tokens: int = 0,
        handoff: bool = False,
        tool_count: int = 0,
        tool_failures: int = 0,
    ) -> None:
        self.total_requests += 1
        self.intent_counts[intent] += 1
        self.language_counts[language] += 1
        if provider_slug:
            self.provider_counts[provider_slug] += 1
        self.total_tokens += tokens
        if handoff:
            self.total_handoffs += 1
        self.total_tool_executions += tool_count
        self.total_tool_failures += tool_failures


agent_metrics = AgentMetricsCollector()
