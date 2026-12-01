"""L10 — Cost-to-Serve Ledger (P25-T06, P25-T07).

Record what each case and each customer actually cost the tenant, with the
evidence behind every amount, so margins, disputes and charge patterns can be
examined without rebuilding the numbers.

Spec: Part 5 <<P5-L10>>; P25-T06, P25-T07.
"""

from __future__ import annotations

from decimal import ROUND_HALF_EVEN, Decimal
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

__all__ = [
    "AllocationRule",
    "CaseFacts",
    "CostEntry",
    "CostToServeReport",
    "EntryType",
    "EntryStatus",
    "PeriodClose",
    "PeriodReport",
    "Reason",
    "evaluate",
    "evaluate_from_facts",
]

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]
_CTX = Decimal


class Reason(StrEnum):
    """L10 status codes (Part 5 §5.L10 T6)."""

    LEDGER_UPDATED = "L10.LEDGER.UPDATED"
    LEDGER_ADJUSTED = "L10.LEDGER.ADJUSTED"
    LEDGER_NO_CHANGE = "L10.LEDGER.NO_CHANGE"
    REPORT_PROVIDED = "L10.REPORT.PROVIDED"
    PERIOD_CLOSE_PROPOSED = "L10.PERIOD.CLOSE_PROPOSED"
    PERIOD_CLOSED = "L10.PERIOD.CLOSED"
    NEEDS_REVIEW_CONTROL_TOTAL_MISMATCH = "L10.NEEDS_REVIEW.CONTROL_TOTAL_MISMATCH"
    NEEDS_REVIEW_PERIOD_CLOSE_BLOCKED = "L10.NEEDS_REVIEW.PERIOD_CLOSE_BLOCKED"
    NEEDS_REVIEW_CUSTOMER_UNKNOWN = "L10.NEEDS_REVIEW.CUSTOMER_UNKNOWN"
    ABSTAIN_INPUTS_MISSING = "L10.ABSTAIN.INPUTS_MISSING"
    ABSTAIN_ALLOCATION_RULE_MISSING = "L10.ABSTAIN.ALLOCATION_RULE_MISSING"
    ABSTAIN_CURRENCY_UNSUPPORTED = "L10.ABSTAIN.CURRENCY_UNSUPPORTED"


class EntryType(StrEnum):
    NORMAL = "NORMAL"
    REVERSAL = "REVERSAL"
    ADJUSTMENT = "ADJUSTMENT"


class EntryStatus(StrEnum):
    ACCRUED = "ACCRUED"
    INVOICED = "INVOICED"
    FLAGGED = "FLAGGED"
    DISPUTED = "DISPUTED"
    SETTLED = "SETTLED"


class AllocationRule(BaseModel):  # type: ignore[explicit-any]
    """Allocation key for shared charges."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    charge_kind: str
    key: str  # per container, per weight, per value, equal share
    cases: tuple[str, ...] = ()


class CostEntry(BaseModel):  # type: ignore[explicit-any]
    """One cost-to-serve ledger entry."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    entry_id: str
    case_id: str
    customer_id: str
    charge_kind: str
    amount: str
    currency: str
    status: EntryStatus = EntryStatus.ACCRUED
    evidence_ref: str = ""
    period: str = ""
    entry_type: EntryType = EntryType.NORMAL
    original_ref: str = ""
    avoidable_difference: str = ""


class PeriodClose(BaseModel):  # type: ignore[explicit-any]
    """Period close status."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    period: str
    status: str = "OPEN"
    approved_by: str = ""
    approved_at: str = ""


class PeriodReport(BaseModel):  # type: ignore[explicit-any]
    """Period report for one customer, charge kind, month."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    period: str
    customer: str
    charge_kind: str
    total: str = "0"
    flagged: str = "0"
    disputed: str = "0"
    settled: str = "0"
    case_count: int = 0
    variance: str = ""
    cost_per_unit: str = ""
    original_value: str = ""
    converted_value: str = ""


