"""Golden test case for L06 (P25)."""

from __future__ import annotations

from capabilities.l06 import CaseFacts, CashFlowPlan, evaluate_from_facts


def _make_facts() -> CaseFacts:
    return CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        synthetic=True,
        evaluation_time="2026-01-01T00:00:00Z",
    )


def scenario(n: int) -> tuple[CaseFacts, CashFlowPlan]:
    facts = _make_facts()
    report = evaluate_from_facts(facts)
    return facts, report


def check_scenario(n: int) -> None:
    _, report = scenario(n)
    if not report.status.value.startswith("L06."):
        raise ValueError(f"unexpected status for scenario {n}: {report.status.value}")
