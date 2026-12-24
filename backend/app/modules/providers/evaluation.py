from dataclasses import dataclass, field


@dataclass(frozen=True)
class EvaluationSample:
    """Representative test sample for comparing providers across languages/dialects."""

    sample_id: str
    language: str  # "ary" (Darija), "ar" (MSA), "fr", "en", "ary-fr" (code-switch)
    reference_text: str
    audio_key: str | None = None
    tags: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class EvaluationResult:
    sample_id: str
    provider_slug: str
    model_identifier: str
    latency_ms: float
    predicted_text: str | None = None
    word_error_rate: float | None = None
    naturalness_score: float | None = None  # 1.0–5.0 human rating
    notes: str = ""


def compute_word_error_rate(reference: str, hypothesis: str) -> float:
    """Simple Levenshtein word-level WER for quick provider comparison."""
    ref_words = reference.lower().split()
    hyp_words = hypothesis.lower().split()
    if not ref_words:
        return 0.0 if not hyp_words else 1.0

    dp = [[0] * (len(hyp_words) + 1) for _ in range(len(ref_words) + 1)]
    for i in range(len(ref_words) + 1):
        dp[i][0] = i
    for j in range(len(hyp_words) + 1):
        dp[0][j] = j

    for i in range(1, len(ref_words) + 1):
        for j in range(1, len(hyp_words) + 1):
            cost = 0 if ref_words[i - 1] == hyp_words[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost,
            )
    return round(dp[len(ref_words)][len(hyp_words)] / len(ref_words), 4)
