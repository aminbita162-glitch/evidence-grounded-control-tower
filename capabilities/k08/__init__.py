"""K08 — Truck & Slot Coordinator (P23-T01, P23-T02).

Assign released containers to trucks and terminal or depot slots so they
leave before charges start, within capacity, and in order of priority.
K08 never books, confirms, or cancels anything; the plan is a proposal.

Spec: Part 5 <<P5-K08>>; P23-T01, P23-T02.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from kernel.lib.assignment import (
    AssignmentInput,
    ContainerSpec,
    ResourceSpec,
    build_and_solve,
)

__all__ = [
    "AssignmentView",
    "CaseFacts",
    "Reason",
    "SlotGrid",
    "TruckTimeline",
    "evaluate",
    "evaluate_from_facts",
]

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]


class Reason(StrEnum):
    """K08 status codes (Part 5 §5.K08 T6)."""

    PLAN_OPTIMAL = "K08.PLAN.OPTIMAL"
    PLAN_FEASIBLE_NOT_PROVEN = "K08.PLAN.FEASIBLE_NOT_PROVEN"
    PLAN_INDICATIVE = "K08.PLAN.INDICATIVE"
    NEEDS_REVIEW_UNASSIGNED = "K08.NEEDS_REVIEW.UNASSIGNED"
    NEEDS_REVIEW_VERIFIER_MISMATCH = "K08.NEEDS_REVIEW.VERIFIER_MISMATCH"
    ABSTAIN_CAPACITY_DATA_MISSING = "K08.ABSTAIN.CAPACITY_DATA_MISSING"
    ABSTAIN_CLOCK_MISSING = "K08.ABSTAIN.CLOCK_MISSING"
    ABSTAIN_TIME_LIMIT_NO_SOLUTION = "K08.ABSTAIN.TIME_LIMIT_NO_SOLUTION"


class Record(BaseModel):  # type: ignore[explicit-any]
    """Base frozen record."""

    model_config = ConfigDict(frozen=True, extra="forbid")


class ContainerInput(Record):  # type: ignore[explicit-any]
    """One container to assign."""

    container_id: Text
    ready_time: int
    free_time_expiry: int
    daily_charge: str = "0"
    priority_weight: int = 1
    delivery_window_close: int | None = None


class SlotInput(Record):  # type: ignore[explicit-any]
    """One slot window."""

    slot_id: Text
    capacity: int = 1
    window_start: int = 0
    window_end: int = 9999
    cost_per_assignment: str = "0"
    cut_off: int | None = None


class TruckInput(Record):  # type: ignore[explicit-any]
    """One truck."""

    truck_id: Text
    capacity: int = 1
    window_start: int = 0
    window_end: int = 9999
    cost_per_trip: str = "0"


class CaseFacts(Record):  # type: ignore[explicit-any]
    """Typed input for K08."""

    tenant_id: Text
    case_id: Text
    containers: tuple[ContainerInput, ...]
    slots: tuple[SlotInput, ...] = ()
    trucks: tuple[TruckInput, ...] = ()
    penalty_weights: dict[str, int] = {}
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"


@dataclass(frozen=True, slots=True)
class AssignmentView:
    """One assignment in the output view."""

    container_id: str
    resource_id: str
    pickup_day: int
    slack: int


@dataclass(frozen=True, slots=True)
class SlotGrid:
    """Slot-grid view data."""

    slots: tuple[tuple[str, int, int, int], ...] = ()


@dataclass(frozen=True, slots=True)
class TruckTimeline:
    """Truck timeline view data."""

    trucks: tuple[tuple[str, int, int], ...] = ()


class AssignmentReport(BaseModel):  # type: ignore[explicit-any]
    """K08 output (Part 5 §5.K08 T5)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Reason
    assignments: tuple[dict[str, object], ...] = ()
    cost_breakdown: dict[str, str] = {}
    unassigned: tuple[dict[str, object], ...] = ()
    sensitivity: tuple[dict[str, object], ...] = ()
    slot_grid: tuple[dict[str, object], ...] = ()
    truck_timelines: tuple[dict[str, object], ...] = ()
    optimality: str = ""
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"
    unblock_requirements: tuple[dict[str, object], ...] = ()

    @property
    def outcome(self) -> Reason:
        """Return the status as the outcome."""
        return self.status


def _to_container_spec(c: ContainerInput) -> ContainerSpec:
    """Convert K08 container to assignment core spec."""
    return ContainerSpec(
        container_id=c.container_id,
        ready_time=c.ready_time,
        free_time_expiry=c.free_time_expiry,
        daily_charge=c.daily_charge,
        priority_weight=c.priority_weight,
        delivery_window_close=c.delivery_window_close,
    )


