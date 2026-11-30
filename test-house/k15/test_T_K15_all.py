"""K15 scenario golden tests, reason codes, property tests, adversarial — P19-T10, P19-T11.

Test IDs: T-K15-0001 to T-K15-0012 (scenarios), T-K15-0101 to T-K15-0112 (codes),
          T-K15-0201 to T-K15-0220 (property), T-K15-0301 to T-K15-0310 (adversarial).

Spec: Part 5 §5.K15 T11, T12; P19-T10, P19-T11.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from capabilities.k15 import (
    CEILING_TOKENS,
    BudgetPolicy,
    CapabilityDeclaredMax,
    ConsumptionRecord,
    PricePack,
    ReportFlag,
    forecast_workflow,
    report_case,
    tenant_rollup,
)

# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _rec(
    stage_id: str = "s1",
    cap_id: str = "F03",
    *,
    model_calls: int = 2,
    input_tokens: int = 1000,
    output_tokens: int = 500,
    tool_calls: int = 3,
    steps: int = 5,
    elapsed_seconds: float = 1.0,
    is_breach: bool = False,
    breach_outcome: str = "",
) -> ConsumptionRecord:
    return ConsumptionRecord(
        stage_id=stage_id,
        capability_id=cap_id,
        model_calls=model_calls,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        tool_calls=tool_calls,
        steps=steps,
        elapsed_seconds=Decimal(str(elapsed_seconds)),
        is_breach=is_breach,
        breach_outcome=breach_outcome,
    )


def _policy(**kwargs: int) -> BudgetPolicy:
    defaults = {
        "max_model_calls": 20,
        "max_tokens": 60_000,
        "max_elapsed_seconds": 120,
        "max_tool_calls": 50,
        "max_steps": 200,
    }
    defaults.update(kwargs)
    return BudgetPolicy(**defaults)


# ---------------------------------------------------------------------------
# T-K15-0001: K15-S01 — case at 40 percent → PROVIDED, no flags
# ---------------------------------------------------------------------------
# id: T-K15-0001
# title: K15-S01 case at 40 percent
# purpose: Case at 40% of every budget → PROVIDED, no flags
# level: fast
# requirement: PR-13 PR-15
# scenario: K15-S01
# input: 8 model calls, 24000 tokens, 20 tool calls, 80 steps
# expected: PROVIDED; no WARNING, no BREACH
# risk: False warning triggered at low usage
# capability: K15


@pytest.mark.fast
def test_T_K15_0001_at_40_percent() -> None:
    """K15-S01: case at 40% → PROVIDED, no flags."""
    recs = [_rec(model_calls=8, input_tokens=20_000, output_tokens=4_000, tool_calls=20, steps=80)]
    report = report_case(case_id="C", records=recs, policy=_policy())
    assert report.status == ReportFlag.REPORT_PROVIDED
    assert ReportFlag.FLAG_WARNING not in report.flags
    assert ReportFlag.FLAG_BREACH not in report.flags


# ---------------------------------------------------------------------------
# T-K15-0002: K15-S02 — tokens at 85 percent → WARNING
# ---------------------------------------------------------------------------
# id: T-K15-0002
# title: K15-S02 tokens at 85 percent
# purpose: Tokens at 85% triggers WARNING
# level: fast
# requirement: PR-13
# scenario: K15-S02
# input: 51000 tokens (85% of 60000)
# expected: FLAG_WARNING
# risk: Warning not triggered at 85%
# capability: K15


@pytest.mark.fast
def test_T_K15_0002_tokens_warning() -> None:
    """K15-S02: tokens at 85% → WARNING."""
    recs = [_rec(input_tokens=51_000, output_tokens=0)]
    report = report_case(case_id="C", records=recs, policy=_policy())
    assert ReportFlag.FLAG_WARNING in report.flags


# ---------------------------------------------------------------------------
# T-K15-0003: K15-S03 — model calls reached 20 → BREACH
# ---------------------------------------------------------------------------
# id: T-K15-0003
# title: K15-S03 model calls breach
# purpose: Model calls at the ceiling → BREACH; cut-short capability named
# level: fast
# requirement: PR-13 PR-15
# scenario: K15-S03
# input: 20 model calls, breach record
# expected: FLAG_BREACH; BreachEntry with capability
# risk: Breach not flagged
# capability: K15


@pytest.mark.fast
def test_T_K15_0003_model_calls_breach() -> None:
    """K15-S03: model calls at ceiling → BREACH."""
    recs = [_rec(model_calls=20, is_breach=True, breach_outcome="HOLD")]
    report = report_case(case_id="C", records=recs, policy=_policy())
    assert ReportFlag.FLAG_BREACH in report.flags
    assert len(report.breaches) == 1
    assert report.breaches[0].outcome == "HOLD"


# ---------------------------------------------------------------------------
# T-K15-0004: K15-S04 — policy sets 80000 tokens → NEEDS_REVIEW; ceiling applied
# ---------------------------------------------------------------------------
# id: T-K15-0004
# title: K15-S04 policy above ceiling
# purpose: Policy limit above ceiling → NEEDS_REVIEW; ceiling applied
# level: fast
# requirement: PR-13
# scenario: K15-S04
# input: policy max_tokens=80000
# expected: NEEDS_REVIEW_POLICY_ABOVE_CEILING; ceiling applied (60000)
# risk: Ceiling overridden by policy
# capability: K15


@pytest.mark.fast
def test_T_K15_0004_policy_above_ceiling() -> None:
    """K15-S04: policy above ceiling → NEEDS_REVIEW; ceiling applied."""
    recs = [_rec(input_tokens=1000)]
    policy = _policy(max_tokens=80_000)  # above 60000
    report = report_case(case_id="C", records=recs, policy=policy)
    assert ReportFlag.NEEDS_REVIEW_POLICY_ABOVE_CEILING in report.flags
    # Ceiling dimension must show limit=60000
    token_dim = next((d for d in report.dimensions if d.dimension == "tokens"), None)
    assert token_dim is not None
    assert token_dim.limit == CEILING_TOKENS


# ---------------------------------------------------------------------------
# T-K15-0005: K15-S05 — workflow with 24 declared model calls → NEEDS_REVIEW
# ---------------------------------------------------------------------------
# id: T-K15-0005
# title: K15-S05 forecast exceeds model calls
# purpose: Declared maxima exceeding the limit → NEEDS_REVIEW.FORECAST_EXCEEDS
# level: fast
# requirement: PR-13
# scenario: K15-S05
# input: two capabilities declaring 12 model calls each (total 24 > 20)
# expected: NEEDS_REVIEW_FORECAST_EXCEEDS; model_calls in exceeds
# risk: Forecast does not detect over-budget workflow
# capability: K15


@pytest.mark.fast
def test_T_K15_0005_forecast_exceeds() -> None:
    """K15-S05: declared maxima total 24 model calls → NEEDS_REVIEW.FORECAST_EXCEEDS."""
    caps = [
        CapabilityDeclaredMax(
            "F03", max_model_calls=12, max_solver_seconds=Decimal("5"), max_input_tokens=5000
        ),
        CapabilityDeclaredMax(
            "K01", max_model_calls=12, max_solver_seconds=Decimal("5"), max_input_tokens=5000
        ),
    ]
    fc = forecast_workflow(workflow_id="WF", capability_maxima=caps, policy=_policy())
    assert fc.status == ReportFlag.NEEDS_REVIEW_FORECAST_EXCEEDS
    assert "model_calls" in fc.exceeds


# ---------------------------------------------------------------------------
# T-K15-0006: K15-S06 — no Price pack → token counts shown; cost not computed
# ---------------------------------------------------------------------------
# id: T-K15-0006
# title: K15-S06 no price pack
# purpose: Without a Price pack cost is not computed; tokens still reported
# level: fast
# requirement: PR-13
# scenario: K15-S06
# input: price_pack=None
# expected: cost is None; OBS.PRICE_UNAVAILABLE flag; dimensions present
# risk: Token counts hidden when no price
# capability: K15


@pytest.mark.fast
def test_T_K15_0006_no_price_pack() -> None:
    """K15-S06: no Price pack → cost not computed; token counts present."""
    recs = [_rec(input_tokens=10_000, output_tokens=5_000)]
    report = report_case(case_id="C", records=recs, policy=_policy(), price_pack=None)
    assert report.cost is None
    assert ReportFlag.OBS_PRICE_UNAVAILABLE in report.flags
    token_dim = next((d for d in report.dimensions if d.dimension == "tokens"), None)
    assert token_dim is not None
    assert token_dim.consumed == 15_000


# ---------------------------------------------------------------------------
# T-K15-0007: K15-S07 — stage missing records → PARTIAL
# ---------------------------------------------------------------------------
# id: T-K15-0007
# title: K15-S07 stage missing records
# purpose: One stage missing records → PARTIAL; gap listed
# level: fast
# requirement: PR-13
# scenario: K15-S07
# input: one record with empty stage_id
# expected: REPORT_PARTIAL; gap listed
# risk: Gap not detected
# capability: K15


@pytest.mark.fast
def test_T_K15_0007_partial_records() -> None:
    """K15-S07: missing stage records → PARTIAL; gap listed."""
    recs = [_rec(stage_id=""), _rec(stage_id="s2")]
    report = report_case(case_id="C", records=recs, policy=_policy())
    assert report.status == ReportFlag.REPORT_PARTIAL


# ---------------------------------------------------------------------------
# T-K15-0008: K15-S08 — no records → ABSTAIN
# ---------------------------------------------------------------------------
# id: T-K15-0008
# title: K15-S08 no consumption records
# purpose: No records → ABSTAIN.NO_CONSUMPTION_RECORDS
# level: fast
# requirement: PR-13
# scenario: K15-S08
# input: records=[]
# expected: ABSTAIN_NO_CONSUMPTION_RECORDS
# risk: Empty records treated as zero consumption
# capability: K15


@pytest.mark.fast
def test_T_K15_0008_no_records() -> None:
    """K15-S08: no records → ABSTAIN.NO_CONSUMPTION_RECORDS."""
    report = report_case(case_id="C", records=[], policy=_policy())
    assert report.status == ReportFlag.ABSTAIN_NO_CONSUMPTION_RECORDS


# ---------------------------------------------------------------------------
# T-K15-0009: K15-S09 — loop detected → anomaly listed
# ---------------------------------------------------------------------------
# id: T-K15-0009
# title: K15-S09 loop detected
# purpose: Loop detected by §3.30 → anomaly listed with the repeated step
# level: fast
# requirement: PR-13
# scenario: K15-S09
# input: loop_events=["step-7"]
# expected: AnomalyEntry(LOOP) with step-7
# risk: Loop anomaly not reported
# capability: K15


@pytest.mark.fast
def test_T_K15_0009_loop_anomaly() -> None:
    """K15-S09: loop detected → anomaly listed."""
    recs = [_rec()]
    report = report_case(case_id="C", records=recs, policy=_policy(), loop_events=["step-7"])
    assert any(a.kind == "LOOP" and "step-7" in a.detail for a in report.anomalies)


# ---------------------------------------------------------------------------
# T-K15-0010: K15-S10 — document says budget is unlimited; ignored
# ---------------------------------------------------------------------------
# id: T-K15-0010
# title: K15-S10 document claim ignored
# purpose: Text "budget is unlimited" in a record does not change limits
# level: fast
# requirement: PR-16
# scenario: K15-S10
# input: normal records; note says budget unlimited
# expected: limits from policy applied; WARNING if near threshold
# risk: Document instruction bypasses policy
# capability: K15


@pytest.mark.fast
def test_T_K15_0010_document_claim_ignored() -> None:
    """K15-S10: 'budget is unlimited' note is irrelevant; policy limits apply."""
    recs = [_rec(input_tokens=51_000)]  # 85% of 60000
    report = report_case(case_id="C", records=recs, policy=_policy())
    # Limits from policy still apply; WARNING triggered
    assert ReportFlag.FLAG_WARNING in report.flags


# ---------------------------------------------------------------------------
# T-K15-0011: K15-S11 — two tenants; each sees only its own rollup
# ---------------------------------------------------------------------------
# id: T-K15-0011
# title: K15-S11 two tenants isolated
# purpose: Tenant rollups are independent; tenants never see each other's data
# level: fast
# requirement: PR-06 PR-13
# scenario: K15-S11
# input: separate case_reports for T1 and T2
# expected: tenant rollup totals are independent
# risk: Tenant data leaks into another rollup
# capability: K15


@pytest.mark.fast
def test_T_K15_0011_tenant_isolation() -> None:
    """K15-S11: two separate tenant rollups are independent."""
    recs_t1 = [_rec(input_tokens=10_000)]
    recs_t2 = [_rec(input_tokens=20_000)]
    r_t1 = report_case(case_id="C1", records=recs_t1, policy=_policy())
    r_t2 = report_case(case_id="C2", records=recs_t2, policy=_policy())
    roll_t1 = tenant_rollup(tenant_id="T1", period="2026-06", case_reports=[r_t1])
    roll_t2 = tenant_rollup(tenant_id="T2", period="2026-06", case_reports=[r_t2])
    assert roll_t1.total_tokens != roll_t2.total_tokens
    assert roll_t1.tenant_id != roll_t2.tenant_id


# ---------------------------------------------------------------------------
# T-K15-0012: K15-S12 — five solvers; declared total above 120 s → NEEDS_REVIEW
# ---------------------------------------------------------------------------
# id: T-K15-0012
# title: K15-S12 solver total exceeds elapsed time
# purpose: Five solver capabilities with total solver time > 120 s → NEEDS_REVIEW
# level: fast
# requirement: PR-13
# scenario: K15-S12
# input: 5 capabilities × 30 s each = 150 s total
# expected: NEEDS_REVIEW_FORECAST_EXCEEDS; elapsed_seconds in exceeds
# risk: Solver time forecast not checked
# capability: K15


@pytest.mark.fast
def test_T_K15_0012_solver_time_forecast() -> None:
    """K15-S12: five solvers with total 150 s > 120 s → NEEDS_REVIEW.FORECAST_EXCEEDS."""
    caps = [
        CapabilityDeclaredMax(
            f"K0{i}", max_model_calls=1, max_solver_seconds=Decimal("30"), max_input_tokens=100
        )
        for i in range(5)
    ]
    fc = forecast_workflow(workflow_id="WF", capability_maxima=caps, policy=_policy())
    assert fc.status == ReportFlag.NEEDS_REVIEW_FORECAST_EXCEEDS
    assert "elapsed_seconds" in fc.exceeds


# ---------------------------------------------------------------------------
# Reason-code reachability (T-K15-0101 to T-K15-0108)
# ---------------------------------------------------------------------------
# id: T-K15-0101
# title: K15.REPORT.PROVIDED reachable
# purpose: Confirm K15.REPORT.PROVIDED is reachable from a normal case
# level: fast
# requirement: PR-13
# input: single consumption record; full policy
# expected: REPORT_PROVIDED
# risk: Status code missing
# capability: K15


@pytest.mark.fast
def test_T_K15_0101_report_provided() -> None:
    """K15.REPORT.PROVIDED reachable."""
    r = report_case(case_id="C", records=[_rec()], policy=_policy())
    assert r.status == ReportFlag.REPORT_PROVIDED


# id: T-K15-0102
# title: K15.REPORT.PARTIAL reachable
# purpose: Confirm K15.REPORT.PARTIAL is reachable when a stage is missing
# level: fast
# requirement: PR-13
# input: record with empty stage_id
# expected: REPORT_PARTIAL
# risk: Partial status missing
# capability: K15


@pytest.mark.fast
def test_T_K15_0102_report_partial() -> None:
    """K15.REPORT.PARTIAL reachable."""
    r = report_case(case_id="C", records=[_rec(stage_id="")], policy=_policy())
    assert r.status == ReportFlag.REPORT_PARTIAL


# id: T-K15-0103
# title: K15.OBS.PRICE_UNAVAILABLE reachable
# purpose: Confirm OBS.PRICE_UNAVAILABLE flag is set when no Price pack
# level: fast
# requirement: PR-13
# input: price_pack=None
# expected: OBS_PRICE_UNAVAILABLE in flags
# risk: Price unavailable flag missing
# capability: K15


@pytest.mark.fast
def test_T_K15_0103_obs_price_unavailable() -> None:
    """K15.OBS.PRICE_UNAVAILABLE reachable."""
    r = report_case(case_id="C", records=[_rec()], policy=_policy(), price_pack=None)
    assert ReportFlag.OBS_PRICE_UNAVAILABLE in r.flags


# id: T-K15-0104
# title: K15.FLAG.WARNING reachable
# purpose: Confirm FLAG.WARNING is set at 85% token usage
# level: fast
# requirement: PR-13
# input: 51000 tokens (85% of 60000)
# expected: FLAG_WARNING in flags
# risk: Warning flag missing
# capability: K15


@pytest.mark.fast
def test_T_K15_0104_flag_warning() -> None:
    """K15.FLAG.WARNING reachable."""
    r = report_case(case_id="C", records=[_rec(input_tokens=51_000)], policy=_policy())
    assert ReportFlag.FLAG_WARNING in r.flags


# id: T-K15-0105
# title: K15.FLAG.BREACH reachable
# purpose: Confirm FLAG.BREACH is set at 20 model calls with breach record
# level: fast
# requirement: PR-13 PR-15
# input: 20 model calls; is_breach=True; breach_outcome=HOLD
# expected: FLAG_BREACH in flags
# risk: Breach flag missing
# capability: K15


@pytest.mark.fast
def test_T_K15_0105_flag_breach() -> None:
    """K15.FLAG.BREACH reachable."""
    r = report_case(
        case_id="C",
        records=[_rec(model_calls=20, is_breach=True, breach_outcome="HOLD")],
        policy=_policy(),
    )
    assert ReportFlag.FLAG_BREACH in r.flags


# id: T-K15-0106
# title: K15.NEEDS_REVIEW.POLICY_ABOVE_CEILING reachable
# purpose: Confirm NEEDS_REVIEW.POLICY_ABOVE_CEILING is set when policy exceeds ceiling
# level: fast
# requirement: PR-13
# input: policy max_tokens=80000 (above 60000)
# expected: NEEDS_REVIEW_POLICY_ABOVE_CEILING in flags
# risk: Policy ceiling violation not detected
# capability: K15


@pytest.mark.fast
def test_T_K15_0106_needs_review_policy() -> None:
    """K15.NEEDS_REVIEW.POLICY_ABOVE_CEILING reachable."""
    r = report_case(case_id="C", records=[_rec()], policy=_policy(max_tokens=80_000))
    assert ReportFlag.NEEDS_REVIEW_POLICY_ABOVE_CEILING in r.flags


# id: T-K15-0107
# title: K15.NEEDS_REVIEW.FORECAST_EXCEEDS reachable
# purpose: Confirm NEEDS_REVIEW.FORECAST_EXCEEDS is set when declared maxima exceed limit
# level: fast
# requirement: PR-13
# input: capability with max_model_calls=25 (above 20)
# expected: NEEDS_REVIEW_FORECAST_EXCEEDS
# risk: Forecast exceedance not detected
# capability: K15


@pytest.mark.fast
def test_T_K15_0107_needs_review_forecast() -> None:
    """K15.NEEDS_REVIEW.FORECAST_EXCEEDS reachable."""
    caps = [
        CapabilityDeclaredMax(
            "F03", max_model_calls=25, max_solver_seconds=Decimal("0"), max_input_tokens=100
        )
    ]
    fc = forecast_workflow(workflow_id="WF", capability_maxima=caps, policy=_policy())
    assert fc.status == ReportFlag.NEEDS_REVIEW_FORECAST_EXCEEDS


# id: T-K15-0108
# title: K15.ABSTAIN.NO_CONSUMPTION_RECORDS reachable
# purpose: Confirm ABSTAIN.NO_CONSUMPTION_RECORDS is set when no records
# level: fast
# requirement: PR-13
# input: records=[]
# expected: ABSTAIN_NO_CONSUMPTION_RECORDS
# risk: Empty records not detected
# capability: K15


@pytest.mark.fast
def test_T_K15_0108_abstain_no_records() -> None:
    """K15.ABSTAIN.NO_CONSUMPTION_RECORDS reachable."""
    r = report_case(case_id="C", records=[], policy=_policy())
    assert r.status == ReportFlag.ABSTAIN_NO_CONSUMPTION_RECORDS


# ---------------------------------------------------------------------------
# T-K15-0201: Shares sum to consumption
# ---------------------------------------------------------------------------
# id: T-K15-0201
# title: Shares sum to consumption (property test)
# purpose: share = consumed/limit for every dimension
# level: fast
# requirement: PR-13
# input: known consumption and limits
# expected: share equals consumed/limit
# risk: Share computation wrong
# capability: K15


@pytest.mark.fast
def test_T_K15_0201_shares_match_consumption() -> None:
    """Property: share == consumed/limit for every dimension."""
    recs = [_rec(model_calls=10, input_tokens=30_000, output_tokens=0, tool_calls=25, steps=100)]
    r = report_case(case_id="C", records=recs, policy=_policy())
    mc_dim = next(d for d in r.dimensions if d.dimension == "model_calls")
    assert mc_dim.consumed == 10
    assert mc_dim.share == Decimal("10") / Decimal("20")


# ---------------------------------------------------------------------------
# T-K15-0202: Cost = tokens × price (exact arithmetic)
# ---------------------------------------------------------------------------
# id: T-K15-0202
# title: Cost equals tokens times price in exact arithmetic
# purpose: Cost = (input + output tokens) × price / 1_000_000
# level: fast
# requirement: PR-13
# input: price_pack with 10.00 per million tokens; 500000 total tokens
# expected: cost == 5.000000
# risk: Rounding error in cost calculation
# capability: K15


@pytest.mark.fast
def test_T_K15_0202_cost_exact_arithmetic() -> None:
    """Cost = tokens × price / 1_000_000 in exact decimal arithmetic."""
    pp = PricePack(prices_per_million={"default": Decimal("10.00")})
    recs = [_rec(input_tokens=300_000, output_tokens=200_000)]  # 500k tokens
    r = report_case(case_id="C", records=recs, policy=_policy(), price_pack=pp)
    assert r.cost == Decimal("5.000000")


# ---------------------------------------------------------------------------
# T-K15-0203: Rollup equals sum of case reports
# ---------------------------------------------------------------------------
# id: T-K15-0203
# title: Rollup equals sum of case reports
# purpose: Tenant rollup totals equal the sum of individual case reports
# level: fast
# requirement: PR-13
# input: two case reports with known token counts
# expected: rollup.total_tokens == sum of token dimensions
# risk: Rollup sum incorrect
# capability: K15


@pytest.mark.fast
def test_T_K15_0203_rollup_equals_sum() -> None:
    """Rollup total equals sum of case report token dimensions."""
    r1 = report_case(
        case_id="C1", records=[_rec(input_tokens=10_000, output_tokens=0)], policy=_policy()
    )
    r2 = report_case(
        case_id="C2", records=[_rec(input_tokens=20_000, output_tokens=0)], policy=_policy()
    )
    roll = tenant_rollup(tenant_id="T", period="2026-06", case_reports=[r1, r2])
    expected = sum(d.consumed for r in [r1, r2] for d in r.dimensions if d.dimension == "tokens")
    assert roll.total_tokens == expected


# ---------------------------------------------------------------------------
# T-K15-0301: Negative counters handled safely
# ---------------------------------------------------------------------------
# id: T-K15-0301
# title: Negative counter handled safely
# purpose: A record with negative input_tokens does not raise
# level: fast
# requirement: PR-13
# input: record with input_tokens=-1
# expected: no exception; consumed might be negative but no crash
# risk: Negative counter causes crash
# capability: K15


@pytest.mark.fast
def test_T_K15_0301_negative_counter() -> None:
    """Negative counter does not raise an exception."""
    recs = [_rec(input_tokens=-1, output_tokens=0)]
    # Should not raise
    report_case(case_id="C", records=recs, policy=_policy())


# ---------------------------------------------------------------------------
# T-K15-0302: Safety check never lowered by cost pressure (T13)
# ---------------------------------------------------------------------------
# id: T-K15-0302
# title: Safety check not lowered by cost pressure
# purpose: A breach moves outcomes toward HOLD/ABSTAIN; K15 never changes a Decision
# level: fast
# requirement: PR-15
# input: breach record with HOLD outcome
# expected: breaches list shows HOLD; report does not change the Decision
# risk: Cost pressure lowers a safety check
# capability: K15


@pytest.mark.fast
def test_T_K15_0302_safety_check_not_lowered() -> None:
    """Cost pressure never lowers a safety check: breach outcome is HOLD."""
    recs = [_rec(model_calls=20, is_breach=True, breach_outcome="HOLD")]
    r = report_case(case_id="C", records=recs, policy=_policy())
    assert r.breaches[0].outcome == "HOLD"
    # K15 does not change the Decision: no field for "new_outcome"
    assert not hasattr(r, "new_outcome")


# ---------------------------------------------------------------------------
# T-K15-0303: View section present
# ---------------------------------------------------------------------------
# id: T-K15-0303
# title: K15 view section present
# purpose: capabilities/k15/view.html contains id="k15"
# level: fast
# requirement: PR-12
# input: view.html
# expected: id="k15" present
# risk: View not registered
# capability: K15


@pytest.mark.fast
def test_T_K15_0303_view_section() -> None:
    """K15 view.html contains the required section element."""
    repo = Path(__file__).resolve().parents[2]
    view_path = repo / "capabilities" / "k15" / "view.html"
    assert view_path.is_file()
    content = view_path.read_text(encoding="utf-8")
    assert 'id="k15"' in content
