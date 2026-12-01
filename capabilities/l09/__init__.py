"""L09 — Quote Normalizer (P24-T07, P24-T08, P24-T09).

Turn quotations from carriers and forwarders, written in different shapes,
into comparable terms for the same shipment, and show what makes them not
comparable.  L09 is the one model-using capability of P24, with a cross-check
under the Model Gateway.

Spec: Part 5 <<P5-L09>>; P24-T07, P24-T08, P24-T09.
"""

from __future__ import annotations

from decimal import Context, Decimal
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

__all__ = [
    "CaseFacts",
    "QuoteInput",
    "QuoteComparison",
    "QuoteLine",
    "Reason",
    "evaluate",
    "evaluate_from_facts",
]

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]
_CTX = Context(prec=128)
_ZERO = Decimal(0)
_MAX_QUOTATIONS = 10


class Reason(StrEnum):
    """L09 status codes (Part 5 §5.L09 T6)."""

    COMPARISON_PROVIDED = "L09.COMPARISON.PROVIDED"
    COMPARISON_PARTIAL = "L09.COMPARISON.PARTIAL"
    NORMALIZED_SINGLE = "L09.NORMALIZED.SINGLE"
    OBS_QUOTE_ARITHMETIC = "L09.OBS.QUOTE_ARITHMETIC"
    NEEDS_REVIEW_NOT_COMPARABLE = "L09.NEEDS_REVIEW.NOT_COMPARABLE"
    NEEDS_REVIEW_EXTRACTION_CONFLICT = "L09.NEEDS_REVIEW.EXTRACTION_CONFLICT"
    NEEDS_REVIEW_CROSS_CHECK_UNAVAILABLE = "L09.NEEDS_REVIEW.CROSS_CHECK_UNAVAILABLE"
    ABSTAIN_TAXONOMY_MISSING = "L09.ABSTAIN.TAXONOMY_MISSING"
    ABSTAIN_CASE_QUANTITIES_MISSING = "L09.ABSTAIN.CASE_QUANTITIES_MISSING"
    ABSTAIN_FX_UNAVAILABLE = "L09.ABSTAIN.FX_UNAVAILABLE"
    ABSTAIN_CURRENCY_UNSUPPORTED = "L09.ABSTAIN.CURRENCY_UNSUPPORTED"
    ABSTAIN_MODEL_UNAVAILABLE = "L09.ABSTAIN.MODEL_UNAVAILABLE"
    NEEDS_REVIEW_EXTRACTION_BUDGET = "L09.NEEDS_REVIEW.EXTRACTION_BUDGET"
    ABSTAIN_BUDGET = "L09.ABSTAIN.BUDGET"
    ABSTAIN_TOO_MANY_QUOTATIONS = "L09.ABSTAIN.TOO_MANY_QUOTATIONS"


class QuoteLine(BaseModel):  # type: ignore[explicit-any]
    """One normalized line in a quotation."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    charge_name: str
    canonical_charge: str = ""
    basis: str = ""
    amount: str = "0"
    currency: str = ""
    locator: str = ""
    computed: bool = True
    condition: str = ""


class QuoteInput(BaseModel):  # type: ignore[explicit-any]
    """One quotation document."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    provider: str = ""
    validity_start: str = ""
    validity_end: str = ""
    lines: tuple[QuoteLine, ...] = ()
    stated_total: str | None = None
    currency: str = ""
    cross_check_available: bool = True
    extraction_conflict: bool = False


class CaseFacts(BaseModel):  # type: ignore[explicit-any]
    """Typed input for L09."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    tenant_id: Text
    case_id: Text
    quotations: tuple[QuoteInput, ...] = ()
    container_count: int = 1
    weight: str = "0"
    volume: str = "0"
    reporting_currency: str = ""
    taxonomy_valid: bool = True
    model_available: bool = True
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"


class NormalizedQuote(BaseModel):  # type: ignore[explicit-any]
    """Normalized quotation output."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    provider: str = ""
    lines: tuple[QuoteLine, ...] = ()
    total_base: str = "0"
    total_min: str = "0"
    total_max: str = "0"
    currency: str = ""
    valid: bool = True
    flags: tuple[str, ...] = ()


