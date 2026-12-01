"""L08 — Container Return Planner (P23-T03, P23-T04).

Plan the return of empty containers to the right depot at the right time so
that detention charges stop as early as sensible, within depot windows,
line rules and truck availability.  L08 uses the shared assignment core
with return-specific constraints and the APPOINTMENTS feed.

Spec: Part 5 <<P5-L08>>; P23-T03, P23-T04.
"""

from __future__ import annotations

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
    "CaseFacts",
    "DepotInput",
    "Reason",
    "ReturnLineRule",
    "ReturnPlan",
    "TruckInput",
    "evaluate",
    "evaluate_from_facts",
]

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]


class Reason(StrEnum):
    """L08 status codes (Part 5 §5.L08 T6)."""

    PLAN_OPTIMAL = "L08.PLAN.OPTIMAL"
    PLAN_FEASIBLE_NOT_PROVEN = "L08.PLAN.FEASIBLE_NOT_PROVEN"
    PLAN_INDICATIVE = "L08.PLAN.INDICATIVE"
    NEEDS_REVIEW_UNASSIGNED = "L08.NEEDS_REVIEW.UNASSIGNED"
    NEEDS_REVIEW_APPOINTMENT_CONFLICT = "L08.NEEDS_REVIEW.APPOINTMENT_CONFLICT"
    NEEDS_REVIEW_VERIFIER_MISMATCH = "L08.NEEDS_REVIEW.VERIFIER_MISMATCH"
    ABSTAIN_RETURN_RULES_MISSING = "L08.ABSTAIN.RETURN_RULES_MISSING"
    ABSTAIN_CAPACITY_DATA_MISSING = "L08.ABSTAIN.CAPACITY_DATA_MISSING"
    ABSTAIN_CLOCK_MISSING = "L08.ABSTAIN.CLOCK_MISSING"
    ABSTAIN_TIME_LIMIT_NO_SOLUTION = "L08.ABSTAIN.TIME_LIMIT_NO_SOLUTION"


class Record(BaseModel):  # type: ignore[explicit-any]
    """Base frozen record."""

    model_config = ConfigDict(frozen=True, extra="forbid")


class ContainerReturnInput(Record):  # type: ignore[explicit-any]
    """One container to return."""

    container_id: Text
    container_type: str = ""
    owning_line: str = ""
    empty_ready_time: int = 0
    free_time_expiry: int = 9999
    daily_charge: str = "0"
    priority_weight: int = 1


class DepotInput(Record):  # type: ignore[explicit-any]
    """One depot window."""

    depot_id: Text
    capacity: int = 1
    window_start: int = 0
    window_end: int = 9999
    cost_per_assignment: str = "0"
    cut_off: int | None = None
    accepted_types: tuple[str, ...] = ()
    designated_lines: tuple[str, ...] = ()


class TruckInput(Record):  # type: ignore[explicit-any]
    """One truck."""

    truck_id: Text
    capacity: int = 1
    window_start: int = 0
    window_end: int = 9999
    cost_per_trip: str = "0"


class ReturnLineRule(Record):  # type: ignore[explicit-any]
    """Return rule per line (from the Return Rule Pack)."""

    line: Text
    designated_depots: tuple[str, ...] = ()
    accepted_types: tuple[str, ...] = ()
    opening_window_start: int = 0
    opening_window_end: int = 9999
    cut_off: int | None = None
    appointment_capacity: int = 1


class AppointmentInput(Record):  # type: ignore[explicit-any]
    """A confirmed appointment (fixed)."""

    container_id: Text
    depot_id: Text
    time: int


class CaseFacts(Record):  # type: ignore[explicit-any]
    """Typed input for L08."""

    tenant_id: Text
    case_id: Text
    containers: tuple[ContainerReturnInput, ...]
    depots: tuple[DepotInput, ...] = ()
    trucks: tuple[TruckInput, ...] = ()
    line_rules: tuple[ReturnLineRule, ...] = ()
    appointments: tuple[AppointmentInput, ...] = ()
    previous_plan: dict[str, str] = {}
    penalty_weights: dict[str, int] = {}
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"
    f03_clock_available: bool = True


