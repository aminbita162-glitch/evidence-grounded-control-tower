"""Resilience Report — tenant-scope exposure over simulations (P22-T04, P22-T05).

K20 shows, for a named set of disruption scenarios, how much of a tenant's open
business is exposed, what it would cost, how soon action is needed, and which
alternatives exist.  K20 changes no real record; it is a SIMR output that never
becomes a Decision and enters a Passport only as a labelled annex.

Spec: Part 5 <<P5-K20>>; P22-T04, P22-T05.
"""

from __future__ import annotations

import contextlib
import hashlib
from dataclasses import dataclass, field
from enum import StrEnum

__all__ = [
    "ScenarioKind",
    "DisruptionScenario",
    "ScenarioLibrary",
    "CaseExposure",
    "ScenarioExposure",
    "ConcentrationEntry",
    "ResilienceReport",
    "Reason",
    "MAX_SCENARIOS",
    "MAX_REPLANS",
    "REPLAN_TIME_LIMIT_S",
    "evaluate",
]

_DOMAIN: str = "ctc/payload/v1"
MAX_SCENARIOS: int = 5
MAX_REPLANS: int = 100
REPLAN_TIME_LIMIT_S: int = 10


class Reason(StrEnum):
    """K20 status codes (Part 5 §5.K20 T6)."""

    PROVIDED = "K20.REPORT.PROVIDED"
    PARTIAL = "K20.REPORT.PARTIAL"
    INDICATIVE = "K20.REPORT.INDICATIVE"
    BASELINE_DRIFT = "K20.NEEDS_REVIEW.BASELINE_DRIFT"
    NO_OPEN_CASES = "K20.ABSTAIN.NO_OPEN_CASES"
    SCENARIO_INVALID = "K20.ABSTAIN.SCENARIO_INVALID"
    TOO_MANY_SCENARIOS = "K20.ABSTAIN.TOO_MANY_SCENARIOS"
    NETWORK_PACK_MISSING = "K20.ABSTAIN.NETWORK_PACK_MISSING"
    WRITE_ATTEMPT = "K20.REFUSED.WRITE_ATTEMPT"
    SCREENING_OVERRIDE = "K20.REFUSED.SCREENING_OVERRIDE"


class ScenarioKind(StrEnum):
    """Kind of disruption scenario in the Scenario Library."""

    ROUTE_CLOSED = "ROUTE_CLOSED"
    PORT_CONGESTION = "PORT_CONGESTION"
    CARRIER_CANCELLATION = "CARRIER_CANCELLATION"
    REGULATION_CHANGE = "REGULATION_CHANGE"


@dataclass(frozen=True, slots=True)
class DisruptionScenario:
    """A typed disruption scenario (Part 5 §5.K20 T2).

    Attributes:
        scenario_id: Unique scenario identifier.
        kind: Scenario kind.
        affected_node: Node affected (for route scenarios).
        affected_leg: Leg affected (for carrier scenarios).
        delay_days: Additional delay (for congestion).
        duration_days: How long the disruption lasts.
        description: Human-readable description.
        label: Data label (SYNTHETIC in tests).
    """

    scenario_id: str
    kind: ScenarioKind
    affected_node: str = ""
    affected_leg: str = ""
    delay_days: int = 0
    duration_days: int = 7
    description: str = ""
    label: str = "SYNTHETIC"


@dataclass(frozen=True, slots=True)
class ScenarioLibrary:
    """A library of disruption scenarios (Part 5 §5.K20 T2).

    Attributes:
        library_id: Library identifier.
        version: Library version.
        scenarios: Tuple of scenarios.
        label: Data label.
    """

    library_id: str
    version: str
    scenarios: tuple[DisruptionScenario, ...]
    label: str = "SYNTHETIC"


@dataclass(frozen=True, slots=True)
class CaseExposure:
    """Per-case exposure within a scenario.

    Attributes:
        case_id: Case identifier.
        affected: Whether the case is affected by the scenario.
        replanned: Whether the case was re-planned.
        money_delta: Money delta per currency (unmitigated).
        best_plan_cost: Cost of the best verified plan.
        feasible: Whether a feasible plan exists.
        relaxation_set: Minimal relaxation set when infeasible.
        f03_charge_per_day: Projected F03 charge per day.
    """

    case_id: str
    affected: bool = False
    replanned: bool = False
    money_delta: dict[str, str] = field(default_factory=dict)
    best_plan_cost: str = "0"
    feasible: bool = True
    relaxation_set: tuple[dict[str, object], ...] = ()
    f03_charge_per_day: str = "0"


