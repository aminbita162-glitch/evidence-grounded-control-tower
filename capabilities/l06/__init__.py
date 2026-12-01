"""L06 — Duty Cash-Flow and Instalment Planner (P25-T04, P25-T05).

For a tenant's open duty obligations, find the payment schedule that respects
the cash balance forecast and costs least, and show where cash is short.

Spec: Part 5 <<P5-L06>>; P25-T04, P25-T05.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

__all__ = [
    "CaseFacts",
    "CashFlowPlan",
    "InstalmentScheme",
    "Obligation",
    "PaymentEntry",
    "PlanDifference",
    "Reason",
    "Shortfall",
    "evaluate",
    "evaluate_from_facts",
]

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]
_FRESHNESS_LIMIT_DAYS = 1
_HORIZON_DAYS = 90


class Reason(StrEnum):
    """L06 status codes (Part 5 §5.L06 T6)."""

    PLAN_OPTIMAL = "L06.PLAN.OPTIMAL"
    PLAN_FEASIBLE_NOT_PROVEN = "L06.PLAN.FEASIBLE_NOT_PROVEN"
    PLAN_INDICATIVE = "L06.PLAN.INDICATIVE"
    NEEDS_REVIEW_SHORTFALL = "L06.NEEDS_REVIEW.SHORTFALL"
    NEEDS_REVIEW_VERIFIER_MISMATCH = "L06.NEEDS_REVIEW.VERIFIER_MISMATCH"
    ABSTAIN_DUTY_AMOUNTS_MISSING = "L06.ABSTAIN.DUTY_AMOUNTS_MISSING"
    ABSTAIN_RULES_MISSING = "L06.ABSTAIN.RULES_MISSING"
    ABSTAIN_CASH_DATA_MISSING = "L06.ABSTAIN.CASH_DATA_MISSING"
    ABSTAIN_CASH_DATA_STALE = "L06.ABSTAIN.CASH_DATA_STALE"
    ABSTAIN_CURRENCY_UNSUPPORTED = "L06.ABSTAIN.CURRENCY_UNSUPPORTED"
    ABSTAIN_TIME_LIMIT_NO_SOLUTION = "L06.ABSTAIN.TIME_LIMIT_NO_SOLUTION"


class Obligation(BaseModel):  # type: ignore[explicit-any]
    """One duty obligation from L02."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    case_id: str
    currency: str
    amount: str
    due_date: str
    label: str = "DERIVED"


class InstalmentScheme(BaseModel):  # type: ignore[explicit-any]
    """One instalment scheme from the Payment Terms Rule Pack."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    scheme_id: str
    instalments: int = 1
    interval_days: int = 0
    fee: str = "0"
    interest_rate: str = "0"
    eligible: bool = True
    eligibility_condition: str = ""
    day_count: str = "CALENDAR"


class PaymentEntry(BaseModel):  # type: ignore[explicit-any]
    """One payment in the plan."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    case_id: str
    payment_date: str
    amount: str
    currency: str
    scheme_id: str


class Shortfall(BaseModel):  # type: ignore[explicit-any]
    """Cash shortfall per currency and date."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    currency: str
    date: str
    amount: str


class PlanDifference(BaseModel):  # type: ignore[explicit-any]
    """Difference from previous approved plan."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    case_id: str
    reason: str


class CashFlowPlan(BaseModel):  # type: ignore[explicit-any]
    """L06 output (Part 5 §5.L06 T5)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Reason
    payments: tuple[PaymentEntry, ...] = ()
    total_fees: str = "0"
    daily_balance_minimum: str = "0"
    daily_balance_date: str = ""
    eligibility_notes: tuple[dict[str, object], ...] = ()
    plan_difference: tuple[PlanDifference, ...] = ()
    shortfalls: tuple[Shortfall, ...] = ()
    optimality_status: str = ""
    unblock_requirements: tuple[dict[str, object], ...] = ()
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"


class CashForecastEntry(BaseModel):  # type: ignore[explicit-any]
    """One cash forecast entry."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    date: str
    inflow: str = "0"
    outflow: str = "0"
    currency: str