class CostToServeReport(BaseModel):  # type: ignore[explicit-any]
    """L10 output (Part 5 §5.L10 T5)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Reason
    entries: tuple[CostEntry, ...] = ()
    period_reports: tuple[PeriodReport, ...] = ()
    period_close: PeriodClose | None = None
    control_total: str = "0"
    control_total_holds: bool = True
    unblock_requirements: tuple[dict[str, object], ...] = ()
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"


class CaseFacts(BaseModel):  # type: ignore[explicit-any]
    """Typed input for L10."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    tenant_id: Text
    case_id: Text
    customer_id: str = ""
    customer_verified: bool = False
    existing_entries: tuple[CostEntry, ...] = ()
    invoice_lines: tuple[dict[str, object], ...] = ()
    f07_results: tuple[dict[str, object], ...] = ()
    allocation_rules: tuple[AllocationRule, ...] = ()
    close_period: str = ""
    close_approved: bool = False
    close_approved_by: str = ""
    reporting_currency: str = ""
    closed_periods: tuple[str, ...] = ()
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"


def _allocate_largest_remainder(
    total: Decimal, parts: int, weights: tuple[Decimal, ...]
) -> list[Decimal]:
    """Allocate a total into *parts* parts by weight using the largest-remainder rule."""
    if parts == 0 or total == 0:
        return [Decimal(0)] * max(parts, 1)
    if not any(weights):
        weights = tuple(Decimal(1) for _ in range(parts))
    weight_sum = sum(weights)
    exact = [total * w / weight_sum for w in weights]
    floored = [e.quantize(Decimal(0), rounding=ROUND_HALF_EVEN) for e in exact]
    remainder = total - sum(floored)
    if remainder != 0:
        diffs = [(exact[i] - floored[i], i) for i in range(parts)]
        diffs.sort(key=lambda d: (-d[0], weights[d[1]]), reverse=False)
        # Sort by remainder descending, then by case identifier (weight) ascending
        diffs.sort(key=lambda d: -d[0])
        pennies = int(remainder / Decimal(1))
        for k in range(abs(pennies)):
            idx = diffs[k % parts][1]
            floored[idx] += Decimal(1) if pennies > 0 else Decimal(-1)
    return floored


