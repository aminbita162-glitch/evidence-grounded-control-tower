"""Golden test case for K08 (P23-T01)."""

from __future__ import annotations

from capabilities.k08 import (
    AssignmentReport,
    CaseFacts,
    ContainerInput,
    SlotInput,
    TruckInput,
    evaluate_from_facts,
)


def _make_facts() -> CaseFacts:
    return CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        containers=(
            ContainerInput(container_id="C1", ready_time=0, free_time_expiry=5, daily_charge="100"),
        ),
        slots=(
            SlotInput(
                slot_id="S1", capacity=1, window_start=0, window_end=10, cost_per_assignment="200"
            ),
        ),
        trucks=(
            TruckInput(
                truck_id="T1", capacity=1, window_start=0, window_end=10, cost_per_trip="100"
            ),
        ),
        synthetic=True,
    )


def scenario(n: int) -> tuple[CaseFacts, AssignmentReport]:
    facts = _make_facts()
    report = evaluate_from_facts(facts)
    return facts, report


def check_scenario(n: int) -> None:
    _, report = scenario(n)
    if report.status.value not in (
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.FEASIBLE_NOT_PROVEN",
        "K08.PLAN.INDICATIVE",
    ):
        raise ValueError(f"unexpected status for scenario {n}: {report.status.value}")