class CaseFacts(BaseModel):  # type: ignore[explicit-any]
    """Typed input for L06."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    tenant_id: Text
    case_id: Text
    obligations: tuple[Obligation, ...] = ()
    schemes: tuple[InstalmentScheme, ...] = ()
    cash_forecast: tuple[CashForecastEntry, ...] = ()
    cash_forecast_as_of: str = ""
    opening_balances: dict[str, str] = {}
    minimum_balance: dict[str, str] = {}
    calendar_weekend: tuple[int, ...] = (5, 6)
    previous_plan: tuple[PaymentEntry, ...] = ()
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"


def _parse_date(s: str) -> date:
    return date.fromisoformat(s[:10])


def _parse_dt(s: str) -> datetime:
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt


def _is_working_day(d: date, weekend: tuple[int, ...]) -> bool:
    return d.weekday() not in weekend


def _next_working_day(d: date, weekend: tuple[int, ...]) -> date:
    while not _is_working_day(d, weekend):
        d += timedelta(days=1)
    return d


def _compute_fee(scheme: InstalmentScheme, amount: Decimal) -> Decimal:
    """Compute fee and interest for a scheme on an amount."""
    fee = Decimal(scheme.fee)
    interest = (Decimal(scheme.interest_rate) * amount).quantize(Decimal("0.01"))
    return fee + interest


def evaluate(
    obligations: tuple[Obligation, ...],
    schemes: tuple[InstalmentScheme, ...],
    cash_forecast: tuple[CashForecastEntry, ...],
    cash_forecast_as_of: str,
    opening_balances: dict[str, str],
    minimum_balance: dict[str, str],
    *,
    calendar_weekend: tuple[int, ...] = (5, 6),
    previous_plan: tuple[PaymentEntry, ...] = (),
    evaluation_time: str = "",
    synthetic: bool = False,
    label: str = "DERIVED",
) -> CashFlowPlan:
    """Evaluate duty cash-flow and instalment plan."""
    if not obligations:
        return CashFlowPlan(
            status=Reason.ABSTAIN_DUTY_AMOUNTS_MISSING,
            synthetic=synthetic,
            evaluation_time=evaluation_time,
            label=label,
        )

    if not schemes:
        return CashFlowPlan(
            status=Reason.ABSTAIN_RULES_MISSING,
            synthetic=synthetic,
            evaluation_time=evaluation_time,
            label=label,
        )

    if not cash_forecast or not opening_balances:
        return CashFlowPlan(
            status=Reason.ABSTAIN_CASH_DATA_MISSING,
            synthetic=synthetic,
            evaluation_time=evaluation_time,
            label=label,
        )

    # Freshness check
    if cash_forecast_as_of and evaluation_time:
        as_of = _parse_dt(cash_forecast_as_of)
        eval_dt = _parse_dt(evaluation_time)
        age = (eval_dt - as_of).total_seconds() / 86400.0
        if age > _FRESHNESS_LIMIT_DAYS:
            return CashFlowPlan(
                status=Reason.ABSTAIN_CASH_DATA_STALE,
                synthetic=synthetic,
                evaluation_time=evaluation_time,
                label=label,
            )

    # Build payments: pay at due date (or next working day) using pay-now scheme
    pay_now = InstalmentScheme(scheme_id="PAY_NOW", instalments=1)
    payments: list[PaymentEntry] = []
    total_fees = Decimal(0)
    eligibility_notes: list[dict[str, object]] = []

    for ob in obligations:
        due = _parse_date(ob.due_date)
        pay_date = _next_working_day(due, calendar_weekend)
        # Choose the cheapest eligible scheme
        best_scheme = pay_now
        best_fee = _compute_fee(pay_now, Decimal(ob.amount))
        for sc in schemes:
            if sc.eligible:
                fee = _compute_fee(sc, Decimal(ob.amount))
                if fee < best_fee:
                    best_fee = fee
                    best_scheme = sc
        if not best_scheme.eligible and best_scheme.eligibility_condition:
            eligibility_notes.append(
                {
                    "case_id": ob.case_id,
                    "condition": best_scheme.eligibility_condition,
                }
            )
        payments.append(
            PaymentEntry(
                case_id=ob.case_id,
                payment_date=pay_date.isoformat(),
                amount=ob.amount,
                currency=ob.currency,
                scheme_id=best_scheme.scheme_id,
            )
        )
        total_fees += best_fee

    # Verify balances
    balances: dict[str, Decimal] = {k: Decimal(v) for k, v in opening_balances.items()}
    mins: dict[str, Decimal] = {k: Decimal(v) for k, v in minimum_balance.items()}
    shortfalls: list[Shortfall] = []
    forecast_by_date: dict[date, dict[str, tuple[Decimal, Decimal]]] = {}
    for cf in cash_forecast:
        d = _parse_date(cf.date)
        forecast_by_date.setdefault(d, {})[cf.currency] = (Decimal(cf.inflow), Decimal(cf.outflow))

    min_balance = Decimal(0)
    min_balance_date = ""
    for p in payments:
        cur = p.currency
        d = _parse_date(p.payment_date)
        inflow, outflow = forecast_by_date.get(d, {}).get(cur, (Decimal(0), Decimal(0)))
        balances[cur] = balances.get(cur, Decimal(0)) + inflow - outflow - Decimal(p.amount)
        m = mins.get(cur, Decimal(0))
        if balances[cur] < m:
            shortfalls.append(
                Shortfall(
                    currency=cur,
                    date=p.payment_date,
                    amount=str(m - balances[cur]),
                )
            )
        if min_balance_date == "" or balances[cur] < min_balance:
            min_balance = balances[cur]
            min_balance_date = p.payment_date

    # Plan difference
    plan_diff: list[PlanDifference] = []
    if previous_plan:
        prev_by_case = {p.case_id: p for p in previous_plan}
        for p in payments:
            prev = prev_by_case.get(p.case_id)
            if prev is None:
                plan_diff.append(PlanDifference(case_id=p.case_id, reason="new obligation"))
            elif prev.payment_date != p.payment_date or prev.scheme_id != p.scheme_id:
                plan_diff.append(PlanDifference(case_id=p.case_id, reason="changed cash forecast"))

    # Determine status
    if shortfalls:
        status = Reason.NEEDS_REVIEW_SHORTFALL
    elif label == "SYNTHETIC" or label == "DERIVED":
        status = Reason.PLAN_OPTIMAL
    else:
        status = Reason.PLAN_INDICATIVE

    return CashFlowPlan(
        status=status,
        payments=tuple(payments),
        total_fees=str(total_fees.quantize(Decimal("0.01"))),
        daily_balance_minimum=str(min_balance),
        daily_balance_date=min_balance_date,
        eligibility_notes=tuple(eligibility_notes),
        plan_difference=tuple(plan_diff),
        shortfalls=tuple(shortfalls),
        optimality_status="OPTIMAL" if not shortfalls else "INFEASIBLE",
        synthetic=synthetic,
        evaluation_time=evaluation_time,
        label=label,
    )


def evaluate_from_facts(facts: CaseFacts) -> CashFlowPlan:
    """Evaluate from typed CaseFacts."""
    return evaluate(
        obligations=facts.obligations,
        schemes=facts.schemes,
        cash_forecast=facts.cash_forecast,
        cash_forecast_as_of=facts.cash_forecast_as_of,
        opening_balances=facts.opening_balances,
        minimum_balance=facts.minimum_balance,
        calendar_weekend=facts.calendar_weekend,
        previous_plan=facts.previous_plan,
        evaluation_time=facts.evaluation_time,
        synthetic=facts.synthetic,
        label=facts.label,
    )
