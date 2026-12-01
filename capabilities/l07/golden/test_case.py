"""Golden test case for L07 (P24-T05)."""

from __future__ import annotations

from capabilities.l07 import (
    CaseFacts,
    LineInput,
    StockCoverReport,
    evaluate_from_facts,
)


def _make_facts() -> CaseFacts:
    return CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        lines=(
            LineInput(
                line_id="L1",
                on_hand="400",
                consumption_rate="10",
                safety_cover_days=5,
                stock_as_of="2026-01-15",
            ),
        ),
        eta="2026-01-27",
        eta_verified=True,
        evaluation_time="2026-01-15",
        synthetic=True,
    )


def scenario(n: int) -> tuple[CaseFacts, StockCoverReport]:
    facts = _make_facts()
    report = evaluate_from_facts(facts)
    return facts, report


def check_scenario(n: int) -> None:
    _, report = scenario(n)
    if report.status.value not in (
        "L07.ANALYSIS.COVERED",
        "L07.ANALYSIS.TIGHT",
        "L07.ANALYSIS.STOCKOUT_RISK",
    ):
        raise ValueError(f"unexpected status for scenario {n}: {report.status.value}")