def _to_resource_specs(
    slots: tuple[SlotInput, ...], trucks: tuple[TruckInput, ...]
) -> tuple[ResourceSpec, ...]:
    """Convert K08 slots and trucks to assignment core resources."""
    result: list[ResourceSpec] = []
    for s in slots:
        result.append(
            ResourceSpec(
                resource_id=s.slot_id,
                kind="slot",
                capacity=s.capacity,
                window_start=s.window_start,
                window_end=s.window_end,
                cost_per_assignment=s.cost_per_assignment,
                cut_off=s.cut_off,
            )
        )
    for t in trucks:
        result.append(
            ResourceSpec(
                resource_id=t.truck_id,
                kind="truck",
                capacity=t.capacity,
                window_start=t.window_start,
                window_end=t.window_end,
                cost_per_assignment=t.cost_per_trip,
            )
        )
    return tuple(result)


def evaluate_from_facts(
    facts: CaseFacts,
) -> AssignmentReport:
    """Evaluate K08 and return the report.

    Args:
        facts: Typed K08 input facts.

    Returns:
        The K08 assignment report with status, assignments, and sensitivity.
    """
    if not facts.slots and not facts.trucks:
        return AssignmentReport(
            status=Reason.ABSTAIN_CAPACITY_DATA_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
            unblock_requirements=(
                {"kind": "FEED", "name": "slot_data", "reasons": ["no slot or truck data"]},
            ),
        )

    containers = tuple(_to_container_spec(c) for c in facts.containers)
    resources = _to_resource_specs(facts.slots, facts.trucks)
    weights = facts.penalty_weights or {"lateness": 100, "unassigned": 10000}
    inp = AssignmentInput(
        containers=containers,
        resources=resources,
        penalty_weights=weights,
    )

    outcome = build_and_solve(inp)

    if not outcome.verified:
        return AssignmentReport(
            status=Reason.NEEDS_REVIEW_VERIFIER_MISMATCH,
            assignments=tuple(
                {"container_id": a[0], "resource_id": a[1], "pickup_day": a[2], "slack": a[3]}
                for a in outcome.plan.assignments
            ),
            cost_breakdown=outcome.plan.cost_breakdown,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if outcome.plan.unassigned and outcome.plan.status.value != "TIMEOUT":
        status = Reason.NEEDS_REVIEW_UNASSIGNED
    elif outcome.plan.status.value == "TIMEOUT":
        status = Reason.ABSTAIN_TIME_LIMIT_NO_SOLUTION
    elif outcome.plan.status.value == "FEASIBLE":
        status = Reason.PLAN_FEASIBLE_NOT_PROVEN
    elif facts.label not in ("DERIVED", "OFFICIAL"):
        status = Reason.PLAN_INDICATIVE
    else:
        status = Reason.PLAN_OPTIMAL

    unblock: list[dict[str, object]] = []
    if outcome.plan.unassigned:
        unblock.append(
            {"kind": "FACT", "name": "container_assignment", "reasons": ["unassigned containers"]}
        )

    return AssignmentReport(
        status=status,
        assignments=tuple(
            {"container_id": a[0], "resource_id": a[1], "pickup_day": a[2], "slack": a[3]}
            for a in outcome.plan.assignments
        ),
        cost_breakdown=outcome.plan.cost_breakdown,
        unassigned=tuple(
            {
                "container_id": u.container_id,
                "reason": u.reason.value,
                "binding_constraint": u.binding_constraint,
                "daily_charge": u.daily_charge,
            }
            for u in outcome.plan.unassigned
        ),
        sensitivity=tuple(
            {
                "resource_id": e.resource_id,
                "added_capacity": e.added_capacity,
                "cost_reduction": e.cost_reduction,
                "affected_containers": e.affected_containers,
            }
            for e in outcome.plan.sensitivity.entries
        ),
        slot_grid=tuple(
            {
                "slot_id": s.slot_id,
                "capacity": s.capacity,
                "window_start": s.window_start,
                "window_end": s.window_end,
            }
            for s in facts.slots
        ),
        truck_timelines=tuple(
            {
                "truck_id": t.truck_id,
                "window_start": t.window_start,
                "window_end": t.window_end,
            }
            for t in facts.trucks
        ),
        optimality="optimal" if outcome.plan.optimal else "feasible",
        synthetic=facts.synthetic,
        evaluation_time=facts.evaluation_time,
        label=facts.label,
        unblock_requirements=tuple(unblock),
    )


def evaluate(
    containers: tuple[ContainerInput, ...],
    slots: tuple[SlotInput, ...],
    trucks: tuple[TruckInput, ...],
    *,
    synthetic: bool = False,
    label: str = "DERIVED",
    evaluation_time: str = "",
    penalty_weights: dict[str, int] | None = None,
) -> AssignmentReport:
    """Evaluate K08 from raw inputs (convenience wrapper)."""
    facts = CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        containers=containers,
        slots=slots,
        trucks=trucks,
        penalty_weights=penalty_weights or {},
        synthetic=synthetic,
        evaluation_time=evaluation_time,
        label=label,
    )
    return evaluate_from_facts(facts)