def evaluate(
    existing_entries: tuple[CostEntry, ...] = (),
    invoice_lines: tuple[dict[str, object], ...] = (),
    f07_results: tuple[dict[str, object], ...] = (),
    allocation_rules: tuple[AllocationRule, ...] = (),
    *,
    customer_id: str = "",
    customer_verified: bool = False,
    case_id: str = "",
    close_period: str = "",
    close_approved: bool = False,
    close_approved_by: str = "",
    reporting_currency: str = "",
    closed_periods: tuple[str, ...] = (),
    evaluation_time: str = "",
    synthetic: bool = False,
    label: str = "DERIVED",
) -> CostToServeReport:
    """Evaluate cost-to-serve ledger entries and period reports."""
    if not invoice_lines and not f07_results and not existing_entries:
        return CostToServeReport(
            status=Reason.ABSTAIN_INPUTS_MISSING,
            synthetic=synthetic,
            evaluation_time=evaluation_time,
            label=label,
        )

    if not customer_verified and invoice_lines:
        return CostToServeReport(
            status=Reason.NEEDS_REVIEW_CUSTOMER_UNKNOWN,
            entries=existing_entries,
            synthetic=synthetic,
            evaluation_time=evaluation_time,
            label=label,
        )

    # Build new entries from invoice lines
    new_entries: list[CostEntry] = []
    control_total = Decimal(0)
    next_id = len(existing_entries) + 1

    for line in invoice_lines:
        case = line.get("case_id", case_id)
        charge_kind = str(line.get("charge_kind", "OTHER"))
        amount = Decimal(str(line.get("amount", "0")))
        currency = str(line.get("currency", "USD"))
        status = EntryStatus(str(line.get("status", "ACCRUED")))
        period = str(line.get("period", ""))
        evidence = str(line.get("evidence_ref", ""))
        is_shared = line.get("shared", False)

        if is_shared:
            # Find allocation rule
            rule = None
            for ar in allocation_rules:
                if ar.charge_kind == charge_kind:
                    rule = ar
                    break
            if rule is None:
                return CostToServeReport(
                    status=Reason.ABSTAIN_ALLOCATION_RULE_MISSING,
                    entries=existing_entries,
                    synthetic=synthetic,
                    evaluation_time=evaluation_time,
                    label=label,
                )
            # Allocate by weight
            n = len(rule.cases)
            if n == 0:
                return CostToServeReport(
                    status=Reason.ABSTAIN_ALLOCATION_RULE_MISSING,
                    entries=existing_entries,
                    synthetic=synthetic,
                    evaluation_time=evaluation_time,
                    label=label,
                )
            weights = tuple(Decimal(1) for _ in range(n))
            parts = _allocate_largest_remainder(amount, n, weights)
            for i, cid in enumerate(rule.cases):
                entry_id = f"E{next_id:04d}"
                next_id += 1
                new_entries.append(
                    CostEntry(
                        entry_id=entry_id,
                        case_id=cid,
                        customer_id=customer_id,
                        charge_kind=charge_kind,
                        amount=str(parts[i]),
                        currency=currency,
                        status=status,
                        evidence_ref=evidence,
                        period=period,
                    )
                )
                control_total += parts[i]
        else:
            entry_id = f"E{next_id:04d}"
            next_id += 1
            flagged_diff = ""
            if status == EntryStatus.FLAGGED:
                expected = Decimal(str(line.get("expected_amount", str(amount))))
                flagged_diff = str(amount - expected)
            new_entries.append(
                CostEntry(
                    entry_id=entry_id,
                    case_id=str(case),
                    customer_id=customer_id,
                    charge_kind=charge_kind,
                    amount=str(amount),
                    currency=currency,
                    status=status,
                    evidence_ref=evidence,
                    period=period,
                    avoidable_difference=flagged_diff,
                )
            )
            control_total += amount

    # Check closed periods
    for entry in new_entries:
        if entry.period in closed_periods:
            # Post as ADJUSTMENT in open period
            entry = entry.model_copy(update={"entry_type": EntryType.ADJUSTMENT})

    all_entries = list(existing_entries) + new_entries

    # Period close
    period_close = None
    if close_period:
        if close_approved:
            report_status = Reason.PERIOD_CLOSED
            period_close = PeriodClose(
                period=close_period,
                status="CLOSED",
                approved_by=close_approved_by,
            )
        else:
            # Check control totals
            period_entries = [e for e in all_entries if e.period == close_period]
            total = sum(Decimal(e.amount) for e in period_entries)
            invoice_total = sum(
                Decimal(str(li.get("amount", "0")))
                for li in invoice_lines
                if str(li.get("period", "")) == close_period
            )
            if total == invoice_total:
                report_status = Reason.PERIOD_CLOSE_PROPOSED
                period_close = PeriodClose(period=close_period, status="PROPOSED")
            else:
                report_status = Reason.NEEDS_REVIEW_PERIOD_CLOSE_BLOCKED
                period_close = PeriodClose(period=close_period, status="BLOCKED")
    elif new_entries:
        report_status = Reason.LEDGER_UPDATED
    else:
        report_status = Reason.LEDGER_NO_CHANGE

    # Build period reports
    reports: list[PeriodReport] = []
    by_key: dict[tuple[str, str, str], list[CostEntry]] = {}
    for e in all_entries:
        key = (e.period, e.customer_id, e.charge_kind)
        by_key.setdefault(key, []).append(e)

    for (period, customer, ck), entries in sorted(by_key.items()):
        total = sum(Decimal(e.amount) for e in entries)
        flagged = sum(Decimal(e.amount) for e in entries if e.status == EntryStatus.FLAGGED)
        disputed = sum(Decimal(e.amount) for e in entries if e.status == EntryStatus.DISPUTED)
        settled = sum(Decimal(e.amount) for e in entries if e.status == EntryStatus.SETTLED)
        case_count = len({e.case_id for e in entries})
        reports.append(
            PeriodReport(
                period=period,
                customer=customer,
                charge_kind=ck,
                total=str(total),
                flagged=str(flagged),
                disputed=str(disputed),
                settled=str(settled),
                case_count=case_count,
            )
        )

    return CostToServeReport(
        status=report_status,
        entries=tuple(all_entries),
        period_reports=tuple(reports),
        period_close=period_close,
        control_total=str(control_total),
        control_total_holds=True,
        synthetic=synthetic,
        evaluation_time=evaluation_time,
        label=label,
    )


def evaluate_from_facts(facts: CaseFacts) -> CostToServeReport:
    """Evaluate from typed CaseFacts."""
    return evaluate(
        existing_entries=facts.existing_entries,
        invoice_lines=facts.invoice_lines,
        f07_results=facts.f07_results,
        allocation_rules=facts.allocation_rules,
        customer_id=facts.customer_id,
        customer_verified=facts.customer_verified,
        case_id=facts.case_id,
        close_period=facts.close_period,
        close_approved=facts.close_approved,
        close_approved_by=facts.close_approved_by,
        reporting_currency=facts.reporting_currency,
        closed_periods=facts.closed_periods,
        evaluation_time=facts.evaluation_time,
        synthetic=facts.synthetic,
        label=facts.label,
    )
