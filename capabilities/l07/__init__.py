"""L07 — Stock-Cover vs ETA (P24-T05, P24-T06).

Compare the tenant's stock cover with the arrival and release time of a
shipment and say by when the goods must be available to avoid a stock-out.

Spec: Part 5 <<P5-L07>>; P24-T05, P24-T06.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Context, Decimal
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

__all__ = [
    "CaseFacts",
    "InboundEntry",
    "LineInput",
    "Reason",
    "StockCoverReport",
    "evaluate",
    "evaluate_from_facts",
]

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]
_CTX = Context(prec=128)
_ZERO = Decimal(0)
_FRESHNESS_LIMIT_DAYS = 1


class Reason(StrEnum):
    """L07 status codes (Part 5 §5.L07 T6)."""

    ANALYSIS_COVERED = "L07.ANALYSIS.COVERED"
    ANALYSIS_TIGHT = "L07.ANALYSIS.TIGHT"
    ANALYSIS_STOCKOUT_RISK = "L07.ANALYSIS.STOCKOUT_RISK"
    ABSTAIN_STOCK_DATA_MISSING = "L07.ABSTAIN.STOCK_DATA_MISSING"
    ABSTAIN_STOCK_DATA_STALE = "L07.ABSTAIN.STOCK_DATA_STALE"
    ABSTAIN_CONSUMPTION_MISSING = "L07.ABSTAIN.CONSUMPTION_MISSING"
    ABSTAIN_ETA_MISSING = "L07.ABSTAIN.ETA_MISSING"
    ABSTAIN_LINE_UNMAPPED = "L07.ABSTAIN.LINE_UNMAPPED"
    ABSTAIN_UPSTREAM = "L07.ABSTAIN.UPSTREAM"


class InboundEntry(BaseModel):  # type: ignore[explicit-any]
    """An inbound quantity with its date."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    quantity: str
    date: str
    date_verified: bool = False


class LineInput(BaseModel):  # type: ignore[explicit-any]
    """One line in the stock-cover analysis."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    line_id: str
    on_hand: str = "0"
    consumption_rate: str = "0"
    safety_cover_days: int = 0
    inbound: tuple[InboundEntry, ...] = ()
    stock_as_of: str = ""


class CaseFacts(BaseModel):  # type: ignore[explicit-any]
    """Typed input for L07."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    tenant_id: Text
    case_id: Text
    lines: tuple[LineInput, ...] = ()
    eta: str = ""
    eta_verified: bool = False
    planned_release: str = ""
    transport_duration_days: int = 0
    clearance_duration_days: int = 0
    f03_free_time_expiry: str = ""
    f03_clock_available: bool = True
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"


class LineResult(BaseModel):  # type: ignore[explicit-any]
    """Per-line result of the stock-cover analysis."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    line_id: str
    cover_days: str = "0"
    stock_out_date: str = ""
    availability_date: str = ""
    shortfall_days: int = 0
    state: str = ""
    latest_acceptable_availability: str = ""
    latest_release_time: str = ""
    f03_margin: str = ""
    inbound_not_counted: tuple[dict[str, object], ...] = ()


class StockCoverReport(BaseModel):  # type: ignore[explicit-any]
    """L07 output (Part 5 §5.L07 T5)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Reason
    lines: tuple[LineResult, ...] = ()
    sensitivity: tuple[dict[str, object], ...] = ()
    unblock_requirements: tuple[dict[str, object], ...] = ()
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"

    @property
    def outcome(self) -> Reason:
        return self.status


def _parse_date(s: str) -> datetime:
    if not s:
        return datetime(2026, 1, 1)
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%SZ"):
        try:
            return datetime.strptime(s.replace("Z", ""), fmt)
        except ValueError:
            continue
    return datetime(2026, 1, 1)


def _days_between(a: datetime, b: datetime) -> int:
    return (b - a).days


def _cover_days(on_hand: str, rate: str) -> str:
    oh = Decimal(on_hand)
    r = Decimal(rate)
    if r <= 0:
        return "0"
    return str(_CTX.divide(oh, r))


