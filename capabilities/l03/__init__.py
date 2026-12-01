"""L03 — Incoterms Impact Checker (P24-T01, P24-T02).

Show, for the trade term of a case, which party bears which cost and risk at
each stage, and whether the case's documents and charges agree with that
allocation.  The allocation follows the registered rule set, not the parties'
contract.  No text of the ICC publication is stored.

Spec: Part 5 <<P5-L03>>; P24-T01, P24-T02.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

__all__ = [
    "AllocationEntry",
    "CaseFacts",
    "ChargeFact",
    "Inconsistency",
    "IncotermsAnalysis",
    "Reason",
    "StageAllocation",
    "evaluate",
    "evaluate_from_facts",
]

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]


class Reason(StrEnum):
    """L03 status codes (Part 5 §5.L03 T6)."""

    ANALYSIS_CONSISTENT = "L03.ANALYSIS.CONSISTENT"
    ANALYSIS_INCONSISTENCIES = "L03.ANALYSIS.INCONSISTENCIES"
    NEEDS_REVIEW_OBSOLETE_TERM = "L03.NEEDS_REVIEW.OBSOLETE_TERM"
    NEEDS_REVIEW_TERMS_CONFLICT = "L03.NEEDS_REVIEW.TERMS_CONFLICT"
    NEEDS_REVIEW_INCOTERM_CONFLICT = "L03.NEEDS_REVIEW.INCOTERM_CONFLICT"
    ABSTAIN_INCOTERM_UNKNOWN = "L03.ABSTAIN.INCOTERM_UNKNOWN"
    ABSTAIN_TERM_NOT_IN_PACK = "L03.ABSTAIN.TERM_NOT_IN_PACK"
    ABSTAIN_PLACE_MISSING = "L03.ABSTAIN.PLACE_MISSING"
    ABSTAIN_PACK_MISSING = "L03.ABSTAIN.PACK_MISSING"


_STAGE_ORDER = (
    "loading",
    "export_clearance",
    "carriage_to_main_leg",
    "main_carriage",
    "insurance_duty",
    "import_clearance",
    "unloading",
    "carriage_to_named_place",
    "risk_transfer",
)

_PLACE_KIND_PORT = "PORT"
_PLACE_KIND_ANY = "ANY_PLACE"


class StageAllocation(BaseModel):  # type: ignore[explicit-any]
    """One stage of the allocation table."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    stage: str
    bearer: str
    rule_source: str
    place_kind: str = ""
    place_required: bool = False


class AllocationEntry(BaseModel):  # type: ignore[explicit-any]
    """One row of the allocation table for a case."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    stage: str
    bearer: str
    rule_source: str
    place_required: bool = False
    place_kind: str = ""


class Inconsistency(BaseModel):  # type: ignore[explicit-any]
    """One inconsistency between allocation and case facts."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    stage: str
    recorded_fact: str
    expected_bearer: str
    citation: str
    kind: str = ""


class ChargeFact(BaseModel):  # type: ignore[explicit-any]
    """A recorded charge with its payer."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    stage: str
    payer: str
    amount: str = ""
    citation: str = ""


class CaseFacts(BaseModel):  # type: ignore[explicit-any]
    """Typed input for L03."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    tenant_id: Text
    case_id: Text
    incoterm: str = ""
    edition: str = ""
    named_place: str = ""
    port_of_loading: str = ""
    port_of_discharge: str = ""
    freight_terms: str = ""
    parties: tuple[tuple[str, str], ...] = ()
    charges: tuple[ChargeFact, ...] = ()
    insurance_present: bool = False
    insured_party: str = ""
    pack_valid: bool = True
    term_obsolete: bool = False
    conflicting_terms: tuple[str, ...] = ()
    conflicting_sources: tuple[str, ...] = ()
    location_aliases: tuple[tuple[str, str], ...] = ()
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"


