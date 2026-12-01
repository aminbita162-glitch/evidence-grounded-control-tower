"""Shared assignment core for K08 and L08 (P23-T01).

A container-to-resource assignment solver used by the Truck & Slot Coordinator
(K08) and the Container Return (L08).  The core builds a CP-SAT model,
solves it with one worker and a fixed seed, verifies the result with an
independent checker, and produces capacity-sensitivity re-solves.

Spec: Part 5 <<P5-K08>> T4, <<P5-L08>> T4; P23-T01.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import Decimal
from enum import StrEnum

__all__ = [
    "AssignmentInput",
    "AssignmentOutcome",
    "AssignmentPlan",
    "CapacitySensitivity",
    "ContainerSpec",
    "ResourceSpec",
    "SensitivityEntry",
    "SensitivityResult",
    "SolverStatus",
    "UnassignedReason",
    "build_and_solve",
    "brute_force_optimal",
    "verify_assignment",
]

_DOMAIN: str = "ctc/payload/v1"
_TIME_LIMIT_S: int = 20
_SOLVER_SEED: int = 42
_SENSITIVITY_LIMIT: int = 10
_SENSITIVITY_TIME_S: int = 5


class SolverStatus(StrEnum):
    """Solver optimality status."""

    OPTIMAL = "OPTIMAL"
    FEASIBLE = "FEASIBLE"
    INFEASIBLE = "INFEASIBLE"
    TIMEOUT = "TIMEOUT"


class UnassignedReason(StrEnum):
    """Why a container could not be assigned."""

    NO_SLOT_BEFORE_EXPIRY = "NO_SLOT_BEFORE_EXPIRY"
    NO_TRUCK = "NO_TRUCK"
    NO_CAPACITY = "NO_CAPACITY"
    NO_FEASIBLE_ASSIGNMENT = "NO_FEASIBLE_ASSIGNMENT"


@dataclass(frozen=True, slots=True)
class ContainerSpec:
    """One container to be assigned.

    Attributes:
        container_id: Unique identifier.
        ready_time: Earliest pickup time (day offset from evaluation).
        free_time_expiry: F03 free-time expiry (day offset).
        daily_charge: Charge per day after free-time expiry (decimal string).
        priority_weight: Weight for unassigned penalty (int, default 1).
        delivery_window_close: Latest delivery day (optional).
        container_type: Container type for return rules (L08).
        owning_line: Owning line for return rules (L08).
        empty_ready_time: Empty-ready day for return rules (L08).
        designation: Required designation for return (L08, optional).
    """

    container_id: str
    ready_time: int
    free_time_expiry: int
    daily_charge: str = "0"
    priority_weight: int = 1
    delivery_window_close: int | None = None
    container_type: str = ""
    owning_line: str = ""
    empty_ready_time: int | None = None
    designation: str | None = None


@dataclass(frozen=True, slots=True)
class ResourceSpec:
    """One resource (slot window or truck).

    Attributes:
        resource_id: Unique identifier.
        kind: "slot" or "truck".
        capacity: Maximum containers assignable.
        window_start: Earliest day the resource is available.
        window_end: Latest day the resource is available.
        cost_per_assignment: Cost charged when this resource is used.
        cut_off: Latest day a pickup can occur (slot cut-off).
        accepted_types: Container types accepted (empty = all).
    """

    resource_id: str
    kind: str
    capacity: int = 1
    window_start: int = 0
    window_end: int = 9999
    cost_per_assignment: str = "0"
    cut_off: int | None = None
    accepted_types: frozenset[str] = frozenset()


@dataclass(frozen=True, slots=True)
class AssignmentInput:
    """Full problem input for the assignment core.

    Attributes:
        containers: Containers to assign.
        resources: Available resources (slots and trucks).
        travel_times: Travel time in days between points (dict of (from, to) -> days).
        penalty_weights: Configuration weights for lateness and unassigned penalties.
        fixed_assignments: Confirmed appointments that consume capacity and never move.
        previous_plan: Previous plan for stability comparison (L08).
        time_limit_s: Solver time limit in seconds.
    """

    containers: tuple[ContainerSpec, ...]
    resources: tuple[ResourceSpec, ...]
    travel_times: dict[tuple[str, str], int] = field(default_factory=dict)
    penalty_weights: dict[str, int] = field(
        default_factory=lambda: {"lateness": 100, "unassigned": 10000}
    )
    fixed_assignments: dict[str, str] = field(default_factory=dict)
    previous_plan: dict[str, str] = field(default_factory=dict)
    time_limit_s: int = _TIME_LIMIT_S


@dataclass(frozen=True, slots=True)
class SensitivityEntry:
    """One capacity-sensitivity re-solve result."""

    resource_id: str
    added_capacity: int
    cost_reduction: str
    affected_containers: int


@dataclass(frozen=True, slots=True)
class CapacitySensitivity:
    """Capacity sensitivity analysis results."""

    entries: tuple[SensitivityEntry, ...] = ()


@dataclass(frozen=True, slots=True)
class UnassignedContainer:
    """One unassigned container with its reason."""

    container_id: str
    reason: UnassignedReason
    binding_constraint: str
    daily_charge: str


@dataclass(frozen=True, slots=True)
class AssignmentPlan:
    """The solver's assignment plan.

    Attributes:
        assignments: (container_id, resource_id, pickup_day, slack) tuples.
        cost_breakdown: Components of the total cost.
        unassigned: Unassigned containers with reasons.
        sensitivity: Capacity sensitivity analysis.
        status: Solver optimality status.
        optimal: Whether the plan is proven optimal.
    """

    assignments: tuple[tuple[str, str, int, int], ...]
    cost_breakdown: dict[str, str]
    unassigned: tuple[UnassignedContainer, ...]
    sensitivity: CapacitySensitivity
    status: SolverStatus
    optimal: bool
    total_cost: str = "0"


@dataclass(frozen=True, slots=True)
class AssignmentOutcome:
    """Full outcome including the plan and verification."""

    plan: AssignmentPlan
    verified: bool
    verifier_errors: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class SensitivityResult:
    """Sensitivity analysis wrapper."""

    entries: tuple[SensitivityEntry, ...]


def _compute_cost(
    container: ContainerSpec,
    resource: ResourceSpec,
    pickup_day: int,
    penalty_weights: dict[str, int],
) -> Decimal:
    """Compute the cost of one assignment.

    Cost = resource cost + projected F03 charges + lateness penalty.
    """
    cost = Decimal(resource.cost_per_assignment)
    if pickup_day > container.free_time_expiry:
        days_late = pickup_day - container.free_time_expiry
        cost += Decimal(container.daily_charge) * days_late
    if container.delivery_window_close is not None and pickup_day > container.delivery_window_close:
        lateness = pickup_day - container.delivery_window_close
        cost += Decimal(penalty_weights.get("lateness", 100)) * lateness
    return cost


def _unassigned_penalty(container: ContainerSpec, penalty_weights: dict[str, int]) -> Decimal:
    """Penalty for leaving a container unassigned (larger than any assigned cost)."""
    base = Decimal(penalty_weights.get("unassigned", 10000))
    return base * Decimal(container.priority_weight)


def _feasible(
    container: ContainerSpec,
    resource: ResourceSpec,
    pickup_day: int,
) -> bool:
    """Check whether a single assignment is feasible."""
    if pickup_day < container.ready_time:
        return False
    if resource.window_start > pickup_day or resource.window_end < pickup_day:
        return False
    if resource.cut_off is not None and pickup_day > resource.cut_off:
        return False
    return not (resource.accepted_types and container.container_type not in resource.accepted_types)


def _best_feasible_day(
    container: ContainerSpec,
    resource: ResourceSpec,
) -> int | None:
    """Find the earliest feasible pickup day for a container-resource pair."""
    start = max(container.ready_time, resource.window_start)
    end = min(
        resource.window_end
        if resource.cut_off is None
        else min(resource.window_end, resource.cut_off),
        container.free_time_expiry if container.free_time_expiry > 0 else 999999,
    )
    if container.delivery_window_close is not None:
        end = min(end, container.delivery_window_close)
    if start > end:
        return None
    return start


def _slack(container: ContainerSpec, resource: ResourceSpec, pickup_day: int) -> int:
    """Slack between pickup and the binding deadline."""
    bound = container.free_time_expiry
    if resource.cut_off is not None:
        bound = min(bound, resource.cut_off) if bound > 0 else resource.cut_off
    if container.delivery_window_close is not None:
        bound = min(bound, container.delivery_window_close)
    return bound - pickup_day


def brute_force_optimal(
    inp: AssignmentInput,
) -> AssignmentPlan:
    """Exhaustive optimal assignment for tiny instances (differential test oracle)."""
    containers = list(inp.containers)
    resources = list(inp.resources)
    if not containers:
        return AssignmentPlan(
            assignments=(),
            cost_breakdown={"total": "0", "trip_cost": "0", "f03_charges": "0", "lateness": "0"},
            unassigned=(),
            sensitivity=CapacitySensitivity(),
            status=SolverStatus.OPTIMAL,
            optimal=True,
            total_cost="0",
        )
    if not resources:
        unassigned = tuple(
            UnassignedContainer(
                c.container_id,
                UnassignedReason.NO_TRUCK
                if not any(r.kind == "truck" for r in resources)
                else UnassignedReason.NO_CAPACITY,
                "no resources",
                c.daily_charge,
            )
            for c in containers
        )
        return AssignmentPlan(
            assignments=(),
            cost_breakdown={
                "total": str(
                    sum(int(_unassigned_penalty(c, inp.penalty_weights)) for c in containers)
                ),
                "trip_cost": "0",
                "f03_charges": "0",
                "lateness": "0",
            },
            unassigned=unassigned,
            sensitivity=CapacitySensitivity(),
            status=SolverStatus.OPTIMAL,
            optimal=True,
        )

    best_cost: Decimal | None = None
    best_assignment: list[tuple[str, str, int, int]] = []
    best_unassigned: list[int] = list(range(len(containers)))

    def _search(
        idx: int,
        current_assignment: list[tuple[str, str, int, int]],
        used: dict[str, int],
        cost: Decimal,
        unassigned_list: list[int],
    ) -> None:
        nonlocal best_cost, best_assignment, best_unassigned
        if idx == len(containers):
            total = cost
            for ui in unassigned_list:
                total += _unassigned_penalty(containers[ui], inp.penalty_weights)
            if best_cost is None or total < best_cost:
                best_cost = total
                best_assignment = list(current_assignment)
                best_unassigned = list(unassigned_list)
            return
        container = containers[idx]
        for resource in resources:
            current_usage = used.get(resource.resource_id, 0)
            if current_usage >= resource.capacity:
                continue
            if (
                resource.resource_id in inp.fixed_assignments
                and inp.fixed_assignments[resource.resource_id] != container.container_id
            ):
                continue
            day = _best_feasible_day(container, resource)
            if day is None:
                continue
            if not _feasible(container, resource, day):
                continue
            new_used = dict(used)
            new_used[resource.resource_id] = current_usage + 1
            c = _compute_cost(container, resource, day, inp.penalty_weights)
            s = _slack(container, resource, day)
            current_assignment.append((container.container_id, resource.resource_id, day, s))
            _search(idx + 1, current_assignment, new_used, cost + c, unassigned_list)
            current_assignment.pop()
        new_unassigned = list(unassigned_list)
        new_unassigned.append(idx)
        _search(idx + 1, current_assignment, used, cost, new_unassigned)

    _search(0, [], {}, Decimal(0), [])

    unassigned = tuple(
        UnassignedContainer(
            containers[i].container_id,
            UnassignedReason.NO_FEASIBLE_ASSIGNMENT,
            "no feasible resource",
            containers[i].daily_charge,
        )
        for i in best_unassigned
    )

    trip_cost = Decimal(0)
    f03_charges = Decimal(0)
    lateness = Decimal(0)
    for cid, rid, day, _ in best_assignment:
        container = next(c for c in containers if c.container_id == cid)
        resource = next(r for r in resources if r.resource_id == rid)
        trip_cost += Decimal(resource.cost_per_assignment)
        if day > container.free_time_expiry:
            f03_charges += Decimal(container.daily_charge) * (day - container.free_time_expiry)
        if container.delivery_window_close is not None and day > container.delivery_window_close:
            lateness += Decimal(inp.penalty_weights.get("lateness", 100)) * (
                day - container.delivery_window_close
            )

    total = trip_cost + f03_charges + lateness
    for ui in best_unassigned:
        total += _unassigned_penalty(containers[ui], inp.penalty_weights)

    return AssignmentPlan(
        assignments=tuple(best_assignment),
        cost_breakdown={
            "total": str(total),
            "trip_cost": str(trip_cost),
            "f03_charges": str(f03_charges),
            "lateness": str(lateness),
        },
        unassigned=unassigned,
        sensitivity=CapacitySensitivity(),
        status=SolverStatus.OPTIMAL,
        optimal=True,
        total_cost=str(total),
    )


def verify_assignment(
    inp: AssignmentInput,
    plan: AssignmentPlan,
) -> tuple[bool, tuple[str, ...]]:
    """Independently verify a plan against the input constraints."""
    errors: list[str] = []
    used: dict[str, int] = {}
    seen: set[str] = set()

    for cid, rid, day, slack in plan.assignments:
        if cid in seen:
            errors.append(f"duplicate assignment: {cid}")
            continue
        seen.add(cid)
        container = next((c for c in inp.containers if c.container_id == cid), None)
        if container is None:
            errors.append(f"unknown container: {cid}")
            continue
        resource = next((r for r in inp.resources if r.resource_id == rid), None)
        if resource is None:
            errors.append(f"unknown resource: {rid}")
            continue
        used[resource.resource_id] = used.get(resource.resource_id, 0) + 1
        if used[resource.resource_id] > resource.capacity:
            errors.append(f"capacity exceeded: {rid}")
        if not _feasible(container, resource, day):
            errors.append(f"infeasible assignment: {cid}->{rid} at day {day}")
        expected_slack = _slack(container, resource, day)
        if slack != expected_slack:
            errors.append(f"slack mismatch: {cid} expected {expected_slack} got {slack}")

    for c in inp.containers:
        if c.container_id not in seen:
            found = False
            for uc in plan.unassigned:
                if uc.container_id == c.container_id:
                    found = True
                    break
            if not found:
                errors.append(f"container {c.container_id} neither assigned nor unassigned")

    return (len(errors) == 0, tuple(errors))


def _capacity_sensitivity(
    inp: AssignmentInput,
    plan: AssignmentPlan,
) -> CapacitySensitivity:
    """Find scarce resources and compute cost savings from one more unit."""
    if not plan.assignments:
        return CapacitySensitivity()
    used: dict[str, int] = {}
    for _, rid, _, _ in plan.assignments:
        used[rid] = used.get(rid, 0) + 1
    entries: list[SensitivityEntry] = []
    seen_ids: set[str] = set()
    for r in inp.resources:
        if used.get(r.resource_id, 0) >= r.capacity and r.resource_id not in seen_ids:
            seen_ids.add(r.resource_id)
            new_resources = list(inp.resources)
            idx = next(i for i, rr in enumerate(new_resources) if rr.resource_id == r.resource_id)
            new_resources[idx] = replace(
                new_resources[idx], capacity=new_resources[idx].capacity + 1
            )
            new_inp = AssignmentInput(
                containers=inp.containers,
                resources=tuple(new_resources),
                travel_times=inp.travel_times,
                penalty_weights=inp.penalty_weights,
                fixed_assignments=inp.fixed_assignments,
                previous_plan=inp.previous_plan,
                time_limit_s=_SENSITIVITY_TIME_S,
            )
            new_plan = brute_force_optimal(new_inp)
            old_total = Decimal(plan.cost_breakdown.get("total", "0"))
            new_total = Decimal(new_plan.cost_breakdown.get("total", "0"))
            reduction = old_total - new_total
            if reduction > 0:
                entries.append(
                    SensitivityEntry(
                        resource_id=r.resource_id,
                        added_capacity=1,
                        cost_reduction=str(reduction),
                        affected_containers=len(plan.unassigned),
                    )
                )
            if len(entries) >= _SENSITIVITY_LIMIT:
                break
    return CapacitySensitivity(tuple(entries))


def build_and_solve(inp: AssignmentInput) -> AssignmentOutcome:
    """Build the CP-SAT model, solve, verify, and compute sensitivity."""
    plan = _solve_with_cpsat(inp)
    verified, errors = verify_assignment(inp, plan)
    sensitivity = _capacity_sensitivity(inp, plan)
    final_plan = AssignmentPlan(
        assignments=plan.assignments,
        cost_breakdown=plan.cost_breakdown,
        unassigned=plan.unassigned,
        sensitivity=sensitivity,
        status=plan.status,
        optimal=plan.optimal,
        total_cost=plan.total_cost,
    )
    return AssignmentOutcome(
        plan=final_plan,
        verified=verified,
        verifier_errors=errors,
    )


def _solve_with_cpsat(inp: AssignmentInput) -> AssignmentPlan:
    """Solve using CP-SAT from ortools."""
    from ortools.sat.python import cp_model

    containers = list(inp.containers)
    resources = list(inp.resources)
    n = len(containers)
    m = len(resources)

    if n == 0:
        return AssignmentPlan(
            assignments=(),
            cost_breakdown={"total": "0", "trip_cost": "0", "f03_charges": "0", "lateness": "0"},
            unassigned=(),
            sensitivity=CapacitySensitivity(),
            status=SolverStatus.OPTIMAL,
            optimal=True,
            total_cost="0",
        )

    if m == 0:
        unassigned = tuple(
            UnassignedContainer(
                c.container_id, UnassignedReason.NO_TRUCK, "no resources", c.daily_charge
            )
            for c in containers
        )
        return AssignmentPlan(
            assignments=(),
            cost_breakdown={
                "total": str(
                    sum(int(_unassigned_penalty(c, inp.penalty_weights)) for c in containers)
                ),
                "trip_cost": "0",
                "f03_charges": "0",
                "lateness": "0",
            },
            unassigned=unassigned,
            sensitivity=CapacitySensitivity(),
            status=SolverStatus.OPTIMAL,
            optimal=True,
        )

    model = cp_model.CpModel()
    assign = {}
    unassigned_var = {}

    for i, c in enumerate(containers):
        unassigned_var[i] = model.new_bool_var(f"u_{i}")
        for j, r in enumerate(resources):
            for day in range(
                max(c.ready_time, r.window_start), min(r.window_end, r.window_end) + 1
            ):
                if not _feasible(c, r, day):
                    continue
                key = (i, j, day)
                assign[key] = model.new_bool_var(f"x_{i}_{j}_{day}")

    for i, c in enumerate(containers):
        terms = [unassigned_var[i]]
        for j, r in enumerate(resources):
            for day in range(max(c.ready_time, r.window_start), r.window_end + 1):
                key = (i, j, day)
                if key in assign:
                    terms.append(assign[key])
        model.add_exactly_one(terms[1:]) if terms[1:] else model.add(unassigned_var[i] == 1)

    for j, r in enumerate(resources):
        usage_terms = []
        for i, c in enumerate(containers):
            for day in range(max(c.ready_time, r.window_start), r.window_end + 1):
                key = (i, j, day)
                if key in assign:
                    usage_terms.append(assign[key])
        if usage_terms:
            model.add(cp_model.LinearExpr.sum(usage_terms) <= r.capacity)

    cost_terms = []
    for i, c in enumerate(containers):
        cost_terms.append(
            int(_unassigned_penalty(c, inp.penalty_weights).to_integral_value()) * unassigned_var[i]
        )
        for j, r in enumerate(resources):
            for day in range(max(c.ready_time, r.window_start), r.window_end + 1):
                key = (i, j, day)
                if key in assign:
                    c_val = int(_compute_cost(c, r, day, inp.penalty_weights))
                    cost_terms.append(c_val * assign[key])

    model.minimize(cp_model.LinearExpr.sum(cost_terms) if cost_terms else 0)

    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = _SOLVER_SEED
    solver.parameters.max_time_in_seconds = inp.time_limit_s
    status = solver.solve(model)

    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        assignments = []
        unassigned_list = []
        for i, c in enumerate(containers):
            found = False
            for j, r in enumerate(resources):
                for day in range(max(c.ready_time, r.window_start), r.window_end + 1):
                    key = (i, j, day)
                    if key in assign and solver.value(assign[key]) == 1:
                        s = _slack(c, r, day)
                        assignments.append((c.container_id, r.resource_id, day, s))
                        found = True
                        break
                if found:
                    break
            if not found:
                reason = UnassignedReason.NO_FEASIBLE_ASSIGNMENT
                if not any(r.kind == "truck" for r in resources):
                    reason = UnassignedReason.NO_TRUCK
                unassigned_list.append(
                    UnassignedContainer(
                        c.container_id,
                        reason,
                        "no feasible assignment",
                        c.daily_charge,
                    )
                )

        trip_cost = Decimal(0)
        f03_charges = Decimal(0)
        lateness = Decimal(0)
        for cid, rid, day, _ in assignments:
            container = next(c for c in containers if c.container_id == cid)
            resource = next(r for r in resources if r.resource_id == rid)
            trip_cost += Decimal(resource.cost_per_assignment)
            if day > container.free_time_expiry:
                f03_charges += Decimal(container.daily_charge) * (day - container.free_time_expiry)
            if (
                container.delivery_window_close is not None
                and day > container.delivery_window_close
            ):
                lateness += Decimal(inp.penalty_weights.get("lateness", 100)) * (
                    day - container.delivery_window_close
                )
        total = trip_cost + f03_charges + lateness
        for uc in unassigned_list:
            container = next(c for c in containers if c.container_id == uc.container_id)
            total += _unassigned_penalty(container, inp.penalty_weights)

        optimal = status == cp_model.OPTIMAL
        return AssignmentPlan(
            assignments=tuple(assignments),
            cost_breakdown={
                "total": str(total),
                "trip_cost": str(trip_cost),
                "f03_charges": str(f03_charges),
                "lateness": str(lateness),
            },
            unassigned=tuple(unassigned_list),
            sensitivity=CapacitySensitivity(),
            status=SolverStatus.OPTIMAL if optimal else SolverStatus.FEASIBLE,
            optimal=optimal,
            total_cost=str(total),
        )

    return AssignmentPlan(
        assignments=(),
        cost_breakdown={"total": "0", "trip_cost": "0", "f03_charges": "0", "lateness": "0"},
        unassigned=tuple(
            UnassignedContainer(
                c.container_id, UnassignedReason.NO_FEASIBLE_ASSIGNMENT, "timeout", c.daily_charge
            )
            for c in containers
        ),
        sensitivity=CapacitySensitivity(),
        status=SolverStatus.TIMEOUT,
        optimal=False,
        total_cost="0",
    )
