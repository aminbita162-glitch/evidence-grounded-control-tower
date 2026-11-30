"""K15 — Cost and Token Governor capability (P19-T10, P19-T11).

Keeps cost of every case inside its budget, forecasts costs before a workflow
runs, and reports where cost went.  Uses fixed-point arithmetic for cost
calculations.  Never raises a limit above its ceiling; a breach moves outcomes
toward HOLD or ABSTAIN and K15 reports it as such.

Ceilings (Part 3 §3.14): 20 model calls, 60,000 tokens, 120 s, 50 tool calls,
200 steps per case.

Spec: Part 5 §5.K15; P19-T10, P19-T11.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

# ---------------------------------------------------------------------------
# Ceilings (Part 3 §3.14)
# ---------------------------------------------------------------------------

CEILING_MODEL_CALLS = 20
CEILING_TOKENS = 60_000
CEILING_ELAPSED_SECONDS = 120
CEILING_TOOL_CALLS = 50
CEILING_STEPS = 200

WARNING_THRESHOLD = Decimal("0.80")

# ---------------------------------------------------------------------------
# Status codes (T6)
# ---------------------------------------------------------------------------


class ReportFlag(StrEnum):
    """K15 flags and status codes as defined in T6."""

    REPORT_PROVIDED = "K15.REPORT.PROVIDED"
    REPORT_PARTIAL = "K15.REPORT.PARTIAL"
    OBS_PRICE_UNAVAILABLE = "K15.OBS.PRICE_UNAVAILABLE"
    FLAG_WARNING = "K15.FLAG.WARNING"
    FLAG_BREACH = "K15.FLAG.BREACH"
    NEEDS_REVIEW_POLICY_ABOVE_CEILING = "K15.NEEDS_REVIEW.POLICY_ABOVE_CEILING"
    NEEDS_REVIEW_FORECAST_EXCEEDS = "K15.NEEDS_REVIEW.FORECAST_EXCEEDS"
    ABSTAIN_NO_CONSUMPTION_RECORDS = "K15.ABSTAIN.NO_CONSUMPTION_RECORDS"


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class BudgetPolicy:
    """Policy limits for a workflow and tenant."""

    max_model_calls: int = CEILING_MODEL_CALLS
    max_tokens: int = CEILING_TOKENS
    max_elapsed_seconds: int = CEILING_ELAPSED_SECONDS
    max_tool_calls: int = CEILING_TOOL_CALLS
    max_steps: int = CEILING_STEPS


@dataclass(frozen=True)
class ConsumptionRecord:
    """Per-stage or per-capability consumption record."""

    stage_id: str
    capability_id: str
    model_calls: int
    input_tokens: int
    output_tokens: int
    tool_calls: int
    steps: int
    elapsed_seconds: Decimal
    is_breach: bool = False
    breach_outcome: str = ""


@dataclass(frozen=True)
class PricePack:
    """Price per million tokens by model identifier."""

    prices_per_million: dict[str, Decimal]  # model_id → price/million tokens
    label: str = "SECONDARY"  # SECONDARY unless from provider's published licence


@dataclass(frozen=True)
class CapabilityDeclaredMax:
    """Declared per-capability maxima for forecasting."""

    capability_id: str
    max_model_calls: int
    max_solver_seconds: Decimal
    max_input_tokens: int


@dataclass(frozen=True)
class DimensionResult:
    """Per-dimension result for a case or forecast."""

    dimension: str
    limit: int
    consumed: int
    share: Decimal  # 0.0 – 1.0
    flag: str  # "" | "WARNING" | "BREACH"


@dataclass(frozen=True)
class BreachEntry:
    """A recorded breach event."""

    dimension: str
    capability_id: str
    outcome: str  # HOLD or ABSTAIN


@dataclass(frozen=True)
class AnomalyEntry:
    """A detected anomaly."""

    kind: str  # COST_ABOVE_MEDIAN | LOOP
    capability_id: str
    detail: str


@dataclass(frozen=True)
class CostReport:
    """K15 output: cost report for a case (T5)."""

    case_id: str
    status: ReportFlag
    flags: list[ReportFlag]
    dimensions: list[DimensionResult]
    top_contributors: list[str]  # top-5 capability ids by token use
    breaches: list[BreachEntry]
    cost: Decimal | None  # None if no Price pack
    cost_label: str
    anomalies: list[AnomalyEntry]
    gaps: list[str]  # stages with missing records
    policy_notices: list[str]


@dataclass(frozen=True)
class CostForecast:
    """K15 output: cost forecast for a workflow (T5)."""

    workflow_id: str
    status: ReportFlag
    dimensions: list[DimensionResult]
    exceeds: list[str]  # dimension names that exceed a limit


@dataclass(frozen=True)
class TenantRollup:
    """K15 output: tenant period rollup (T5 g)."""

    tenant_id: str
    period: str
    case_count: int
    total_model_calls: int
    total_tokens: int
    total_cost: Decimal | None
    breach_count: int


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _share(consumed: int, limit: int) -> Decimal:
    if limit == 0:
        return Decimal("0")
    return Decimal(consumed) / Decimal(limit)


def _flag_for_share(share: Decimal) -> str:
    if share >= Decimal("1"):
        return "BREACH"
    if share >= WARNING_THRESHOLD:
        return "WARNING"
    return ""


def _clamp_policy(policy: BudgetPolicy) -> tuple[BudgetPolicy, list[str]]:
    """Clamp any policy limit that exceeds its ceiling; return notices."""
    notices: list[str] = []
    mc = policy.max_model_calls
    tk = policy.max_tokens
    el = policy.max_elapsed_seconds
    tc = policy.max_tool_calls
    st = policy.max_steps

    if mc > CEILING_MODEL_CALLS:
        notices.append(
            f"K15.NEEDS_REVIEW.POLICY_ABOVE_CEILING: "
            f"max_model_calls {mc} > ceiling {CEILING_MODEL_CALLS}; ceiling applied"
        )
        mc = CEILING_MODEL_CALLS
    if tk > CEILING_TOKENS:
        notices.append(
            f"K15.NEEDS_REVIEW.POLICY_ABOVE_CEILING: "
            f"max_tokens {tk} > ceiling {CEILING_TOKENS}; ceiling applied"
        )
        tk = CEILING_TOKENS
    if el > CEILING_ELAPSED_SECONDS:
        notices.append(
            f"K15.NEEDS_REVIEW.POLICY_ABOVE_CEILING: "
            f"max_elapsed_seconds {el} > ceiling {CEILING_ELAPSED_SECONDS}; ceiling applied"
        )
        el = CEILING_ELAPSED_SECONDS
    if tc > CEILING_TOOL_CALLS:
        notices.append(
            f"K15.NEEDS_REVIEW.POLICY_ABOVE_CEILING: "
            f"max_tool_calls {tc} > ceiling {CEILING_TOOL_CALLS}; ceiling applied"
        )
        tc = CEILING_TOOL_CALLS
    if st > CEILING_STEPS:
        notices.append(
            f"K15.NEEDS_REVIEW.POLICY_ABOVE_CEILING: "
            f"max_steps {st} > ceiling {CEILING_STEPS}; ceiling applied"
        )
        st = CEILING_STEPS

    return BudgetPolicy(mc, tk, el, tc, st), notices


def _compute_cost(
    total_input_tokens: int,
    total_output_tokens: int,
    model_id: str,
    price_pack: PricePack | None,
) -> tuple[Decimal | None, str]:
    """Compute cost in fixed-point decimals.  Returns (cost, label) or (None, label)."""
    if price_pack is None:
        return None, "K15.OBS.PRICE_UNAVAILABLE"
    price = price_pack.prices_per_million.get(model_id)
    if price is None:
        return None, "K15.OBS.PRICE_UNAVAILABLE"
    total_tokens = Decimal(total_input_tokens + total_output_tokens)
    cost = (total_tokens * price / Decimal("1000000")).quantize(
        Decimal("0.000001"), rounding=ROUND_HALF_UP
    )
    return cost, price_pack.label


# ---------------------------------------------------------------------------
# Case report
# ---------------------------------------------------------------------------


def report_case(
    *,
    case_id: str,
    records: list[ConsumptionRecord],
    policy: BudgetPolicy,
    price_pack: PricePack | None = None,
    model_id: str = "default",
    loop_events: list[str] | None = None,
    median_tokens: int | None = None,
    anomaly_factor: int = 3,
) -> CostReport:
    """Produce a CostReport for a case.

    Args:
        case_id: The case identifier.
        records: Per-stage and per-capability consumption records.
        policy: Budget policy (clamped to ceilings at load).
        price_pack: Optional price data for cost calculation.
        model_id: Model identifier for price lookup.
        loop_events: Optional list of loop-detected step ids from §3.30.
        median_tokens: Tenant median tokens for anomaly detection.
        anomaly_factor: Multiplier for the anomaly threshold.

    Returns:
        A :class:`CostReport`.
    """
    # Clamp policy
    effective_policy, policy_notices = _clamp_policy(policy)

    if not records:
        return CostReport(
            case_id=case_id,
            status=ReportFlag.ABSTAIN_NO_CONSUMPTION_RECORDS,
            flags=[ReportFlag.ABSTAIN_NO_CONSUMPTION_RECORDS],
            dimensions=[],
            top_contributors=[],
            breaches=[],
            cost=None,
            cost_label="",
            anomalies=[],
            gaps=[],
            policy_notices=policy_notices,
        )

    # Aggregate totals
    total_mc = sum(r.model_calls for r in records)
    total_tokens_in = sum(r.input_tokens for r in records)
    total_tokens_out = sum(r.output_tokens for r in records)
    total_tokens = total_tokens_in + total_tokens_out
    total_tc = sum(r.tool_calls for r in records)
    total_steps = sum(r.steps for r in records)
    sum((r.elapsed_seconds for r in records), Decimal("0"))

    # Dimensions
    dims = [
        DimensionResult(
            "model_calls",
            effective_policy.max_model_calls,
            total_mc,
            _share(total_mc, effective_policy.max_model_calls),
            _flag_for_share(_share(total_mc, effective_policy.max_model_calls)),
        ),
        DimensionResult(
            "tokens",
            effective_policy.max_tokens,
            total_tokens,
            _share(total_tokens, effective_policy.max_tokens),
            _flag_for_share(_share(total_tokens, effective_policy.max_tokens)),
        ),
        DimensionResult(
            "tool_calls",
            effective_policy.max_tool_calls,
            total_tc,
            _share(total_tc, effective_policy.max_tool_calls),
            _flag_for_share(_share(total_tc, effective_policy.max_tool_calls)),
        ),
        DimensionResult(
            "steps",
            effective_policy.max_steps,
            total_steps,
            _share(total_steps, effective_policy.max_steps),
            _flag_for_share(_share(total_steps, effective_policy.max_steps)),
        ),
    ]

    flags: list[ReportFlag] = []
    has_breach = any(d.flag == "BREACH" for d in dims)
    has_warning = any(d.flag == "WARNING" for d in dims)
    if has_breach:
        flags.append(ReportFlag.FLAG_BREACH)
    elif has_warning:
        flags.append(ReportFlag.FLAG_WARNING)

    # Breach entries
    breaches = [
        BreachEntry(
            dimension=r.stage_id,
            capability_id=r.capability_id,
            outcome=r.breach_outcome,
        )
        for r in records
        if r.is_breach
    ]

    # Top-5 contributors
    by_tokens = sorted(records, key=lambda r: r.input_tokens + r.output_tokens, reverse=True)
    top_contributors = list(dict.fromkeys(r.capability_id for r in by_tokens))[:5]

    # Cost
    cost, cost_label = _compute_cost(total_tokens_in, total_tokens_out, model_id, price_pack)
    if cost is None:
        flags.append(ReportFlag.OBS_PRICE_UNAVAILABLE)

    # Gaps (stages missing records — simplified: empty stage_id means missing)
    [r.stage_id for r in records if not r.stage_id]

    # Anomalies
    anomalies: list[AnomalyEntry] = []
    if loop_events:
        for step_id in loop_events:
            anomalies.append(AnomalyEntry("LOOP", "", f"loop detected at {step_id}"))
    if median_tokens is not None and total_tokens > median_tokens * anomaly_factor:
        anomalies.append(
            AnomalyEntry(
                "COST_ABOVE_MEDIAN",
                "",
                f"tokens {total_tokens} > {anomaly_factor}x median {median_tokens}",
            )
        )

    if policy_notices:
        flags.append(ReportFlag.NEEDS_REVIEW_POLICY_ABOVE_CEILING)

    # Partial if any stage has empty stage_id
    missing_stages = [r for r in records if not r.stage_id]
    status = (
        ReportFlag.REPORT_PARTIAL
        if (missing_stages or policy_notices)
        else ReportFlag.REPORT_PROVIDED
    )

    return CostReport(
        case_id=case_id,
        status=status,
        flags=flags,
        dimensions=dims,
        top_contributors=top_contributors,
        breaches=breaches,
        cost=cost,
        cost_label=cost_label,
        anomalies=anomalies,
        gaps=[r.stage_id for r in missing_stages],
        policy_notices=policy_notices,
    )


# ---------------------------------------------------------------------------
# Forecast
# ---------------------------------------------------------------------------


def forecast_workflow(
    *,
    workflow_id: str,
    capability_maxima: list[CapabilityDeclaredMax],
    policy: BudgetPolicy,
) -> CostForecast:
    """Forecast the worst-case per dimension for a workflow (T4d).

    Args:
        workflow_id: The workflow identifier.
        capability_maxima: Declared per-capability maxima.
        policy: Budget policy (clamped to ceilings at load).

    Returns:
        A :class:`CostForecast`.
    """
    effective_policy, _ = _clamp_policy(policy)

    total_mc = sum(c.max_model_calls for c in capability_maxima)
    total_tokens = sum(c.max_input_tokens for c in capability_maxima)
    total_elapsed = sum((c.max_solver_seconds for c in capability_maxima), Decimal("0"))

    dims = [
        DimensionResult(
            "model_calls",
            effective_policy.max_model_calls,
            total_mc,
            _share(total_mc, effective_policy.max_model_calls),
            _flag_for_share(_share(total_mc, effective_policy.max_model_calls)),
        ),
        DimensionResult(
            "tokens",
            effective_policy.max_tokens,
            total_tokens,
            _share(total_tokens, effective_policy.max_tokens),
            _flag_for_share(_share(total_tokens, effective_policy.max_tokens)),
        ),
        DimensionResult(
            "elapsed_seconds",
            effective_policy.max_elapsed_seconds,
            int(total_elapsed),
            _share(int(total_elapsed), effective_policy.max_elapsed_seconds),
            _flag_for_share(_share(int(total_elapsed), effective_policy.max_elapsed_seconds)),
        ),
    ]

    exceeds = [d.dimension for d in dims if d.flag == "BREACH"]
    status = ReportFlag.NEEDS_REVIEW_FORECAST_EXCEEDS if exceeds else ReportFlag.REPORT_PROVIDED

    return CostForecast(
        workflow_id=workflow_id,
        status=status,
        dimensions=dims,
        exceeds=exceeds,
    )


# ---------------------------------------------------------------------------
# Tenant rollup
# ---------------------------------------------------------------------------


def tenant_rollup(
    *,
    tenant_id: str,
    period: str,
    case_reports: list[CostReport],
    price_pack: PricePack | None = None,
    model_id: str = "default",
) -> TenantRollup:
    """Produce a TenantRollup from a list of case reports (T4g)."""
    total_mc = sum(
        (d.consumed for r in case_reports for d in r.dimensions if d.dimension == "model_calls"),
        0,
    )
    total_tokens = sum(
        (d.consumed for r in case_reports for d in r.dimensions if d.dimension == "tokens"),
        0,
    )
    breach_count = sum(1 for r in case_reports if ReportFlag.FLAG_BREACH in r.flags)

    cost: Decimal | None = None
    if price_pack is not None:
        price = price_pack.prices_per_million.get(model_id)
        if price is not None:
            cost = (Decimal(total_tokens) * price / Decimal("1000000")).quantize(
                Decimal("0.000001"), rounding=ROUND_HALF_UP
            )

    return TenantRollup(
        tenant_id=tenant_id,
        period=period,
        case_count=len(case_reports),
        total_model_calls=total_mc,
        total_tokens=total_tokens,
        total_cost=cost,
        breach_count=breach_count,
    )
