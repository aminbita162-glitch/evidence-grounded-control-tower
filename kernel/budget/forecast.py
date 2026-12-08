"""Predictive budget governor — forecast before a model call (P35-T02).

Estimates the token use of a would-be model call from the document text
and the target schema before the call is placed, and returns ABSTAIN
when the forecast exceeds the remaining budget of the case.  The
governor of Part 3 §3.14 meters calls that already happened; the
forecast here refuses a call that would breach the limit up front, so
no usage is recorded for a refused call.

Spec: Part 3 §3.14, §3.17; P35-T02.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from kernel.budget import BudgetGovernor
from kernel.types.decision import DecisionValue

__all__ = [
    "TOKENS_PER_CHARACTER",
    "SCHEMA_FIELD_OVERHEAD",
    "ForecastResult",
    "estimate_tokens",
    "remaining_tokens",
    "forecast_decision",
    "forecast_model_call",
]

#: Rough model tokens per input character (upper-bound estimate).
TOKENS_PER_CHARACTER: float = 0.25

#: Estimated tokens each target schema field adds to the prompt overhead.
SCHEMA_FIELD_OVERHEAD: int = 20


@dataclass(frozen=True)
class ForecastResult:
    """The forecast verdict for one would-be model call.

    Attributes:
        decision: ABSTAIN when the forecast exceeds the remaining
            budget, ALLOW otherwise.
        estimated_tokens: The estimated token use of the call.
        remaining_tokens: The remaining token budget when forecast.
        reason_codes: ``FORECAST_EXCEEDS_REMAINING`` for a refusal.
    """

    decision: DecisionValue
    estimated_tokens: int
    remaining_tokens: int
    reason_codes: tuple[str, ...]


def estimate_tokens(document_text: str, target_schema: Mapping[str, object]) -> int:
    """Estimate the token use of a model call before it is placed.

    The estimate adds one schema-field overhead per declared property to
    a character-based estimate of the document text.

    Args:
        document_text: The full text of the document.
        target_schema: The JSON schema the model output must match.

    Returns:
        A non-negative token estimate.
    """
    text_estimate = int(len(document_text) * TOKENS_PER_CHARACTER)
    properties = target_schema.get("properties")
    fields = len(properties) if isinstance(properties, dict) else 0
    return text_estimate + fields * SCHEMA_FIELD_OVERHEAD


def remaining_tokens(governor: BudgetGovernor) -> int:
    """Return the remaining token budget of the governor's case.

    Args:
        governor: The case budget governor.

    Returns:
        The token allowance left, zero when the case already used its
        allowance.
    """
    left = governor.config.max_tokens - governor.state.tokens
    return max(left, 0)


def forecast_decision(estimated: int, remaining: int) -> ForecastResult:
    """Decide whether a forecast model call fits the remaining budget.

    Args:
        estimated: The estimated token use of the call.
        remaining: The remaining token budget.

    Returns:
        A :class:`ForecastResult` with decision ABSTAIN when the
        forecast exceeds the remaining budget, ALLOW otherwise.
    """
    if estimated > remaining:
        return ForecastResult(
            decision=DecisionValue.ABSTAIN,
            estimated_tokens=estimated,
            remaining_tokens=remaining,
            reason_codes=("FORECAST_EXCEEDS_REMAINING",),
        )
    return ForecastResult(
        decision=DecisionValue.ALLOW,
        estimated_tokens=estimated,
        remaining_tokens=remaining,
        reason_codes=(),
    )


def forecast_model_call(
    governor: BudgetGovernor,
    document_text: str,
    target_schema: Mapping[str, object],
) -> ForecastResult:
    """Forecast a model call against the governor's remaining budget.

    Refuses (ABSTAIN) a call whose estimate exceeds the remaining
    budget before any usage is recorded; a refused call records no
    usage in the governor.

    Args:
        governor: The case budget governor.
        document_text: The full text of the document.
        target_schema: The JSON schema the model output must match.

    Returns:
        A :class:`ForecastResult`.
    """
    estimated = estimate_tokens(document_text, target_schema)
    return forecast_decision(estimated, remaining_tokens(governor))
