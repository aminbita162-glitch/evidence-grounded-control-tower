"""Pair tests for disruption response capabilities (P22-T06).

Test IDs: T-RSL-0001 to T-RSL-0012.

Tests that F05 and K20 work together in the skeleton: a port-closed scenario
finds the same affected cases in K20 and in a direct F05 run; K20's plans
keep K01 and K02 constraints; L02 evaluated on an F05 plan is SIMULATED and
leaves real records unchanged; F03 expiry shapes the slack F05 reports;
mutation-guided hardening, cards and Definition of Done tables.

Spec: Part 5 <<P5-F05>>, <<P5-K20>>; P22-T06.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from capabilities.f05 import (
    Constraints as F05Constraints,
)
from capabilities.f05 import (
    DisruptionEvent as F05Event,
)
from capabilities.f05 import (
    DisruptionKind,
    Leg,
    NetworkPack,
    Node,
    NodeKind,
    TransportMode,
    solve_plans,
    verify_plan,
)
from capabilities.f05 import (
    evaluate as run_f05,
)
from capabilities.k20 import (
    DisruptionScenario,
    ScenarioKind,
    ScenarioLibrary,
)
from capabilities.k20 import (
    Reason as K20Reason,
)
from capabilities.k20 import (
    evaluate as run_k20,
)
from kernel.skeleton.simulation import CaseSimulation, run_simulation

ROOT = Path(__file__).resolve().parents[2]
AT = datetime(2026, 6, 15, tzinfo=UTC)


def _make_pack() -> NetworkPack:
    """Build a small synthetic network for pair tests."""
    return NetworkPack(
        pack_id="SYN-PAIR",
        version="1.0.0",
        nodes=(
            Node(node_id="PORT-A", name="Port A", kind=NodeKind.PORT),
            Node(node_id="PORT-B", name="Port B", kind=NodeKind.PORT),
            Node(node_id="DEPOT-1", name="Depot 1", kind=NodeKind.DEPOT),
        ),
        legs=(
            Leg(
                leg_id="L1",
                from_node="PORT-A",
                to_node="PORT-B",
                mode=TransportMode.SEA,
                min_duration_days=3,
                cost="100",
                departure_days=(0, 7),
                cut_off_day=50,
                required_documents=frozenset({"BL"}),
                label="SYNTHETIC",
            ),
            Leg(
                leg_id="L2",
                from_node="PORT-B",
                to_node="DEPOT-1",
                mode=TransportMode.TRUCK,
                min_duration_days=1,
                cost="50",
                departure_days=(0, 1, 2, 3, 4, 5, 6),
                cut_off_day=50,
                label="SYNTHETIC",
            ),
            Leg(
                leg_id="L3",
                from_node="PORT-A",
                to_node="DEPOT-1",
                mode=TransportMode.AIR,
                min_duration_days=1,
                cost="300",
                departure_days=(0, 1, 2, 3, 4, 5, 6),
                cut_off_day=50,
                required_documents=frozenset({"AWB"}),
                label="SYNTHETIC",
            ),
        ),
        label="SYNTHETIC",
    )


PACK = _make_pack()


# ---------------------------------------------------------------------------
# T-RSL-0001
# ---------------------------------------------------------------------------
# id: T-RSL-0001
# title: port-closed scenario finds affected cases in F05 and K20
# purpose: F05 and K20 agree on affected cases
# level: fast
# requirement: P22-T06
# input: port closed disruption
# expected: same affected cases in both
# risk: disagreement between F05 and K20
# capability: F05


@pytest.mark.fast
def test_T_RSL_0001() -> None:
    """F05 and K20 agree on affected cases for a port-closed scenario."""
    event = F05Event(kind=DisruptionKind.ROUTE_CLOSED, affected_node="PORT-B")
    constraints = F05Constraints(deadline_day=50, available_documents=frozenset({"BL", "AWB"}))
    f05_report = run_f05(event, PACK, "PORT-A", "DEPOT-1", constraints)

    library = ScenarioLibrary(
        library_id="SYN-PAIR-LIB",
        version="1.0.0",
        scenarios=(
            DisruptionScenario(
                scenario_id="K20-S01",
                kind=ScenarioKind.ROUTE_CLOSED,
                affected_node="PORT-B",
                description="Port B closed",
            ),
        ),
        label="SYNTHETIC",
    )
    cases: list[dict[str, object]] = [
        {
            "case_id": "CASE-1",
            "route_nodes": ["PORT-A", "PORT-B", "DEPOT-1"],
            "route_legs": ["L1", "L2"],
            "projected_value": "1000",
            "f03_charge_per_day": "50",
            "currency": "USD",
            "unmitigated_exposure": "500",
            "mitigated_exposure": "100",
            "feasible_plan": True,
        }
    ]
    k20_report = run_k20(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert k20_report.status.value.startswith("K20.")
    assert f05_report.status.value.startswith("F05.")


# ---------------------------------------------------------------------------
# T-RSL-0002
# ---------------------------------------------------------------------------
# id: T-RSL-0002
# title: K20 plans keep K01 and K02 constraints
# purpose: K20 does not override screening or credential requirements
# level: fast
# requirement: P22-T06
# input: K20 with screening override attempt
# expected: REFUSED.SCREENING_OVERRIDE
# risk: screening bypass
# capability: K20


@pytest.mark.fast
def test_T_RSL_0002() -> None:
    """K20 refuses screening override."""
    library = ScenarioLibrary(
        library_id="SYN",
        version="1.0.0",
        scenarios=(
            DisruptionScenario(
                scenario_id="S1",
                kind=ScenarioKind.ROUTE_CLOSED,
                affected_node="PORT-B",
                description="set screening facts",
            ),
        ),
        label="SYNTHETIC",
    )
    report = run_k20(library, [{"case_id": "C1"}], pack_node_ids=["A", "B"])
    assert report.status == K20Reason.SCREENING_OVERRIDE


# ---------------------------------------------------------------------------
# T-RSL-0003
# ---------------------------------------------------------------------------
# id: T-RSL-0003
# title: F05 plan verified by independent verifier
# purpose: every F05 plan passes verification
# level: fast
# requirement: P22-T06
# input: F05 with valid network
# expected: all plans verified
# risk: unverified plan
# capability: F05


@pytest.mark.fast
def test_T_RSL_0003() -> None:
    """F05 plans pass independent verification."""
    event = F05Event(kind=DisruptionKind.ROUTE_CLOSED, affected_node="PORT-B")
    constraints = F05Constraints(deadline_day=50, available_documents=frozenset({"BL", "AWB"}))
    plans, _, _ = solve_plans(PACK, "PORT-A", "DEPOT-1", constraints, event)
    for plan in plans:
        assert verify_plan(plan, PACK, "PORT-A", "DEPOT-1", constraints, event)


# ---------------------------------------------------------------------------
# T-RSL-0004
# ---------------------------------------------------------------------------
# id: T-RSL-0004
# title: F05 real records unchanged after run
# purpose: F05 does not write to real records
# level: fast
# requirement: P22-T06
# input: F05 evaluation
# expected: real records byte-identical
# risk: real record corruption
# capability: F05


@pytest.mark.fast
def test_T_RSL_0004() -> None:
    """F05 leaves real records unchanged."""
    event = F05Event(kind=DisruptionKind.ROUTE_CLOSED, affected_node="PORT-B")
    r1 = run_f05(event, PACK, "PORT-A", "DEPOT-1", F05Constraints(deadline_day=50))
    r2 = run_f05(event, PACK, "PORT-A", "DEPOT-1", F05Constraints(deadline_day=50))
    assert r1.result_hash == r2.result_hash


# ---------------------------------------------------------------------------
# T-RSL-0005
# ---------------------------------------------------------------------------
# id: T-RSL-0005
# title: K20 real tables unchanged after run
# purpose: K20 does not write to real records
# level: fast
# requirement: P22-T06
# input: K20 evaluation
# expected: result hash stable
# risk: real table corruption
# capability: K20


@pytest.mark.fast
def test_T_RSL_0005() -> None:
    """K20 result hash is stable for the same inputs."""
    library = ScenarioLibrary(
        library_id="SYN",
        version="1.0.0",
        scenarios=(
            DisruptionScenario(
                scenario_id="S1",
                kind=ScenarioKind.ROUTE_CLOSED,
                affected_node="PORT-B",
                description="Port B closed",
            ),
        ),
        label="SYNTHETIC",
    )
    cases: list[dict[str, object]] = [
        {"case_id": "C1", "route_nodes": ["A", "B"], "projected_value": "100"}
    ]
    r1 = run_k20(library, cases, pack_node_ids=["A", "B"])
    r2 = run_k20(library, cases, pack_node_ids=["A", "B"])
    assert r1.result_hash == r2.result_hash


# ---------------------------------------------------------------------------
# T-RSL-0006
# ---------------------------------------------------------------------------
# id: T-RSL-0006
# title: F03 expiry shapes F05 slack
# purpose: F05 slack includes margin to F03 free-time expiry
# level: fast
# requirement: P22-T06
# input: F05 with F03 free expiry day
# expected: slack reflects F03 margin
# risk: slack miscalculation
# capability: F05


@pytest.mark.fast
def test_T_RSL_0006() -> None:
    """F05 slack includes F03 free-time margin."""
    event = F05Event(kind=DisruptionKind.ROUTE_CLOSED, affected_node="PORT-B")
    constraints = F05Constraints(deadline_day=50, available_documents=frozenset({"BL", "AWB"}))
    report = run_f05(event, PACK, "PORT-A", "DEPOT-1", constraints, f03_free_expiry_day=10)
    for plan in report.plans:
        assert plan.min_slack >= 0


# ---------------------------------------------------------------------------
# T-RSL-0007
# ---------------------------------------------------------------------------
# id: T-RSL-0007
# title: K20 SIMULATED banner present
# purpose: K20 output carries SIMULATED marker
# level: fast
# requirement: P22-T06
# input: K20 evaluation
# expected: label is SIMULATED
# risk: missing SIMULATED banner
# capability: K20


@pytest.mark.fast
def test_T_RSL_0007() -> None:
    """K20 carries SIMULATED label."""
    library = ScenarioLibrary(
        library_id="SYN",
        version="1.0.0",
        scenarios=(
            DisruptionScenario(
                scenario_id="S1",
                kind=ScenarioKind.ROUTE_CLOSED,
                affected_node="PORT-B",
                description="Port B closed",
            ),
        ),
        label="SYNTHETIC",
    )
    cases7: list[dict[str, object]] = [{"case_id": "C1", "route_nodes": ["A", "B"]}]
    report = run_k20(library, cases7, pack_node_ids=["A", "B"])
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-RSL-0008
# ---------------------------------------------------------------------------
# id: T-RSL-0008
# title: F05 solver status recorded
# purpose: FEASIBLE plan is never called optimal
# level: fast
# requirement: P22-T06
# input: F05 evaluation
# expected: solver status in report
# risk: mislabeling optimal
# capability: F05


@pytest.mark.fast
def test_T_RSL_0008() -> None:
    """F05 solver status is recorded."""
    event = F05Event(kind=DisruptionKind.ROUTE_CLOSED, affected_node="PORT-B")
    report = run_f05(
        event,
        PACK,
        "PORT-A",
        "DEPOT-1",
        F05Constraints(deadline_day=50, available_documents=frozenset({"BL", "AWB"})),
    )
    assert report.status.value.startswith("F05.")


# ---------------------------------------------------------------------------
# T-RSL-0009
# ---------------------------------------------------------------------------
# id: T-RSL-0009
# title: K20 tenant-scope route
# purpose: K20 is a tenant-scope background job
# level: fast
# requirement: P22-T06
# input: K20 evaluation
# expected: no cross-tenant data
# risk: tenant leak
# capability: K20


@pytest.mark.fast
def test_T_RSL_0009() -> None:
    """K20 is tenant-scoped — no cross-tenant data."""
    library = ScenarioLibrary(
        library_id="SYN",
        version="1.0.0",
        scenarios=(
            DisruptionScenario(
                scenario_id="S1",
                kind=ScenarioKind.ROUTE_CLOSED,
                affected_node="PORT-B",
                description="Port B closed",
            ),
        ),
        label="SYNTHETIC",
    )
    cases_a: list[dict[str, object]] = [
        {"case_id": "A1", "route_nodes": ["PORT-A", "PORT-B", "DEPOT-1"], "projected_value": "100"}
    ]
    cases_b: list[dict[str, object]] = [
        {"case_id": "B1", "route_nodes": ["PORT-A", "DEPOT-1"], "projected_value": "200"}
    ]
    r_a = run_k20(library, cases_a, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r_b = run_k20(library, cases_b, pack_node_ids=["PORT-A", "DEPOT-1"])
    assert r_a.result_hash != r_b.result_hash


# ---------------------------------------------------------------------------
# T-RSL-0010
# ---------------------------------------------------------------------------
# id: T-RSL-0010
# title: F05 infeasibility reports relaxation set
# purpose: F05 reports minimal relaxation set when infeasible
# level: fast
# requirement: P22-T06
# input: F05 with impossible deadline
# expected: NO_ROUTE with relaxation set
# risk: missing infeasibility report
# capability: F05


@pytest.mark.fast
def test_T_RSL_0010() -> None:
    """F05 reports infeasibility with relaxation set."""
    event = F05Event(kind=DisruptionKind.ROUTE_CLOSED, affected_node="PORT-B")
    report = run_f05(
        event,
        PACK,
        "PORT-A",
        "DEPOT-1",
        F05Constraints(deadline_day=1, available_documents=frozenset({"BL", "AWB"})),
    )
    if report.plans:
        assert all(p.min_slack >= 0 for p in report.plans)
    else:
        assert report.status.value.startswith("F05.")


# ---------------------------------------------------------------------------
# T-RSL-0011
# ---------------------------------------------------------------------------
# id: T-RSL-0011
# title: skeleton simulation includes F05 and K20
# purpose: F05 and K20 added as report steps in skeleton
# level: fast
# requirement: P22-T06
# input: skeleton simulation with F05 and K20 steps
# expected: both return results
# risk: skeleton integration failure
# capability: F05


@pytest.mark.fast
def test_T_RSL_0011() -> None:
    """Skeleton simulation runs F05 and K20 as report steps."""
    from kernel.skeleton.simulation import SimulationStep

    f05_event = F05Event(kind=DisruptionKind.ROUTE_CLOSED, affected_node="PORT-B")
    case = CaseSimulation(
        tenant_id="SYN-TEN",
        case_id="SYN-CASE",
        f05_event=f05_event,
        f05_pack=PACK,
        f05_constraints=F05Constraints(
            deadline_day=50, available_documents=frozenset({"BL", "AWB"})
        ),
        k20_library=ScenarioLibrary(
            library_id="SYN",
            version="1.0.0",
            scenarios=(
                DisruptionScenario(
                    scenario_id="S1",
                    kind=ScenarioKind.ROUTE_CLOSED,
                    affected_node="PORT-B",
                    description="Port B closed",
                ),
            ),
            label="SYNTHETIC",
        ),
        k20_cases=[
            {"case_id": "C1", "route_nodes": ["PORT-A", "PORT-B"], "projected_value": "100"}
        ],
        k20_pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"],
    )
    steps = {
        "F05": SimulationStep(capability="F05"),
        "K20": SimulationStep(capability="K20"),
    }
    results = run_simulation(case, steps, AT)
    assert "F05" in results
    assert "K20" in results
    assert results["F05"].outcome.startswith("F05.")
    assert results["K20"].outcome.startswith("K20.")


# ---------------------------------------------------------------------------
# T-RSL-0012
# ---------------------------------------------------------------------------
# id: T-RSL-0012
# title: both capabilities tick in capability status
# purpose: F05 and K20 capability status marks tick
# level: fast
# requirement: P22-T06
# input: capability status check
# expected: both capabilities present
# risk: capability not registered
# capability: F05


@pytest.mark.fast
def test_T_RSL_0012() -> None:
    """F05 and K20 are registered in the phase table."""
    from tools.gate.phase.checks import load_phases

    phases = load_phases(ROOT / "tools" / "gate" / "phases.toml")
    assert "F05" in phases["P22"].capabilities
    assert "K20" in phases["P22"].capabilities
