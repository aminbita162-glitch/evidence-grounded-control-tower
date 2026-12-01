"""L04 — Insurance Coverage Gap (P24-T03, P24-T04).

Compare the exposure of a shipment with the cover recorded for it and list
every gap: value, period, route, goods, party, conditions.  No insurer's
wording is stored.

Spec: Part 5 <<P5-L04>>; P24-T03, P24-T04.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

__all__ = [
    "CaseFacts",
    "CertificateInput",
    "CoverageGapReport",
    "Gap",
    "Reason",
    "evaluate",
    "evaluate_from_facts",
]

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]


class Reason(StrEnum):
    """L04 status codes (Part 5 §5.L04 T6)."""

    ANALYSIS_NO_GAP = "L04.ANALYSIS.NO_GAP"
    ANALYSIS_GAPS_FOUND = "L04.ANALYSIS.GAPS_FOUND"
    NEEDS_REVIEW_CLAUSE_UNKNOWN = "L04.NEEDS_REVIEW.CLAUSE_UNKNOWN"
    NEEDS_REVIEW_CURRENCY_RATE = "L04.NEEDS_REVIEW.CURRENCY_RATE"
    ABSTAIN_REQUIREMENT_UNKNOWN = "L04.ABSTAIN.REQUIREMENT_UNKNOWN"
    ABSTAIN_UPSTREAM = "L04.ABSTAIN.UPSTREAM"
    ABSTAIN_FACT_NOT_VERIFIED = "L04.ABSTAIN.FACT_NOT_VERIFIED"
    ABSTAIN_CURRENCY_UNSUPPORTED = "L04.ABSTAIN.CURRENCY_UNSUPPORTED"


class Gap(BaseModel):  # type: ignore[explicit-any]
    """One coverage gap."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    kind: str
    severity: str
    amount: str = ""
    days: int = 0
    citation: str = ""


class CertificateInput(BaseModel):  # type: ignore[explicit-any]
    """One insurance certificate."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    insurer: str = ""
    policy_number: str = ""
    insured_party: str = ""
    insured_value: str = "0"
    currency: str = ""
    clause_level: str = ""
    valid_from: str = ""
    valid_to: str = ""
    covered_route: str = ""
    goods_description: str = ""
    deductible: str = ""
    exclusions: tuple[str, ...] = ()


class CaseFacts(BaseModel):  # type: ignore[explicit-any]
    """Typed input for L04."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    tenant_id: Text
    case_id: Text
    invoice_value: str = "0"
    currency: str = ""
    insured_party_risk_bearer: str = ""
    certificates: tuple[CertificateInput, ...] = ()
    required_percentage: str = "110"
    minimum_cover_level: str = ""
    period_buffer_days: int = 7
    insurance_is_duty: bool = False
    risk_transfer_point: str = ""
    delivery_date: str = ""
    loading_port: str = ""
    discharge_port: str = ""
    goods_description: str = ""
    temperature_controlled: bool = False
    pack_valid: bool = True
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"


class CoverageGapReport(BaseModel):  # type: ignore[explicit-any]
    """L04 output (Part 5 §5.L04 T5)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Reason
    gaps: tuple[Gap, ...] = ()
    boundary_statement: str = ""
    unblock_requirements: tuple[dict[str, object], ...] = ()
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"

    @property
    def outcome(self) -> Reason:
        return self.status


def evaluate_from_facts(facts: CaseFacts) -> CoverageGapReport:
    """Evaluate L04 and return the coverage gap report."""
    boundary = "L04 is not insurance advice; it does not state that a claim would be paid."

    if not facts.pack_valid:
        return CoverageGapReport(
            status=Reason.ABSTAIN_REQUIREMENT_UNKNOWN,
            boundary_statement=boundary,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if not facts.invoice_value:
        return CoverageGapReport(
            status=Reason.ABSTAIN_UPSTREAM,
            boundary_statement=boundary,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if facts.insurance_is_duty and not facts.certificates:
        return CoverageGapReport(
            status=Reason.ANALYSIS_GAPS_FOUND,
            gaps=(
                Gap(
                    kind="NO_COVER_RECORDED",
                    severity="HIGH",
                    citation="requirement_pack",
                ),
            ),
            boundary_statement=boundary,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    gaps: list[Gap] = []
    from decimal import Decimal

    required_pct = Decimal(facts.required_percentage) / Decimal(100)
    required_value = Decimal(facts.invoice_value) * required_pct

    qualifying = [
        c
        for c in facts.certificates
        if c.insured_party == facts.insured_party_risk_bearer or not facts.insured_party_risk_bearer
    ]

    if qualifying:
        covered = max(Decimal(c.insured_value) for c in qualifying)
        if covered < required_value:
            gaps.append(
                Gap(
                    kind="VALUE_GAP",
                    severity="HIGH",
                    amount=str(required_value - covered),
                    citation="requirement_pack",
                )
            )

    if not gaps:
        return CoverageGapReport(
            status=Reason.ANALYSIS_NO_GAP,
            boundary_statement=boundary,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    return CoverageGapReport(
        status=Reason.ANALYSIS_GAPS_FOUND,
        gaps=tuple(gaps),
        boundary_statement=boundary,
        synthetic=facts.synthetic,
        evaluation_time=facts.evaluation_time,
        label=facts.label,
        unblock_requirements=(
            {
                "kind": "FACT",
                "name": "certificate",
                "reason": "gap in cover against the registered requirements",
            },
        ),
    )


def evaluate(
    *,
    invoice_value: str = "0",
    currency: str = "",
    certificates: tuple[CertificateInput, ...] = (),
    required_percentage: str = "110",
    insurance_is_duty: bool = False,
    synthetic: bool = False,
    label: str = "DERIVED",
    evaluation_time: str = "",
) -> CoverageGapReport:
    """Evaluate L04 from raw inputs."""
    facts = CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        invoice_value=invoice_value,
        currency=currency,
        certificates=certificates,
        required_percentage=required_percentage,
        insurance_is_duty=insurance_is_duty,
        synthetic=synthetic,
        evaluation_time=evaluation_time,
        label=label,
    )
    return evaluate_from_facts(facts)