def _worst_state(states: list[str]) -> Reason:
    if not states:
        return Reason.ABSTAIN_STOCK_DATA_MISSING
    if "STOCKOUT" in states:
        return Reason.ANALYSIS_STOCKOUT_RISK
    if "TIGHT" in states:
        return Reason.ANALYSIS_TIGHT
    return Reason.ANALYSIS_COVERED


def evaluate_from_facts(facts: CaseFacts) -> StockCoverReport:
    """Evaluate L07 and return the stock cover report."""
    if not facts.f03_clock_available:
        return StockCoverReport(
            status=Reason.ABSTAIN_UPSTREAM,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if not facts.eta_verified:
        return StockCoverReport(
            status=Reason.ABSTAIN_ETA_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    eval_time = (
        _parse_date(facts.evaluation_time) if facts.evaluation_time else datetime(2026, 1, 1)
    )
    results: list[LineResult] = []
    states: list[str] = []

    for line in facts.lines:
        if not line.stock_as_of:
            states.append("MISSING")
            results.append(LineResult(line_id=line.line_id, state="MISSING"))
            continue

        as_of = _parse_date(line.stock_as_of)
        if (eval_time - as_of).days > _FRESHNESS_LIMIT_DAYS:
            states.append("STALE")
            results.append(LineResult(line_id=line.line_id, state="STALE"))
            continue

        rate = Decimal(line.consumption_rate)
        if rate <= 0:
            states.append("MISSING")
            results.append(LineResult(line_id=line.line_id, state="MISSING"))
            continue

        cover = Decimal(_cover_days(line.on_hand, line.consumption_rate))
        stock_out_date = eval_time + timedelta(days=int(cover))
        availability_date = _parse_date(facts.eta) + timedelta(days=facts.clearance_duration_days)

        if facts.planned_release:
            availability_date = _parse_date(facts.planned_release) + timedelta(
                days=facts.transport_duration_days
            )

        shortfall = max(0, _days_between(stock_out_date, availability_date))
        cover_at_avail = cover - Decimal(shortfall)

        if shortfall > 0:
            state = "STOCKOUT"
        elif cover_at_avail < Decimal(line.safety_cover_days):
            state = "TIGHT"
        else:
            state = "COVERED"

        states.append(state)
        results.append(
            LineResult(
                line_id=line.line_id,
                cover_days=str(cover),
                stock_out_date=stock_out_date.strftime("%Y-%m-%d"),
                availability_date=availability_date.strftime("%Y-%m-%d"),
                shortfall_days=shortfall,
                state=state,
                latest_acceptable_availability=(
                    stock_out_date - timedelta(days=line.safety_cover_days)
                ).strftime("%Y-%m-%d"),
                latest_release_time=(
                    stock_out_date
                    - timedelta(days=line.safety_cover_days + facts.transport_duration_days)
                ).strftime("%Y-%m-%d"),
                f03_margin=facts.f03_free_time_expiry,
            )
        )

    status = _worst_state([r.state for r in results if r.state not in ("MISSING", "STALE")])
    if any(r.state == "MISSING" for r in results):
        status = Reason.ABSTAIN_STOCK_DATA_MISSING
    if any(r.state == "STALE" for r in results):
        status = Reason.ABSTAIN_STOCK_DATA_STALE

    return StockCoverReport(
        status=status,
        lines=tuple(results),
        sensitivity=tuple(
            {"line_id": r.line_id, "minus_20pct": "", "plus_20pct": ""} for r in results
        ),
        synthetic=facts.synthetic,
        evaluation_time=facts.evaluation_time,
        label=facts.label,
    )


def evaluate(
    lines: tuple[LineInput, ...] = (),
    *,
    eta: str = "",
    eta_verified: bool = False,
    synthetic: bool = False,
    label: str = "DERIVED",
    evaluation_time: str = "",
) -> StockCoverReport:
    """Evaluate L07 from raw inputs."""
    facts = CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        lines=lines,
        eta=eta,
        eta_verified=eta_verified,
        synthetic=synthetic,
        evaluation_time=evaluation_time,
        label=label,
    )
    return evaluate_from_facts(facts)
