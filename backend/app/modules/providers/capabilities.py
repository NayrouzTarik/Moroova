from dataclasses import dataclass, field


@dataclass(frozen=True)
class ProviderCapabilities:
    supports_streaming: bool = False
    supports_tool_calling: bool = False
    supports_structured_output: bool = False
    supports_timestamps: bool = False
    supports_interim_results: bool = False
    supported_languages: tuple[str, ...] = field(default_factory=tuple)
    max_concurrency: int = 10
    max_tokens: int | None = None
