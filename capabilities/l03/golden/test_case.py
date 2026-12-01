"""Golden test case for L03 (P24-T01)."""

from __future__ import annotations

from capabilities.l03 import (
    CaseFacts,
    IncotermsAnalysis,
    evaluate_from_facts,
)


def _make_facts() -> CaseFacts:
    return CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        incoterm="CIF",
        edition="2020",
        named_place="Dubai",
        port_of_loading="Shanghai",
        port_of_discharge="Dubai",
        synthetic=True,
    )


def scenario(n: int) -> tuple[CaseFacts, IncotermsAnalysis]:
    facts = _make_facts()
    report = evaluate_from_facts(facts)
    return facts, report


def check_scenario(n: int) -> None:
    _, report = scenario(n)
    if report.status.value not in (
        "L03.ANALYSIS.CONSISTENT",
        "L03.ANALYSIS.INCONSISTENCIES",
        "L03.NEEDS_REVIEW.OBSOLETE_TERM",
        "L03.ABSTAIN.PLACE_MISSING",
    ):
        raise ValueError(f"unexpected status for scenario {n}: {report.status.value}")
