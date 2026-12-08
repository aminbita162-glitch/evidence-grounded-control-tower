"""Tests for the predictive budget governor (P35-T02).

Test IDs: T-PBG-0001 to T-PBG-0005.
Covers: the token estimate grows with text length and schema fields; a
forecast over the remaining budget returns ABSTAIN; a forecast within
the remaining budget returns ALLOW; a forced over-limit call is
refused before usage is recorded; consumption shrinks the remaining
budget until a forecast flips to ABSTAIN.

Spec: Part 3 §3.14, §3.17; Phase 35 P35-T02.
"""

from __future__ import annotations

import pytest

from kernel.budget import BudgetGovernor
from kernel.budget.forecast import (
    SCHEMA_FIELD_OVERHEAD,
    TOKENS_PER_CHARACTER,
    estimate_tokens,
    forecast_decision,
    forecast_model_call,
    remaining_tokens,
)
from kernel.config import CaseBudgetConfig
from kernel.types.decision import DecisionValue

_TARGET_SCHEMA: dict[str, object] = {
    "type": "object",
    "properties": {"hs_code": {"type": "string"}, "origin": {"type": "string"}},
}


# ---------------------------------------------------------------------------
# T-PBG-0001
# ---------------------------------------------------------------------------
# id: T-PBG-0001
# title: Token estimate grows with text length and schema fields
# purpose: Verify the forecast estimate is deterministic and monotone.
# level: fast
# requirement: P35-T02
# input: a synthetic document text and a two-field target schema
# expected: estimate equals the character estimate plus per-field overhead
# risk: a non-monotone estimate would understate large calls
# capability: budget


@pytest.mark.fast
def test_T_PBG_0001_estimate_formula() -> None:
    text = "SYNTHETIC INVOICE\n" * 100
    estimate = estimate_tokens(text, _TARGET_SCHEMA)
    assert estimate == int(len(text) * TOKENS_PER_CHARACTER) + 2 * SCHEMA_FIELD_OVERHEAD
    longer = estimate_tokens(text + "x" * 400, _TARGET_SCHEMA)
    assert longer > estimate


# ---------------------------------------------------------------------------
# T-PBG-0002
# ---------------------------------------------------------------------------
# id: T-PBG-0002
# title: Forecast over the remaining budget returns ABSTAIN
# purpose: Verify the forecast refuses a call that would breach the budget.
# level: fast
# requirement: P35-T02
# input: an estimated use of 100 tokens against a remaining budget of 50
# expected: forecast_decision returns ABSTAIN with reason FORECAST_EXCEEDS_REMAINING
# risk: an over-limit call would breach the case budget silently
# capability: budget


@pytest.mark.fast
def test_T_PBG_0002_forecast_over_limit_abstains() -> None:
    result = forecast_decision(estimated=100, remaining=50)
    assert result.decision is DecisionValue.ABSTAIN
    assert result.reason_codes == ("FORECAST_EXCEEDS_REMAINING",)
    assert result.estimated_tokens == 100
    assert result.remaining_tokens == 50


# ---------------------------------------------------------------------------
# T-PBG-0003
# ---------------------------------------------------------------------------
# id: T-PBG-0003
# title: Forecast within the remaining budget returns ALLOW
# purpose: Verify a call that fits the remaining budget is allowed.
# level: fast
# requirement: P35-T02
# input: an estimated use of 50 tokens against a remaining budget of 100
# expected: forecast_decision returns ALLOW with no reason codes
# risk: a fitting call wrongly refused would block legitimate work
# capability: budget


@pytest.mark.fast
def test_T_PBG_0003_forecast_within_limit_allows() -> None:
    result = forecast_decision(estimated=50, remaining=100)
    assert result.decision is DecisionValue.ALLOW
    assert result.reason_codes == ()


# ---------------------------------------------------------------------------
# T-PBG-0004
# ---------------------------------------------------------------------------
# id: T-PBG-0004
# title: Forced over-limit call is refused before usage is recorded
# purpose: Verify the forecast screens against the governor before the call.
# level: fast
# requirement: P35-T02
# input: a fresh governor with a 100-token limit and a large synthetic document
# expected: forecast_model_call returns ABSTAIN and records no usage
# risk: a refused call that still recorded usage would double-count the breach
# capability: budget


@pytest.mark.fast
def test_T_PBG_0004_forced_over_limit_refused() -> None:
    config = CaseBudgetConfig(max_model_calls=20, max_tokens=100)
    governor = BudgetGovernor(config=config)
    text = "SYNTHETIC CARGO NOTE\n" * 100
    result = forecast_model_call(governor, text, _TARGET_SCHEMA)
    assert result.decision is DecisionValue.ABSTAIN
    assert result.reason_codes == ("FORECAST_EXCEEDS_REMAINING",)
    assert governor.state.model_calls == 0
    assert governor.state.tokens == 0


# ---------------------------------------------------------------------------
# T-PBG-0005
# ---------------------------------------------------------------------------
# id: T-PBG-0005
# title: Consumption shrinks the budget until the forecast flips
# purpose: Verify the forecast tracks the governor's live remaining budget.
# level: fast
# requirement: P35-T02
# input: a governor with a 1000-token limit that records a 900-token call
# expected: remaining_tokens drops to 100 and the same forecast now abstains
# risk: a stale remaining figure would let a breaching call through
# capability: budget


@pytest.mark.fast
def test_T_PBG_0005_consumption_shrinks_remaining() -> None:
    config = CaseBudgetConfig(max_model_calls=20, max_tokens=1000)
    governor = BudgetGovernor(config=config)
    text = "SYNTHETIC INVOICE\n" * 50
    assert remaining_tokens(governor) == 1000
    before = forecast_model_call(governor, text, _TARGET_SCHEMA)
    assert before.decision is DecisionValue.ALLOW
    governor.record_model_call(tokens=900)
    assert remaining_tokens(governor) == 100
    after = forecast_model_call(governor, text, _TARGET_SCHEMA)
    assert after.decision is DecisionValue.ABSTAIN
    assert after.remaining_tokens == 100