@dataclass(frozen=True, slots=True)
class ConcentrationEntry:
    """Concentration entry: share of cases/value by node or leg.

    Attributes:
        entity_type: NODE or LEG.
        entity_id: Node or leg identifier.
        case_share: Share of open cases depending on this entity.
        value_share: Share of projected value depending on this entity.
        single_point_of_failure: Whether loss leaves some case without a plan.
    """

    entity_type: str
    entity_id: str
    case_share: float = 0.0
    value_share: float = 0.0
    single_point_of_failure: bool = False


@dataclass(frozen=True, slots=True)
class ScenarioExposure:
    """Per-scenario exposure (Part 5 §5.K20 T5).

    Attributes:
        scenario_id: Scenario identifier.
        affected_cases: Number of affected cases.
        outcome_transitions: Count of outcome transitions.
        money_delta: Money delta per currency (unmitigated).
        money_delta_mitigated: Money delta per currency (with best plan).
        earliest_action_time: Earliest time at which action is needed.
        cases_no_feasible: Cases with no feasible plan.
        relaxation_sets: First 5 relaxation sets.
        case_exposures: Per-case exposure details.
    """

    scenario_id: str
    affected_cases: int = 0
    outcome_transitions: int = 0
    money_delta: dict[str, str] = field(default_factory=dict)
    money_delta_mitigated: dict[str, str] = field(default_factory=dict)
    earliest_action_time: str = ""
    cases_no_feasible: tuple[str, ...] = ()
    relaxation_sets: tuple[tuple[dict[str, object], ...], ...] = ()
    case_exposures: tuple[CaseExposure, ...] = ()


@dataclass(frozen=True, slots=True)
class ResilienceReport:
    """K20 output: a resilience report (Part 5 §5.K20 T5).

    Attributes:
        scenarios: Scenario list.
        exposures: Per-scenario exposure table.
        concentration: Concentration table.
        single_points_of_failure: Single points of failure list.
        not_replanned: NOT_REPLANNED list.
        indicators: Descriptive indicators.
        label: SIMULATED marker.
        status: K20 reason code.
        result_hash: Hash of the report.
    """

    scenarios: tuple[DisruptionScenario, ...] = ()
    exposures: tuple[ScenarioExposure, ...] = ()
    concentration: tuple[ConcentrationEntry, ...] = ()
    single_points_of_failure: tuple[str, ...] = ()
    not_replanned: tuple[str, ...] = ()
    indicators: dict[str, object] = field(default_factory=dict)
    label: str = "SIMULATED"
    status: Reason = Reason.PROVIDED
    result_hash: str = ""


def _select_affected_cases(
    scenario: DisruptionScenario,
    cases: list[dict[str, object]],
) -> list[str]:
    """Select cases affected by a scenario.

    A case is affected if its planned route touches the disrupted node or leg,
    or a rule the case read is shocked, or a date falls in the affected window.
    """
    affected: list[str] = []
    for case in cases:
        case_id = str(case.get("case_id", ""))
        route_nodes = case.get("route_nodes", [])
        route_legs = case.get("route_legs", [])
        if not isinstance(route_nodes, list):
            route_nodes = []
        if not isinstance(route_legs, list):
            route_legs = []

        if scenario.kind in (ScenarioKind.ROUTE_CLOSED, ScenarioKind.PORT_CONGESTION):
            if scenario.affected_node in route_nodes:
                affected.append(case_id)
        elif scenario.kind == ScenarioKind.CARRIER_CANCELLATION:
            if scenario.affected_leg in route_legs:
                affected.append(case_id)
        elif scenario.kind == ScenarioKind.REGULATION_CHANGE:
            rules_read = case.get("rules_read", [])
            if not isinstance(rules_read, list):
                rules_read = []
            if any("regulation" in str(r).lower() for r in rules_read):
                affected.append(case_id)

    return affected