class ReturnPlan(BaseModel):  # type: ignore[explicit-any]
    """L08 output (Part 5 §5.L08 T5)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Reason
    assignments: tuple[dict[str, object], ...] = ()
    fixed_appointments: tuple[dict[str, object], ...] = ()
    cost_breakdown: dict[str, str] = {}
    unassigned: tuple[dict[str, object], ...] = ()
    depot_utilisation: tuple[dict[str, object], ...] = ()
    plan_difference: tuple[dict[str, object], ...] = ()
    sensitivity: tuple[dict[str, object], ...] = ()
    optimality: str = ""
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"
    unblock_requirements: tuple[dict[str, object], ...] = ()

    @property
    def outcome(self) -> Reason:
        return self.status


def _line_rule_for(line: str, rules: tuple[ReturnLineRule, ...]) -> ReturnLineRule | None:
    """Find the return rule for a line."""
    for rule in rules:
        if rule.line == line:
            return rule
    return None


def _depot_accepts(depot: DepotInput, rule: ReturnLineRule | None, container_type: str) -> bool:
    """Check whether a depot accepts a container type."""
    if rule is not None:
        if depot.depot_id not in rule.designated_depots:
            return False
        if rule.accepted_types and container_type not in rule.accepted_types:
            return False
    return not (depot.accepted_types and container_type not in depot.accepted_types)


def evaluate_from_facts(facts: CaseFacts) -> ReturnPlan:
    """Evaluate L08 and return the plan."""
    if not facts.f03_clock_available:
        return ReturnPlan(
            status=Reason.ABSTAIN_CLOCK_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if not facts.depots and not facts.trucks:
        return ReturnPlan(
            status=Reason.ABSTAIN_CAPACITY_DATA_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    has_rules = bool(facts.line_rules)
    if not has_rules and facts.containers:
        for c in facts.containers:
            if c.owning_line:
                return ReturnPlan(
                    status=Reason.ABSTAIN_RETURN_RULES_MISSING,
                    synthetic=facts.synthetic,
                    evaluation_time=facts.evaluation_time,
                    label=facts.label,
                )

    containers = tuple(
        ContainerSpec(
            container_id=c.container_id,
            ready_time=c.empty_ready_time,
            free_time_expiry=c.free_time_expiry,
            daily_charge=c.daily_charge,
            priority_weight=c.priority_weight,
            container_type=c.container_type,
            owning_line=c.owning_line,
        )
        for c in facts.containers
    )

    resources: list[ResourceSpec] = []
    for d in facts.depots:
        if d.designated_lines:
            resources.append(
                ResourceSpec(
                    resource_id=d.depot_id,
                    kind="depot",
                    capacity=d.capacity,
                    window_start=d.window_start,
                    window_end=d.window_end,
                    cost_per_assignment=d.cost_per_assignment,
                    cut_off=d.cut_off,
                    accepted_types=frozenset(d.accepted_types),
                )
            )
        else:
            resources.append(
                ResourceSpec(
                    resource_id=d.depot_id,
                    kind="depot",
                    capacity=d.capacity,
                    window_start=d.window_start,
                    window_end=d.window_end,
                    cost_per_assignment=d.cost_per_assignment,
                    cut_off=d.cut_off,
                    accepted_types=frozenset(d.accepted_types),
                )
            )

    for t in facts.trucks:
        resources.append(
            ResourceSpec(
                resource_id=t.truck_id,
                kind="truck",
                capacity=t.capacity,
                window_start=t.window_start,
                window_end=t.window_end,
                cost_per_assignment=t.cost_per_trip,
            )
        )

    fixed: dict[str, str] = {}
    for appt in facts.appointments:
        fixed[appt.container_id] = appt.depot_id

    weights = facts.penalty_weights or {
        "lateness": 100,
        "unassigned": 10000,
    }
    inp = AssignmentInput(
        containers=containers,
        resources=tuple(resources),
        penalty_weights=weights,
        fixed_assignments={},
        previous_plan=facts.previous_plan,
    )

    outcome = build_and_solve(inp)

    if not outcome.verified:
        return ReturnPlan(
            status=Reason.NEEDS_REVIEW_VERIFIER_MISMATCH,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    appointment_conflict = False
    for appt in facts.appointments:
        depot = next((d for d in facts.depots if d.depot_id == appt.depot_id), None)
        if depot is not None and depot.cut_off is not None and appt.time > depot.cut_off:
            appointment_conflict = True
            break

    if appointment_conflict:
        return ReturnPlan(
            status=Reason.NEEDS_REVIEW_APPOINTMENT_CONFLICT,
            fixed_appointments=tuple(
                {"container_id": a.container_id, "depot_id": a.depot_id, "time": a.time}
                for a in facts.appointments
            ),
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

    plan_diff: list[dict[str, object]] = []
    if facts.previous_plan:
        for a in outcome.plan.assignments:
            cid = a[0]
            rid = a[1]
            prev = facts.previous_plan.get(cid)
            if prev is not None and prev != rid:
                plan_diff.append({"container_id": cid, "previous": prev, "current": rid})

    unblock: list[dict[str, object]] = []
    if outcome.plan.unassigned:
        unblock.append(
            {"kind": "FACT", "name": "container_return", "reasons": ["unassigned containers"]}
        )

    return ReturnPlan(
        status=status,
        assignments=tuple(
            {"container_id": a[0], "depot_id": a[1], "pickup_day": a[2], "slack": a[3]}
            for a in outcome.plan.assignments
        ),
        fixed_appointments=tuple(
            {"container_id": a.container_id, "depot_id": a.depot_id, "time": a.time}
            for a in facts.appointments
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
        depot_utilisation=tuple(
            {"depot_id": d.depot_id, "capacity": d.capacity} for d in facts.depots
        ),
        plan_difference=tuple(plan_diff),
        sensitivity=tuple(
            {
                "resource_id": e.resource_id,
                "added_capacity": e.added_capacity,
                "cost_reduction": e.cost_reduction,
                "affected_containers": e.affected_containers,
            }
            for e in outcome.plan.sensitivity.entries
        ),
        optimality="optimal" if outcome.plan.optimal else "feasible",
        synthetic=facts.synthetic,
        evaluation_time=facts.evaluation_time,
        label=facts.label,
        unblock_requirements=tuple(unblock),
    )


def evaluate(
    containers: tuple[ContainerReturnInput, ...],
    depots: tuple[DepotInput, ...],
    trucks: tuple[TruckInput, ...] = (),
    *,
    line_rules: tuple[ReturnLineRule, ...] = (),
    appointments: tuple[AppointmentInput, ...] = (),
    synthetic: bool = False,
    label: str = "DERIVED",
    evaluation_time: str = "",
) -> ReturnPlan:
    """Evaluate L08 from raw inputs."""
    facts = CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        containers=containers,
        depots=depots,
        trucks=trucks,
        line_rules=line_rules,
        appointments=appointments,
        synthetic=synthetic,
        evaluation_time=evaluation_time,
        label=label,
    )
    return evaluate_from_facts(facts)