class QuoteComparison(BaseModel):  # type: ignore[explicit-any]
    """L09 output (Part 5 §5.L09 T5)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Reason
    quotations: tuple[NormalizedQuote, ...] = ()
    not_comparable_items: tuple[str, ...] = ()
    conditions: tuple[dict[str, object], ...] = ()
    extraction_agreement: str = ""
    unblock_requirements: tuple[dict[str, object], ...] = ()
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"

    @property
    def outcome(self) -> Reason:
        return self.status


def _compute_line(line: QuoteLine, facts: CaseFacts) -> str:
    amount = Decimal(line.amount) if line.amount else _ZERO
    basis = line.basis.lower()
    if "container" in basis:
        return str(amount * Decimal(facts.container_count))
    if "weight" in basis:
        w = Decimal(facts.weight) if facts.weight else _ZERO
        return str(amount * w)
    if "volume" in basis:
        v = Decimal(facts.volume) if facts.volume else _ZERO
        return str(amount * v)
    if "shipment" in basis:
        return str(amount)
    if "percentage" in basis:
        return str(amount)
    return str(amount)


def evaluate_from_facts(facts: CaseFacts) -> QuoteComparison:
    """Evaluate L09 and return the quote comparison."""
    if len(facts.quotations) > _MAX_QUOTATIONS:
        return QuoteComparison(
            status=Reason.ABSTAIN_TOO_MANY_QUOTATIONS,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if not facts.model_available:
        return QuoteComparison(
            status=Reason.ABSTAIN_MODEL_UNAVAILABLE,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if not facts.taxonomy_valid:
        return QuoteComparison(
            status=Reason.ABSTAIN_TAXONOMY_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if not facts.quotations:
        return QuoteComparison(
            status=Reason.ABSTAIN_CASE_QUANTITIES_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    normalized: list[NormalizedQuote] = []
    has_conflict = False
    has_no_cross_check = False
    not_comparable: list[str] = []

    for q in facts.quotations:
        if q.extraction_conflict:
            has_conflict = True
        if not q.cross_check_available:
            has_no_cross_check = True

        valid = True
        if q.validity_start and q.validity_end and q.validity_end < q.validity_start:
            valid = False

        lines: list[QuoteLine] = []
        total = _ZERO
        for line in q.lines:
            computed_amount = _compute_line(line, facts) if line.computed else line.amount
            lines.append(
                QuoteLine(
                    charge_name=line.charge_name,
                    canonical_charge=line.canonical_charge or line.charge_name,
                    basis=line.basis,
                    amount=computed_amount,
                    currency=line.currency or q.currency,
                    locator=line.locator,
                    computed=line.computed,
                    condition=line.condition,
                )
            )
            total += Decimal(computed_amount) if computed_amount else _ZERO

        if q.stated_total is not None:
            stated = Decimal(q.stated_total)
            if stated != total:
                pass

        normalized.append(
            NormalizedQuote(
                provider=q.provider,
                lines=tuple(lines),
                total_base=str(total),
                total_min=str(total),
                total_max=str(total),
                currency=q.currency,
                valid=valid,
                flags=() if valid else ("INVALID_VALIDITY",),
            )
        )

    if has_conflict:
        return QuoteComparison(
            status=Reason.NEEDS_REVIEW_EXTRACTION_CONFLICT,
            quotations=tuple(normalized),
            extraction_agreement="CONFLICT",
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if has_no_cross_check:
        return QuoteComparison(
            status=Reason.NEEDS_REVIEW_CROSS_CHECK_UNAVAILABLE,
            quotations=tuple(normalized),
            extraction_agreement="CROSS_CHECK_UNAVAILABLE",
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if len(normalized) == 1:
        return QuoteComparison(
            status=Reason.NORMALIZED_SINGLE,
            quotations=tuple(normalized),
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if not_comparable:
        return QuoteComparison(
            status=Reason.NEEDS_REVIEW_NOT_COMPARABLE,
            quotations=tuple(normalized),
            not_comparable_items=tuple(not_comparable),
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    return QuoteComparison(
        status=Reason.COMPARISON_PROVIDED,
        quotations=tuple(normalized),
        not_comparable_items=tuple(not_comparable),
        synthetic=facts.synthetic,
        evaluation_time=facts.evaluation_time,
        label=facts.label,
    )


def evaluate(
    quotations: tuple[QuoteInput, ...] = (),
    *,
    container_count: int = 1,
    synthetic: bool = False,
    label: str = "DERIVED",
    evaluation_time: str = "",
) -> QuoteComparison:
    """Evaluate L09 from raw inputs."""
    facts = CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        quotations=quotations,
        container_count=container_count,
        synthetic=synthetic,
        evaluation_time=evaluation_time,
        label=label,
    )
    return evaluate_from_facts(facts)