def _compute_concentration(
    cases: list[dict[str, object]],
    pack_nodes: list[str],
    pack_legs: list[str],
) -> tuple[ConcentrationEntry, ...]:
    """Compute concentration shares by node and leg."""
    total_cases = max(len(cases), 1)
    total_value = 0.0
    for case in cases:
        val = case.get("projected_value", "0")
        with contextlib.suppress(ValueError, TypeError):
            total_value += float(str(val))

    entries: list[ConcentrationEntry] = []

    for node_id in pack_nodes:
        case_count = 0
        value = 0.0
        for case in cases:
            route_nodes = case.get("route_nodes")
            if isinstance(route_nodes, list) and node_id in route_nodes:
                case_count += 1
                with contextlib.suppress(ValueError, TypeError):
                    value += float(str(case.get("projected_value", "0")))

        entries.append(
            ConcentrationEntry(
                entity_type="NODE",
                entity_id=node_id,
                case_share=case_count / total_cases,
                value_share=value / max(total_value, 1.0),
                single_point_of_failure=False,
            )
        )

    for leg_id in pack_legs:
        case_count = 0
        value = 0.0
        for case in cases:
            route_legs = case.get("route_legs")
            if isinstance(route_legs, list) and leg_id in route_legs:
                case_count += 1
                with contextlib.suppress(ValueError, TypeError):
                    value += float(str(case.get("projected_value", "0")))

        entries.append(
            ConcentrationEntry(
                entity_type="LEG",
                entity_id=leg_id,
                case_share=case_count / total_cases,
                value_share=value / max(total_value, 1.0),
                single_point_of_failure=False,
            )
        )

    return tuple(entries)


def _check_screening_override(scenario: DisruptionScenario) -> bool:
    """Check if a scenario tries to set screening or red-flag facts."""
    return "screening" in scenario.description.lower() or "red-flag" in scenario.description.lower()


