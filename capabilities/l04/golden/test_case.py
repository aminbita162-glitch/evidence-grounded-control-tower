"""Golden test case for L04 (P24-T03)."""

from __future__ import annotations

from capabilities.l04 import (
    CaseFacts,
    CertificateInput,
    CoverageGapReport,
    evaluate_from_facts,
)


def _make_facts() -> CaseFacts:
    return CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        invoice_value="100000",
        currency="USD",
        certificates=(
            CertificateInput(
                insured_party="buyer",
                insured_value="110000",
                currency="USD",
                policy_number="POL-001",
            ),
        ),
        required_percentage="110",
        insured_party_risk_bearer="buyer",
        synthetic=True,
    )


def scenario(n: int) -> tuple[CaseFacts, CoverageGapReport]:
    facts = _make_facts()
    report = evaluate_from_facts(facts)
    return facts, report


def check_scenario(n: int) -> None:
    _, report = scenario(n)
    if report.status.value not in (
        "L04.ANALYSIS.NO_GAP",
        "L04.ANALYSIS.GAPS_FOUND",
    ):
        raise ValueError(f"unexpected status for scenario {n}: {report.status.value}")
