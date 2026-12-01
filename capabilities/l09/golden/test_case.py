"""Golden test case for L09 (P24-T07)."""

from __future__ import annotations

from capabilities.l09 import (
    CaseFacts,
    QuoteComparison,
    QuoteInput,
    QuoteLine,
    evaluate_from_facts,
)


def _make_facts() -> CaseFacts:
    return CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        quotations=(
            QuoteInput(
                provider="CarrierA",
                validity_start="2026-01-01",
                validity_end="2026-12-31",
                lines=(
                    QuoteLine(
                        charge_name="ocean freight",
                        canonical_charge="OCEAN_FREIGHT",
                        basis="per_container",
                        amount="1500",
                        currency="USD",
                        locator="line1",
                    ),
                ),
                currency="USD",
                cross_check_available=True,
            ),
            QuoteInput(
                provider="CarrierB",
                validity_start="2026-01-01",
                validity_end="2026-12-31",
                lines=(
                    QuoteLine(
                        charge_name="ocean freight",
                        canonical_charge="OCEAN_FREIGHT",
                        basis="per_container",
                        amount="1600",
                        currency="USD",
                        locator="line1",
                    ),
                ),
                currency="USD",
                cross_check_available=True,
            ),
        ),
        container_count=2,
        synthetic=True,
    )


def scenario(n: int) -> tuple[CaseFacts, QuoteComparison]:
    facts = _make_facts()
    report = evaluate_from_facts(facts)
    return facts, report


def check_scenario(n: int) -> None:
    _, report = scenario(n)
    if report.status.value not in (
        "L09.COMPARISON.PROVIDED",
        "L09.COMPARISON.PARTIAL",
        "L09.NORMALIZED.SINGLE",
    ):
        raise ValueError(f"unexpected status for scenario {n}: {report.status.value}")