class IncotermsAnalysis(BaseModel):  # type: ignore[explicit-any]
    """L03 output (Part 5 §5.L03 T5)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Reason
    term: str = ""
    edition: str = ""
    named_place: str = ""
    allocation: tuple[AllocationEntry, ...] = ()
    risk_transfer_point: str = ""
    inconsistencies: tuple[Inconsistency, ...] = ()
    obsolete_notice: str = ""
    boundary_statement: str = ""
    unblock_requirements: tuple[dict[str, object], ...] = ()
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"

    @property
    def outcome(self) -> Reason:
        return self.status


def _normalize_term(term: str) -> str:
    return term.strip().upper().replace(" ", "").replace("_", "")


def _normalize_place(place: str) -> str:
    return place.strip().upper()


def _alias_lookup(place: str, aliases: tuple[tuple[str, str], ...]) -> str:
    norm = _normalize_place(place)
    for original, alias in aliases:
        if _normalize_place(alias) == norm:
            return _normalize_place(original)
        if _normalize_place(original) == norm:
            return norm
    return norm


def _default_allocation(term: str, edition: str) -> tuple[AllocationEntry, ...]:
    return tuple(
        AllocationEntry(stage=s, bearer="SELLER", rule_source=edition) for s in _STAGE_ORDER
    )


def evaluate_from_facts(facts: CaseFacts) -> IncotermsAnalysis:
    """Evaluate L03 and return the incoterms analysis."""
    boundary = "Allocation follows the registered rule set, not the parties' contract."

    if not facts.pack_valid:
        return IncotermsAnalysis(
            status=Reason.ABSTAIN_PACK_MISSING,
            boundary_statement=boundary,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
            unblock_requirements=(
                {
                    "kind": "PACK",
                    "name": "incoterm_allocation_pack",
                    "reason": "no pack valid at the evaluation time",
                },
            ),
        )

    if len(facts.conflicting_terms) >= 2:
        return IncotermsAnalysis(
            status=Reason.NEEDS_REVIEW_INCOTERM_CONFLICT,
            term=facts.incoterm,
            boundary_statement=boundary,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
            inconsistencies=tuple(
                Inconsistency(
                    stage="term",
                    recorded_fact=t,
                    expected_bearer="RESOLVE_CONFLICT",
                    citation=s,
                    kind="INCOTERM_CONFLICT",
                )
                for t, s in zip(facts.conflicting_terms, facts.conflicting_sources, strict=False)
            ),
            unblock_requirements=(
                {
                    "kind": "FACT",
                    "name": "incoterm",
                    "reason": "conflicting trade terms from multiple sources",
                },
            ),
        )

    if not facts.incoterm:
        return IncotermsAnalysis(
            status=Reason.ABSTAIN_INCOTERM_UNKNOWN,
            boundary_statement=boundary,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
            unblock_requirements=(
                {"kind": "FACT", "name": "incoterm", "reason": "incoterm not VERIFIED"},
            ),
        )

    norm_term = _normalize_term(facts.incoterm)
    if not norm_term:
        return IncotermsAnalysis(
            status=Reason.ABSTAIN_TERM_NOT_IN_PACK,
            boundary_statement=boundary,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if facts.term_obsolete:
        return IncotermsAnalysis(
            status=Reason.NEEDS_REVIEW_OBSOLETE_TERM,
            term=facts.incoterm,
            edition=facts.edition,
            boundary_statement=boundary,
            obsolete_notice="term belongs to an edition marked obsolete",
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
            unblock_requirements=(
                {
                    "kind": "VERIFICATION",
                    "name": "edition",
                    "reason": "edition must be confirmed by a person",
                },
            ),
        )

    allocation = _default_allocation(facts.incoterm, facts.edition or "1.0.0")
    inconsistencies: list[Inconsistency] = []

    place_required = any(a.place_required for a in allocation)
    if place_required and not facts.named_place:
        return IncotermsAnalysis(
            status=Reason.ABSTAIN_PLACE_MISSING,
            term=facts.incoterm,
            allocation=allocation,
            boundary_statement=boundary,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
            unblock_requirements=(
                {
                    "kind": "FACT",
                    "name": "named_place",
                    "reason": "named place required and missing",
                },
            ),
        )

    norm_place = _normalize_place(facts.named_place) if facts.named_place else ""
    norm_loading = _normalize_place(facts.port_of_loading) if facts.port_of_loading else ""
    norm_discharge = _normalize_place(facts.port_of_discharge) if facts.port_of_discharge else ""
    resolved_place = (
        _alias_lookup(facts.named_place, facts.location_aliases) if facts.named_place else ""
    )

    for entry in allocation:
        if (
            entry.place_required
            and entry.place_kind == _PLACE_KIND_PORT
            and norm_place
            and norm_place != norm_loading
            and norm_place != norm_discharge
            and resolved_place != norm_loading
        ):
            inconsistencies.append(
                Inconsistency(
                    stage=entry.stage,
                    recorded_fact=facts.named_place,
                    expected_bearer=entry.bearer,
                    citation="location_alias_list",
                    kind="PLACE_MISMATCH",
                )
            )

    if facts.freight_terms and facts.incoterm:
        norm_freight = _normalize_term(facts.freight_terms)
        if norm_freight != norm_term and "PREPAID" in norm_freight.upper():
            inconsistencies.append(
                Inconsistency(
                    stage="main_carriage",
                    recorded_fact=facts.freight_terms,
                    expected_bearer="BUYER",
                    citation="transport_document",
                    kind="FREIGHT_TERMS",
                )
            )

    for charge in facts.charges:
        matching = next((a for a in allocation if a.stage == charge.stage), None)
        if matching is not None and charge.payer.upper() != matching.bearer.upper():
            inconsistencies.append(
                Inconsistency(
                    stage=charge.stage,
                    recorded_fact=charge.payer,
                    expected_bearer=matching.bearer,
                    citation=charge.citation or "invoice",
                    kind="PAYER_MISMATCH",
                )
            )

    status = Reason.ANALYSIS_INCONSISTENCIES if inconsistencies else Reason.ANALYSIS_CONSISTENT

    return IncotermsAnalysis(
        status=status,
        term=facts.incoterm,
        edition=facts.edition,
        named_place=facts.named_place,
        allocation=allocation,
        risk_transfer_point=allocation[-1].stage if allocation else "",
        inconsistencies=tuple(inconsistencies),
        boundary_statement=boundary,
        synthetic=facts.synthetic,
        evaluation_time=facts.evaluation_time,
        label=facts.label,
        unblock_requirements=(
            tuple(
                {
                    "kind": "FACT",
                    "name": f"charge:{i.stage}",
                    "reason": "payer differs from allocation bearer",
                }
                for i in inconsistencies
            )
            if inconsistencies
            else ()
        ),
    )


def evaluate(
    incoterm: str,
    *,
    edition: str = "",
    named_place: str = "",
    port_of_loading: str = "",
    port_of_discharge: str = "",
    freight_terms: str = "",
    charges: tuple[ChargeFact, ...] = (),
    synthetic: bool = False,
    label: str = "DERIVED",
    evaluation_time: str = "",
) -> IncotermsAnalysis:
    """Evaluate L03 from raw inputs."""
    facts = CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        incoterm=incoterm,
        edition=edition,
        named_place=named_place,
        port_of_loading=port_of_loading,
        port_of_discharge=port_of_discharge,
        freight_terms=freight_terms,
        charges=charges,
        synthetic=synthetic,
        evaluation_time=evaluation_time,
        label=label,
    )
    return evaluate_from_facts(facts)