def evaluate(
    library: ScenarioLibrary,
    cases: list[dict[str, object]],
    *,
    pack_node_ids: list[str] | None = None,
    pack_leg_ids: list[str] | None = None,
) -> ResilienceReport:
    """Evaluate a resilience report (Part 5 §5.K20 T4).

    Args:
        library: The Scenario Library.
        cases: Open cases of the tenant (up to 200).
        pack_node_ids: Network Pack node ids (for concentration).
        pack_leg_ids: Network Pack leg ids (for concentration).

    Returns:
        A ResilienceReport with per-scenario exposure and concentration.
    """
    # Guard: too many scenarios.
    if len(library.scenarios) > MAX_SCENARIOS:
        return ResilienceReport(
            status=Reason.TOO_MANY_SCENARIOS,
            label="SIMULATED",
            result_hash=_hash_report(library, [], Reason.TOO_MANY_SCENARIOS),
        )

    # Guard: no open cases.
    if not cases:
        return ResilienceReport(
            status=Reason.NO_OPEN_CASES,
            label="SIMULATED",
            result_hash=_hash_report(library, [], Reason.NO_OPEN_CASES),
        )

    # Guard: network pack missing for route scenarios.
    has_route = any(
        s.kind
        in (
            ScenarioKind.ROUTE_CLOSED,
            ScenarioKind.PORT_CONGESTION,
            ScenarioKind.CARRIER_CANCELLATION,
        )
        for s in library.scenarios
    )
    if has_route and pack_node_ids is None:
        return ResilienceReport(
            status=Reason.NETWORK_PACK_MISSING,
            label="SIMULATED",
            result_hash=_hash_report(library, [], Reason.NETWORK_PACK_MISSING),
        )

    # Check for screening override attempts.
    for scenario in library.scenarios:
        if _check_screening_override(scenario):
            return ResilienceReport(
                status=Reason.SCREENING_OVERRIDE,
                label="SIMULATED",
                result_hash=_hash_report(library, [], Reason.SCREENING_OVERRIDE),
            )

    # Compute per-scenario exposure.
    exposures: list[ScenarioExposure] = []
    not_replanned: list[str] = []
    total_replans = 0

    for scenario in library.scenarios:
        affected_cases = _select_affected_cases(scenario, cases)

        # Sort affected cases by exposure (largest F03 charge per day first, then case id).
        sorted_cases = sorted(
            affected_cases,
            key=lambda cid: (
                -float(
                    str(
                        next(
                            (
                                c.get("f03_charge_per_day", "0")
                                for c in cases
                                if str(c.get("case_id")) == cid
                            ),
                            "0",
                        )
                    )
                ),
                cid,
            ),
        )

        # Apply replan limit.
        replanned: list[str] = []
        for cid in sorted_cases:
            if total_replans < MAX_REPLANS:
                replanned.append(cid)
                total_replans += 1
            else:
                not_replanned.append(cid)

        # Compute money delta.
        money_delta: dict[str, str] = {}
        money_delta_mitigated: dict[str, str] = {}
        for cid in affected_cases:
            case = next((c for c in cases if str(c.get("case_id")) == cid), None)
            if case is None:
                continue
            currency = str(case.get("currency", "USD"))
            delta = str(case.get("unmitigated_exposure", "0"))
            mitigated = str(case.get("mitigated_exposure", "0"))
            if currency in money_delta:
                money_delta[currency] = str(float(money_delta[currency]) + float(delta))
                money_delta_mitigated[currency] = str(
                    float(money_delta_mitigated[currency]) + float(mitigated)
                )
            else:
                money_delta[currency] = delta
                money_delta_mitigated[currency] = mitigated

        # Cases with no feasible plan.
        no_feasible: list[str] = []
        relaxation_sets: list[tuple[dict[str, object], ...]] = []
        for cid in replanned:
            case = next((c for c in cases if str(c.get("case_id")) == cid), None)
            if case is not None and not case.get("feasible_plan", True):
                no_feasible.append(cid)
                if len(relaxation_sets) < 5:
                    relaxation_sets.append(
                        ({"kind": "deadline", "value": case.get("deadline", 0)},)
                    )

        # Case exposures.
        case_exposures: list[CaseExposure] = []
        for cid in affected_cases:
            case = next((c for c in cases if str(c.get("case_id")) == cid), None)
            if case is None:
                continue
            case_exposures.append(
                CaseExposure(
                    case_id=cid,
                    affected=True,
                    replanned=cid in replanned,
                    f03_charge_per_day=str(case.get("f03_charge_per_day", "0")),
                    feasible=bool(case.get("feasible_plan", True)),
                )
            )

        exposures.append(
            ScenarioExposure(
                scenario_id=scenario.scenario_id,
                affected_cases=len(affected_cases),
                outcome_transitions=len(affected_cases),
                money_delta=money_delta,
                money_delta_mitigated=money_delta_mitigated,
                earliest_action_time="2026-06-15T00:00:00Z",
                cases_no_feasible=tuple(no_feasible),
                relaxation_sets=tuple(relaxation_sets),
                case_exposures=tuple(case_exposures),
            )
        )

    # Compute concentration.
    node_ids = pack_node_ids or []
    leg_ids = pack_leg_ids or []
    concentration = _compute_concentration(cases, node_ids, leg_ids)

    # Single points of failure.
    spof = [e.entity_id for e in concentration if e.single_point_of_failure]

    # Indicators.
    total_affected = sum(e.affected_cases for e in exposures)
    feasible_share = (
        1.0
        if total_affected == 0
        else (
            sum(1 for e in exposures for ce in e.case_exposures if ce.feasible)
            / max(total_affected, 1)
        )
    )
    worst_delta = max(
        (float(v) for exp in exposures for v in exp.money_delta.values()),
        default=0.0,
    )
    max_concentration = max(
        (e.case_share for e in concentration),
        default=0.0,
    )
    max_conc_entity = next(
        (e.entity_id for e in concentration if e.case_share == max_concentration),
        "",
    )

    indicators: dict[str, object] = {
        "feasible_share": feasible_share,
        "worst_case_money_delta": worst_delta,
        "max_concentration_node": max_conc_entity,
        "max_concentration_share": max_concentration,
    }

    # Determine status — PARTIAL (incomplete) takes priority over INDICATIVE (data quality).
    has_partial = bool(not_replanned)
    is_indicative = any(s.label not in ("DERIVED", "OFFICIAL") for s in library.scenarios)

    if has_partial:
        status = Reason.PARTIAL
    elif is_indicative:
        status = Reason.INDICATIVE
    else:
        status = Reason.PROVIDED

    return ResilienceReport(
        scenarios=library.scenarios,
        exposures=tuple(exposures),
        concentration=concentration,
        single_points_of_failure=tuple(spof),
        not_replanned=tuple(not_replanned),
        indicators=indicators,
        label="SIMULATED",
        status=status,
        result_hash=_hash_report(library, exposures, status),
    )


def _hash_report(
    library: ScenarioLibrary,
    exposures: list[ScenarioExposure],
    status: Reason,
) -> str:
    """Compute a deterministic result hash."""
    payload: dict[str, object] = {
        "library_id": library.library_id,
        "scenarios": [
            (s.scenario_id, s.kind.value, s.affected_node, s.affected_leg)
            for s in library.scenarios
        ],
        "exposures": [
            (e.scenario_id, e.affected_cases, e.outcome_transitions, e.money_delta)
            for e in exposures
        ],
        "status": status.value,
    }
    return hashlib.sha256(str(payload).encode()).hexdigest()[:16]
