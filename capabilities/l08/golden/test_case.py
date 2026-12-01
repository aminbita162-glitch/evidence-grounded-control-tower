"""Golden test case for L08 (P23-T03)."""

from __future__ import annotations

from capabilities.l08 import (
    CaseFacts,
    ContainerReturnInput,
    DepotInput,
    ReturnLineRule,
    ReturnPlan,
    TruckInput,
    evaluate_from_facts,
)


def _make_facts() -> CaseFacts:
    return CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        containers=(
            ContainerReturnInput(
                container_id="C1",
                container_type="standard",
                owning_line="L1",
                empty_ready_time=0,
                free_time_expiry=5,
                daily_charge="100",
            ),
        ),
        depots=(
            DepotInput(
                depot_id="D1",
                capacity=1,
                window_start=0,
                window_end=10,
                cost_per_assignment="200",
                accepted_types=("standard",),
            ),
        ),
        trucks=(
            TruckInput(
                truck_id="T1",
                capacity=1,
                window_start=0,
                window_end=10,
                cost_per_trip="100",
            ),
        ),
        line_rules=(
            ReturnLineRule(
                line="L1",
                designated_depots=("D1",),
                accepted_types=("standard",),
            ),
        ),
        synthetic=True,
    )


def scenario(n: int) -> tuple[CaseFacts, ReturnPlan]:
    facts = _make_facts()
    report = evaluate_from_facts(facts)
    return facts, report


def check_scenario(n: int) -> None:
    _, report = scenario(n)
    if report.status.value not in (
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
    ):
        raise ValueError(f"unexpected status for scenario {n}: {report.status.value}")
