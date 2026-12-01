"""Golden test case for K12 (P23-T05)."""

from __future__ import annotations

from capabilities.k12 import (
    CaseFacts,
    GoodsFact,
    K13Outcome,
    PriorityAdvice,
    evaluate_from_facts,
)


def _make_facts() -> CaseFacts:
    return CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        goods=(
            GoodsFact(
                goods_description="medical supplies",
                classification_code="3002",
                temperature_requirement="cold",
            ),
        ),
        k13_outcome=K13Outcome(),
        shelf_life_remaining=10,
        planned_release_time=2,
        synthetic=True,
    )


def _make_rule_pack() -> dict[str, object]:
    return {
        "critical_ranges": [{"prefix": "30"}],
        "time_sensitive_ranges": [{"prefix": "09"}],
    }


def scenario(n: int) -> tuple[CaseFacts, PriorityAdvice]:
    facts = _make_facts()
    report = evaluate_from_facts(facts, _make_rule_pack())
    return facts, report


def check_scenario(n: int) -> None:
    _, report = scenario(n)
    if report.status.value not in (
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
    ):
        raise ValueError(f"unexpected status for scenario {n}: {report.status.value}")
