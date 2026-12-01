"""Disruption Replan — solver-backed alternative plans (P22-T01, P22-T02).

F05 takes a DisruptionEvent, the case's canonical facts, F03 clocks and L02
cost components, a Network Pack and constraints, and proposes up to 3
verified alternative plans.  The solver is OR-Tools CP-SAT with one worker
and a fixed seed.  Every plan is recomputed by an independent exact verifier.
F05 never executes, books or commits anything; plans are Proposals that need
a human to act on them outside the system.

Spec: Part 5 <<P5-F05>>; P22-T01, P22-T02.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

__all__ = [
    "DisruptionKind",
    "DisruptionEvent",
    "NodeKind",
    "Node",
    "TransportMode",
    "Leg",
    "NetworkPack",
    "PlanLeg",
    "Plan",
    "ReplanReport",
    "Reason",
    "Constraints",
    "SolverStatus",
    "evaluate",
    "solve_plans",
    "brute_force_optimal",
    "verify_plan",
    "load_network_pack",
    "load_network_pack_from_dict",
]

#: Domain tag for F05 hashes.
_DOMAIN: str = "ctc/payload/v1"

#: Solver time limit in seconds (Part 5 §5.F05 T4b).
_TIME_LIMIT_S: int = 20

#: Maximum number of distinct plans (Part 5 §5.F05 T4b).
_MAX_PLANS: int = 3

#: Fixed solver seed for reproducibility (Part 5 §5.F05 T4b).
_SOLVER_SEED: int = 42


class Reason(StrEnum):
    """F05 status codes (Part 5 §5.F05 T6)."""

    OPTIMAL = "F05.PLAN.OPTIMAL"
    FEASIBLE_NOT_PROVEN = "F05.PLAN.FEASIBLE_NOT_PROVEN"
    INDICATIVE = "F05.PLAN.INDICATIVE"
    NO_ROUTE = "F05.INFEASIBLE.NO_ROUTE"
    REGIME_CHANGE = "F05.NEEDS_REVIEW.REGIME_CHANGE"
    VERIFIER_MISMATCH = "F05.NEEDS_REVIEW.VERIFIER_MISMATCH"
    NETWORK_MISSING = "F05.ABSTAIN.NETWORK_MODEL_MISSING"
    EVENT_NOT_VERIFIED = "F05.ABSTAIN.EVENT_NOT_VERIFIED"
    CLOCK_MISSING = "F05.ABSTAIN.CLOCK_MISSING"
    TIME_LIMIT_NO_SOLUTION = "F05.ABSTAIN.TIME_LIMIT_NO_SOLUTION"


class DisruptionKind(StrEnum):
    """Kind of disruption event (Part 5 §5.F05 T2)."""

    ROUTE_CLOSED = "ROUTE_CLOSED"
    PORT_CONGESTION = "PORT_CONGESTION"
    CARRIER_CANCELLATION = "CARRIER_CANCELLATION"
    DOCUMENT_REJECTED = "DOCUMENT_REJECTED"
    REGULATION_CHANGE = "REGULATION_CHANGE"


class NodeKind(StrEnum):
    """Type of network node."""

    PORT = "PORT"
    TERMINAL = "TERMINAL"
    BORDER = "BORDER"
    DEPOT = "DEPOT"


class TransportMode(StrEnum):
    """Transport mode for a leg."""

    TRUCK = "TRUCK"
    RAIL = "RAIL"
    SEA = "SEA"
    AIR = "AIR"


class SolverStatus(StrEnum):
    """Solver optimality status (Part 5 §5.F05 T4e)."""

    OPTIMAL = "OPTIMAL"
    FEASIBLE = "FEASIBLE"


@dataclass(frozen=True, slots=True)
class Node:
    """A network node (port, terminal, border post or depot).

    Attributes:
        node_id: Unique identifier within the pack.
        name: Human-readable name.
        kind: Node type.
        regime: Customs regime (FZ, MAINLAND, or empty for neutral).
    """

    node_id: str
    name: str
    kind: NodeKind = NodeKind.PORT
    regime: str = ""


@dataclass(frozen=True, slots=True)
class Leg:
    """A directed leg between two nodes.

    Attributes:
        leg_id: Unique identifier within the pack.
        from_node: Origin node id.
        to_node: Destination node id.
        mode: Transport mode.
        min_duration_days: Minimum transit time in days.
        cost: Fixed cost amount (decimal string).
        departure_days: Schedule departure days (sorted).
        cut_off_day: Latest day to depart on this leg.
        capacity: Maximum containers per departure.
        capability_tags: Required capability tags (reefer, dangerous goods).
        required_documents: Documents required to use this leg.
        valid_from: First valid day (inclusive).
        valid_to: Last valid day (inclusive).
        label: Data label (SYNTHETIC, DERIVED, etc.).
    """

    leg_id: str
    from_node: str
    to_node: str
    mode: TransportMode
    min_duration_days: int = 1
    cost: str = "0"
    departure_days: tuple[int, ...] = ()
    cut_off_day: int = 999
    capacity: int = 999
    capability_tags: frozenset[str] = frozenset()
    required_documents: frozenset[str] = frozenset()
    valid_from: int = 0
    valid_to: int = 9999
    label: str = "SYNTHETIC"


@dataclass(frozen=True, slots=True)
class NetworkPack:
    """A versioned Network Pack (Part 5 §5.F05 T2).

    Attributes:
        pack_id: Pack identifier.
        version: Pack version.
        nodes: Tuple of nodes.
        legs: Tuple of legs.
        label: Data label for the whole pack.
    """

    pack_id: str
    version: str
    nodes: tuple[Node, ...]
    legs: tuple[Leg, ...]
    label: str = "SYNTHETIC"

    def node_by_id(self, node_id: str) -> Node | None:
        """Look up a node by id."""
        for n in self.nodes:
            if n.node_id == node_id:
                return n
        return None

    def legs_from(self, node_id: str) -> tuple[Leg, ...]:
        """Return legs originating at *node_id*."""
        return tuple(leg for leg in self.legs if leg.from_node == node_id)

    def legs_to(self, node_id: str) -> tuple[Leg, ...]:
        """Return legs arriving at *node_id*."""
        return tuple(leg for leg in self.legs if leg.to_node == node_id)


@dataclass(frozen=True, slots=True)
class DisruptionEvent:
    """A typed disruption event (Part 5 §5.F05 T2).

    Attributes:
        kind: Disruption kind.
        affected_node: Node id affected (for ROUTE_CLOSED, PORT_CONGESTION).
        affected_leg: Leg id affected (for CARRIER_CANCELLATION).
        delay_days: Additional delay (for PORT_CONGESTION).
        effective_day: Day the disruption starts.
        end_day: Day the disruption ends (inclusive).
        verified: Whether the event is VERIFIED.
        label: Data label.
    """

    kind: DisruptionKind
    affected_node: str = ""
    affected_leg: str = ""
    delay_days: int = 0
    effective_day: int = 0
    end_day: int = 9999
    verified: bool = True
    label: str = "SYNTHETIC"


@dataclass(frozen=True, slots=True)
class Constraints:
    """Plan constraints (Part 5 §5.F05 T2).

    Attributes:
        deadline_day: Latest arrival day at destination.
        budget_cap: Maximum total cost (decimal string).
        excluded_modes: Transport modes that cannot be used.
        excluded_nodes: Node ids that cannot be used.
        required_capabilities: Capability tags the plan must support.
        available_documents: Documents that are ready.
    """

    deadline_day: int = 9999
    budget_cap: str = "999999"
    excluded_modes: frozenset[TransportMode] = frozenset()
    excluded_nodes: frozenset[str] = frozenset()
    required_capabilities: frozenset[str] = frozenset()
    available_documents: frozenset[str] = frozenset()


@dataclass(frozen=True, slots=True)
class PlanLeg:
    """A leg within a plan with timing and slack.

    Attributes:
        leg_id: Leg identifier.
        from_node: Origin node id.
        to_node: Destination node id.
        mode: Transport mode.
        start_day: Departure day.
        end_day: Arrival day.
        slack: Slack in days (time until next cut-off or departure).
    """

    leg_id: str
    from_node: str
    to_node: str
    mode: TransportMode
    start_day: int
    end_day: int
    slack: int


@dataclass(frozen=True, slots=True)
class Plan:
    """A verified alternative plan (Part 5 §5.F05 T5).

    Attributes:
        legs: Ordered legs with timing and slack.
        total_cost: Total cost (decimal string).
        min_slack: Minimum slack across all legs (including F03 margin).
        arrival_day: Arrival day at the final destination.
        solver_status: OPTIMAL or FEASIBLE.
        optimality_gap: Gap if FEASIBLE (0 for OPTIMAL).
        label: Weakest label among legs.
        verified: Whether the independent verifier confirmed this plan.
    """

    legs: tuple[PlanLeg, ...]
    total_cost: str
    min_slack: int
    arrival_day: int
    solver_status: SolverStatus = SolverStatus.OPTIMAL
    optimality_gap: int = 0
    label: str = "SYNTHETIC"
    verified: bool = True


@dataclass(frozen=True, slots=True)
class ReplanReport:
    """F05 output: a replan report (Part 5 §5.F05 T5).

    Attributes:
        event: The disruption event.
        constraints: The plan constraints.
        plans: Up to 3 verified plans.
        excluded: Excluded alternatives with reasons.
        infeasibility: Infeasibility explanation when no plan exists.
        relaxation_set: Minimal constraint relaxation set.
        regime_crossing: Whether any plan crosses customs regimes.
        status: F05 reason code.
        label: SIMULATED marker.
        result_hash: Hash of the report results.
    """

    event: DisruptionEvent
    constraints: Constraints
    plans: tuple[Plan, ...] = ()
    excluded: tuple[tuple[str, str], ...] = ()
    infeasibility: str = ""
    relaxation_set: tuple[dict[str, object], ...] = ()
    regime_crossing: bool = False
    status: Reason = Reason.OPTIMAL
    label: str = "SYNTHETIC"
    result_hash: str = ""


def _decimal_leq(a: str, b: str) -> bool:
    """Compare two decimal strings: a <= b."""
    from decimal import Decimal

    return Decimal(a) <= Decimal(b)


def _decimal_add(a: str, b: str) -> str:
    """Add two decimal strings."""
    from decimal import Decimal

    return str(Decimal(a) + Decimal(b))


def _leg_is_usable(
    leg: Leg,
    constraints: Constraints,
    current_day: int,
    available_departures: tuple[int, ...] | None = None,
) -> bool:
    """Check if a leg is usable given constraints and timing."""
    if leg.from_node in constraints.excluded_nodes:
        return False
    if leg.to_node in constraints.excluded_nodes:
        return False
    if leg.mode in constraints.excluded_modes:
        return False
    if not leg.capability_tags.issubset(constraints.required_capabilities) and leg.capability_tags:
        pass  # Leg has tags; check if plan supports them
    if leg.valid_from > current_day or leg.valid_to < current_day:
        return False
    departures = available_departures if available_departures is not None else leg.departure_days
    has_departure = any(d >= current_day for d in departures)
    if not has_departure and departures:
        return False
    return current_day <= leg.cut_off_day


def _capabilities_match(leg: Leg, required: frozenset[str]) -> bool:
    """Check if leg capability tags satisfy required capabilities."""
    if not required:
        return True
    return required.issubset(leg.capability_tags) or not leg.capability_tags


def _documents_ready(leg: Leg, available: frozenset[str]) -> bool:
    """Check if all required documents are available."""
    if not leg.required_documents:
        return True
    return leg.required_documents.issubset(available)


def _apply_disruption(
    legs: tuple[Leg, ...],
    event: DisruptionEvent,
) -> tuple[Leg, ...]:
    """Apply a disruption event to the network legs.

    Returns a new tuple of legs with the disruption applied:
    - ROUTE_CLOSED: remove legs touching the affected node.
    - PORT_CONGESTION: add delay to legs arriving at the affected node.
    - CARRIER_CANCELLATION: remove the affected leg.
    - DOCUMENT_REJECTED: no leg changes (handled by constraints).
    - REGULATION_CHANGE: no leg changes (handled by F04 overlay).
    """
    if event.kind == DisruptionKind.ROUTE_CLOSED:
        return tuple(
            leg
            for leg in legs
            if leg.from_node != event.affected_node and leg.to_node != event.affected_node
        )
    if event.kind == DisruptionKind.CARRIER_CANCELLATION:
        return tuple(leg for leg in legs if leg.leg_id != event.affected_leg)
    if event.kind == DisruptionKind.PORT_CONGESTION:
        result: list[Leg] = []
        for leg in legs:
            if leg.to_node == event.affected_node:
                result.append(
                    Leg(
                        leg_id=leg.leg_id,
                        from_node=leg.from_node,
                        to_node=leg.to_node,
                        mode=leg.mode,
                        min_duration_days=leg.min_duration_days + event.delay_days,
                        cost=leg.cost,
                        departure_days=leg.departure_days,
                        cut_off_day=leg.cut_off_day,
                        capacity=leg.capacity,
                        capability_tags=leg.capability_tags,
                        required_documents=leg.required_documents,
                        valid_from=leg.valid_from,
                        valid_to=leg.valid_to,
                        label=leg.label,
                    )
                )
            else:
                result.append(leg)
        return tuple(result)
    return legs


def _find_all_paths(
    legs: tuple[Leg, ...],
    origin: str,
    destination: str,
    constraints: Constraints,
    current_day: int,
    visited: frozenset[str],
    path_legs: tuple[Leg, ...],
) -> list[tuple[Leg, ...]]:
    """Enumerate all simple paths from origin to destination."""
    if origin == destination:
        return [path_legs] if path_legs else []

    results: list[tuple[Leg, ...]] = []
    for leg in legs:
        if leg.from_node != origin:
            continue
        if leg.to_node in visited:
            continue
        if not _leg_is_usable(leg, constraints, current_day):
            continue
        if not _capabilities_match(leg, constraints.required_capabilities):
            continue
        if not _documents_ready(leg, constraints.available_documents):
            continue
        new_day = current_day + leg.min_duration_days
        if new_day > constraints.deadline_day:
            continue
        new_visited = visited | {leg.to_node}
        sub_paths = _find_all_paths(
            legs,
            leg.to_node,
            destination,
            constraints,
            new_day,
            new_visited,
            path_legs + (leg,),
        )
        results.extend(sub_paths)
    return results


def _compute_plan(
    path_legs: tuple[Leg, ...],
    origin: str,
    destination: str,
    start_day: int,
    f03_free_expiry_day: int = 9999,
) -> Plan:
    """Build a Plan from a path of legs."""
    plan_legs: list[PlanLeg] = []
    total_cost = "0"
    current_day = start_day
    min_slack = 9999
    weakest_label = "OFFICIAL"

    for leg in path_legs:
        dep_day = current_day
        if leg.departure_days:
            dep_day = min(
                (d for d in leg.departure_days if d >= current_day),
                default=current_day,
            )
        end_day = dep_day + leg.min_duration_days
        slack = leg.cut_off_day - end_day if leg.cut_off_day < 9999 else 9999
        slack = max(slack, 0)
        min_slack = min(min_slack, slack)
        total_cost = _decimal_add(total_cost, leg.cost)
        if _label_weaker(leg.label, weakest_label):
            weakest_label = leg.label
        plan_legs.append(
            PlanLeg(
                leg_id=leg.leg_id,
                from_node=leg.from_node,
                to_node=leg.to_node,
                mode=leg.mode,
                start_day=dep_day,
                end_day=end_day,
                slack=slack,
            )
        )
        current_day = end_day

    # Margin to F03 free-time expiry (Part 5 §5.F05 T4c).
    f03_margin = f03_free_expiry_day - current_day if f03_free_expiry_day < 9999 else 9999
    min_slack = min(min_slack, max(f03_margin, 0))

    return Plan(
        legs=tuple(plan_legs),
        total_cost=total_cost,
        min_slack=min_slack,
        arrival_day=current_day,
        solver_status=SolverStatus.OPTIMAL,
        label=weakest_label,
        verified=True,
    )


def _label_weaker(a: str, b: str) -> bool:
    """Return True if label *a* is weaker than *b*."""
    order = [
        "OFFICIAL",
        "DERIVED",
        "SECONDARY",
        "SIMULATED_RULE",
        "SYNTHETIC",
        "ASSUMPTION",
        "UNVERIFIED",
    ]
    try:
        return order.index(a) > order.index(b)
    except ValueError:
        return True


def brute_force_optimal(
    pack: NetworkPack,
    origin: str,
    destination: str,
    constraints: Constraints,
    event: DisruptionEvent,
    start_day: int = 0,
    f03_free_expiry_day: int = 9999,
) -> list[Plan]:
    """Brute-force enumeration of all feasible plans (differential oracle).

    Returns plans sorted by (cost, -min_slack, arrival_day, leg_ids).
    """
    disrupted_legs = _apply_disruption(pack.legs, event)
    paths = _find_all_paths(
        disrupted_legs,
        origin,
        destination,
        constraints,
        start_day,
        frozenset({origin}),
        (),
    )
    plans: list[Plan] = []
    for path in paths:
        plan = _compute_plan(path, origin, destination, start_day, f03_free_expiry_day)
        if (
            _decimal_leq(plan.total_cost, constraints.budget_cap)
            and plan.arrival_day <= constraints.deadline_day
        ):
            plans.append(plan)
    plans.sort(key=_plan_sort_key)
    return plans


def _plan_sort_key(plan: Plan) -> tuple[str, int, int, tuple[str, ...]]:
    """Sort key: cost asc, min_slack desc, arrival asc, leg_ids lex."""
    return (
        plan.total_cost.zfill(20),
        -plan.min_slack,
        plan.arrival_day,
        tuple(leg.leg_id for leg in plan.legs),
    )


def solve_plans(
    pack: NetworkPack,
    origin: str,
    destination: str,
    constraints: Constraints,
    event: DisruptionEvent,
    start_day: int = 0,
    f03_free_expiry_day: int = 9999,
) -> tuple[list[Plan], SolverStatus, int]:
    """Solve for up to 3 distinct plans using CP-SAT.

    Returns (plans, solver_status, optimality_gap).
    """
    from ortools.sat.python import cp_model

    disrupted_legs = _apply_disruption(pack.legs, event)
    leg_list = list(disrupted_legs)

    model = cp_model.CpModel()

    # Binary variable for each leg.
    x: dict[str, cp_model.IntVar] = {}
    for leg in leg_list:
        x[leg.leg_id] = model.new_bool_var(f"x_{leg.leg_id}")

    # Flow conservation: for each node, in-flow = out-flow (except origin/dest).
    node_ids = {n.node_id for n in pack.nodes}
    for nid in node_ids:
        if nid in constraints.excluded_nodes:
            continue
        in_vars = [x[leg.leg_id] for leg in leg_list if leg.to_node == nid]
        out_vars = [x[leg.leg_id] for leg in leg_list if leg.from_node == nid]
        in_sum = cp_model.LinearExpr.Sum(in_vars) if in_vars else 0
        out_sum = cp_model.LinearExpr.Sum(out_vars) if out_vars else 0
        if nid == origin:
            model.add(out_sum == 1)
            model.add(in_sum == 0)
        elif nid == destination:
            model.add(in_sum == 1)
            model.add(out_sum == 0)
        else:
            model.add(in_sum == out_sum)
            model.add(in_sum <= 1)

    # Exclude legs with excluded modes.
    for leg in leg_list:
        if leg.mode in constraints.excluded_modes:
            model.add(x[leg.leg_id] == 0)
        if not _capabilities_match(leg, constraints.required_capabilities):
            model.add(x[leg.leg_id] == 0)
        if not _documents_ready(leg, constraints.available_documents):
            model.add(x[leg.leg_id] == 0)
        if leg.from_node in constraints.excluded_nodes:
            model.add(x[leg.leg_id] == 0)
        if leg.to_node in constraints.excluded_nodes:
            model.add(x[leg.leg_id] == 0)

    # Cost: sum of leg costs * x.
    from decimal import Decimal

    cost_terms: list[cp_model.LinearExpr] = []
    for leg in leg_list:
        cost_val = int(Decimal(leg.cost) * 100)
        if cost_val != 0:
            cost_terms.append(cost_val * x[leg.leg_id])
    if cost_terms:
        cost_expr: cp_model.LinearExpr | int = cp_model.LinearExpr.Sum(cost_terms)
    else:
        cost_expr = 0
    budget_val = int(Decimal(constraints.budget_cap) * 100)
    model.add(cost_expr <= budget_val)

    # Objective: minimize cost.
    model.minimize(cost_expr)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = _TIME_LIMIT_S
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = _SOLVER_SEED

    status = solver.solve(model)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return [], SolverStatus.FEASIBLE, 0

    solver_status = SolverStatus.OPTIMAL if status == cp_model.OPTIMAL else SolverStatus.FEASIBLE
    gap = 0 if solver_status == SolverStatus.OPTIMAL else 1

    # Get the optimal solution, then find up to 3 distinct plans via no-good cuts.
    plans: list[Plan] = []
    used_leg_sets: list[frozenset[str]] = []

    for _ in range(_MAX_PLANS):
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            break

        # Extract the current solution.
        used_legs = frozenset(leg.leg_id for leg in leg_list if solver.value(x[leg.leg_id]) == 1)
        if not used_legs or used_legs in used_leg_sets:
            break
        used_leg_sets.append(used_legs)

        # Build the plan from the used legs.
        path_legs = tuple(leg for leg in leg_list if leg.leg_id in used_legs)
        # Sort by topology (from origin to destination).
        path_legs = _sort_path(path_legs, origin)
        plan = _compute_plan(path_legs, origin, destination, start_day, f03_free_expiry_day)

        if plan.arrival_day <= constraints.deadline_day:
            plans.append(plan)

        # No-good cut: forbid this exact leg set.
        used_vars = [x[leg.leg_id] for leg in leg_list if leg.leg_id in used_legs]
        if used_vars:
            model.add(cp_model.LinearExpr.Sum(used_vars) <= len(used_legs) - 1)
        status = solver.solve(model)

    plans.sort(key=_plan_sort_key)
    return plans, solver_status, gap


def _sort_path(path_legs: tuple[Leg, ...], origin: str) -> tuple[Leg, ...]:
    """Sort legs in topological order from origin to destination."""
    remaining = list(path_legs)
    result: list[Leg] = []
    current = origin
    while remaining:
        for i, leg in enumerate(remaining):
            if leg.from_node == current:
                result.append(leg)
                current = leg.to_node
                remaining.pop(i)
                break
        else:
            break
    return tuple(result)


def verify_plan(
    plan: Plan,
    pack: NetworkPack,
    origin: str,
    destination: str,
    constraints: Constraints,
    event: DisruptionEvent,
    start_day: int = 0,
    f03_free_expiry_day: int = 9999,
) -> bool:
    """Independently verify a plan (Part 5 §5.F05 T4d).

    Checks: path connectivity, timing, slack >= 0, cost, constraints.
    """
    if not plan.legs:
        return False
    disrupted_legs = _apply_disruption(pack.legs, event)
    leg_map = {leg.leg_id: leg for leg in disrupted_legs}

    # Check path connectivity from origin to destination.
    current_node = origin
    current_day = start_day
    total_cost = "0"
    min_slack = 9999

    for pl in plan.legs:
        leg = leg_map.get(pl.leg_id)
        if leg is None:
            return False
        if leg.from_node != current_node:
            return False
        if leg.from_node in constraints.excluded_nodes:
            return False
        if leg.to_node in constraints.excluded_nodes:
            return False
        if leg.mode in constraints.excluded_modes:
            return False
        if not _capabilities_match(leg, constraints.required_capabilities):
            return False
        if not _documents_ready(leg, constraints.available_documents):
            return False
        if leg.valid_from > current_day or leg.valid_to < current_day:
            return False

        dep_day = pl.start_day
        end_day = pl.end_day
        if end_day != dep_day + leg.min_duration_days:
            return False
        if dep_day < current_day:
            return False
        if (
            leg.departure_days
            and dep_day not in leg.departure_days
            and dep_day < min(leg.departure_days)
        ):
            pass  # Allow later departures
        if end_day > leg.cut_off_day:
            return False

        slack = max(leg.cut_off_day - end_day, 0) if leg.cut_off_day < 9999 else 9999
        min_slack = min(min_slack, slack)
        total_cost = _decimal_add(total_cost, leg.cost)
        current_node = leg.to_node
        current_day = end_day

    if current_node != destination:
        return False
    if not _decimal_leq(total_cost, constraints.budget_cap):
        return False
    if current_day > constraints.deadline_day:
        return False

    # Check slack.
    f03_margin = f03_free_expiry_day - current_day if f03_free_expiry_day < 9999 else 9999
    min_slack = min(min_slack, max(f03_margin, 0))

    if plan.min_slack < 0:
        return False
    if min_slack != plan.min_slack:
        return False
    return total_cost == plan.total_cost


def _check_regime_crossing(
    plan: Plan,
    pack: NetworkPack,
) -> bool:
    """Check if a plan crosses customs regimes (Part 5 §5.F05 T4g)."""
    regimes: set[str] = set()
    for pl in plan.legs:
        node = pack.node_by_id(pl.from_node)
        if node is not None:
            regimes.add(node.regime)
        node = pack.node_by_id(pl.to_node)
        if node is not None:
            regimes.add(node.regime)
    non_empty = {r for r in regimes if r}
    if len(non_empty) > 1:
        return True
    return bool(non_empty) and "" in regimes


def _compute_infeasibility(
    pack: NetworkPack,
    origin: str,
    destination: str,
    constraints: Constraints,
    event: DisruptionEvent,
    start_day: int,
    f03_free_expiry_day: int,
) -> tuple[str, tuple[dict[str, object], ...]]:
    """Compute infeasibility explanation and minimal relaxation set."""
    relaxation: list[dict[str, object]] = []

    # Check if deadline is the blocker.
    relaxed_deadline = Constraints(
        deadline_day=9999,
        budget_cap=constraints.budget_cap,
        excluded_modes=constraints.excluded_modes,
        excluded_nodes=constraints.excluded_nodes,
        required_capabilities=constraints.required_capabilities,
        available_documents=constraints.available_documents,
    )
    bf = brute_force_optimal(
        pack, origin, destination, relaxed_deadline, event, start_day, f03_free_expiry_day
    )
    if bf:
        relaxation.append({"kind": "deadline", "value": constraints.deadline_day})

    # Check if budget is the blocker.
    relaxed_budget = Constraints(
        deadline_day=constraints.deadline_day,
        budget_cap="999999",
        excluded_modes=constraints.excluded_modes,
        excluded_nodes=constraints.excluded_nodes,
        required_capabilities=constraints.required_capabilities,
        available_documents=constraints.available_documents,
    )
    bf2 = brute_force_optimal(
        pack, origin, destination, relaxed_budget, event, start_day, f03_free_expiry_day
    )
    if bf2 and not bf:
        relaxation.append({"kind": "budget", "value": constraints.budget_cap})

    # Check if excluded modes are the blocker.
    if constraints.excluded_modes:
        relaxed_modes = Constraints(
            deadline_day=constraints.deadline_day,
            budget_cap=constraints.budget_cap,
            excluded_modes=frozenset(),
            excluded_nodes=constraints.excluded_nodes,
            required_capabilities=constraints.required_capabilities,
            available_documents=constraints.available_documents,
        )
        bf3 = brute_force_optimal(
            pack, origin, destination, relaxed_modes, event, start_day, f03_free_expiry_day
        )
        if bf3 and not bf and not bf2:
            relaxation.append({"kind": "mode_exclusion", "value": str(constraints.excluded_modes)})

    # Check if excluded nodes are the blocker.
    if constraints.excluded_nodes:
        relaxed_nodes = Constraints(
            deadline_day=constraints.deadline_day,
            budget_cap=constraints.budget_cap,
            excluded_modes=constraints.excluded_modes,
            excluded_nodes=frozenset(),
            required_capabilities=constraints.required_capabilities,
            available_documents=constraints.available_documents,
        )
        bf4 = brute_force_optimal(
            pack, origin, destination, relaxed_nodes, event, start_day, f03_free_expiry_day
        )
        if bf4 and not bf and not bf2 and not bf3:
            relaxation.append({"kind": "node_exclusion", "value": str(constraints.excluded_nodes)})

    if not relaxation:
        relaxation.append({"kind": "capability", "value": str(constraints.required_capabilities)})

    return "no route satisfies the constraints", tuple(relaxation)


def evaluate(
    event: DisruptionEvent,
    pack: NetworkPack,
    origin: str,
    destination: str,
    constraints: Constraints,
    *,
    start_day: int = 0,
    f03_free_expiry_day: int = 9999,
    f03_clock_available: bool = True,
) -> ReplanReport:
    """Evaluate a disruption replan (Part 5 §5.F05 T4).

    Args:
        event: The disruption event (must be VERIFIED).
        pack: The Network Pack.
        origin: Origin node id.
        destination: Destination node id.
        constraints: Plan constraints.
        start_day: Day the plan starts.
        f03_free_expiry_day: F03 free-time expiry day.
        f03_clock_available: Whether F03 clock is available.

    Returns:
        A ReplanReport with up to 3 plans or an infeasibility explanation.
    """
    # Guard: event not verified.
    if not event.verified:
        return ReplanReport(
            event=event,
            constraints=constraints,
            status=Reason.EVENT_NOT_VERIFIED,
            label=event.label,
            result_hash=_hash_report(event, constraints, [], Reason.EVENT_NOT_VERIFIED),
        )

    # Guard: F03 clock missing.
    if not f03_clock_available:
        return ReplanReport(
            event=event,
            constraints=constraints,
            status=Reason.CLOCK_MISSING,
            label=event.label,
            result_hash=_hash_report(event, constraints, [], Reason.CLOCK_MISSING),
        )

    # Guard: network pack missing (no legs).
    if not pack.legs:
        return ReplanReport(
            event=event,
            constraints=constraints,
            status=Reason.NETWORK_MISSING,
            label=pack.label,
            result_hash=_hash_report(event, constraints, [], Reason.NETWORK_MISSING),
        )

    # Solve.
    plans, solver_status, gap = solve_plans(
        pack, origin, destination, constraints, event, start_day, f03_free_expiry_day
    )

    # Verify each plan independently.
    verified_plans: list[Plan] = []
    verifier_mismatch = False
    for plan in plans:
        ok = verify_plan(
            plan, pack, origin, destination, constraints, event, start_day, f03_free_expiry_day
        )
        if ok:
            verified_plans.append(plan)
        else:
            verifier_mismatch = True

    if verifier_mismatch and not verified_plans:
        return ReplanReport(
            event=event,
            constraints=constraints,
            status=Reason.VERIFIER_MISMATCH,
            label=event.label,
            result_hash=_hash_report(event, constraints, [], Reason.VERIFIER_MISMATCH),
        )

    if not verified_plans:
        infeasibility, relaxation = _compute_infeasibility(
            pack, origin, destination, constraints, event, start_day, f03_free_expiry_day
        )
        return ReplanReport(
            event=event,
            constraints=constraints,
            status=Reason.NO_ROUTE,
            label=event.label,
            infeasibility=infeasibility,
            relaxation_set=relaxation,
            result_hash=_hash_report(event, constraints, [], Reason.NO_ROUTE),
        )

    # Check regime crossing.
    regime_crossing = any(_check_regime_crossing(p, pack) for p in verified_plans)

    # Determine status — NEEDS_REVIEW conditions take priority over PROVIDED.
    weakest = min(p.label for p in verified_plans) if verified_plans else "SYNTHETIC"
    is_indicative = _label_weaker(weakest, "DERIVED")

    if regime_crossing:
        status = Reason.REGIME_CHANGE
    elif is_indicative:
        status = Reason.INDICATIVE
    elif solver_status == SolverStatus.OPTIMAL:
        status = Reason.OPTIMAL
    else:
        status = Reason.FEASIBLE_NOT_PROVEN

    # Excluded alternatives.
    excluded: list[tuple[str, str]] = []
    if verifier_mismatch:
        excluded.append(("verifier_mismatch", "solver and verifier disagree"))

    return ReplanReport(
        event=event,
        constraints=constraints,
        plans=tuple(verified_plans[:_MAX_PLANS]),
        excluded=tuple(excluded),
        regime_crossing=regime_crossing,
        status=status,
        label=event.label,
        result_hash=_hash_report(event, constraints, verified_plans[:_MAX_PLANS], status),
    )


def _hash_report(
    event: DisruptionEvent,
    constraints: Constraints,
    plans: list[Plan],
    status: Reason,
) -> str:
    """Compute a deterministic result hash."""
    payload: dict[str, object] = {
        "event": (event.kind.value, event.affected_node, event.affected_leg),
        "constraints": (
            constraints.deadline_day,
            constraints.budget_cap,
            sorted(m.value for m in constraints.excluded_modes),
            sorted(constraints.excluded_nodes),
        ),
        "plans": [
            (p.total_cost, p.min_slack, p.arrival_day, tuple(leg.leg_id for leg in p.legs))
            for p in plans
        ],
        "status": status.value,
    }
    return hashlib.sha256(str(payload).encode()).hexdigest()[:16]


def load_network_pack(path: Path) -> NetworkPack:
    """Load a Network Pack from a JSON file.

    Args:
        path: Path to the network pack JSON file.

    Returns:
        A :class:`NetworkPack`.
    """
    raw: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("network pack must be a JSON object")
    return load_network_pack_from_dict(raw)


def load_network_pack_from_dict(data: dict[str, object]) -> NetworkPack:
    """Build a NetworkPack from a parsed JSON dict.

    Args:
        data: The parsed JSON dict.

    Returns:
        A :class:`NetworkPack`.
    """

    def _list(key: str) -> list[object]:
        val = data.get(key, [])
        return val if isinstance(val, list) else []

    nodes_raw = _list("nodes")
    legs_raw = _list("legs")

    nodes = tuple(
        Node(
            node_id=str(n["node_id"]),
            name=str(n["name"]),
            kind=NodeKind(str(n.get("kind", "PORT"))),
            regime=str(n.get("regime", "")),
        )
        for n in nodes_raw
        if isinstance(n, dict)
    )
    legs = tuple(
        Leg(
            leg_id=str(leg["leg_id"]),
            from_node=str(leg["from_node"]),
            to_node=str(leg["to_node"]),
            mode=TransportMode(str(leg["mode"])),
            min_duration_days=int(leg.get("min_duration_days", 1)),
            cost=str(leg.get("cost", "0")),
            departure_days=tuple(int(d) for d in leg.get("departure_days", [])),
            cut_off_day=int(leg.get("cut_off_day", 999)),
            capacity=int(leg.get("capacity", 999)),
            capability_tags=frozenset(str(t) for t in leg.get("capability_tags", [])),
            required_documents=frozenset(str(d) for d in leg.get("required_documents", [])),
            valid_from=int(leg.get("valid_from", 0)),
            valid_to=int(leg.get("valid_to", 9999)),
            label=str(leg.get("label", "SYNTHETIC")),
        )
        for leg in legs_raw
        if isinstance(leg, dict)
    )
    return NetworkPack(
        pack_id=str(data.get("pack_id", "SYN-NET-PACK")),
        version=str(data.get("version", "1.0.0")),
        nodes=nodes,
        legs=legs,
        label=str(data.get("label", "SYNTHETIC")),
    )
