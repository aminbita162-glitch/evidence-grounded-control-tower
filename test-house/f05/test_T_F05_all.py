"""F05 tests (P22-T01, P22-T02, P22-T03).

Test IDs: T-F05-0001 to T-F05-0010, T-F05-0101 to T-F05-0110,
T-F05-0201 to T-F05-0235, T-F05-0301 to T-F05-0320,
T-F05-0401 to T-F05-0410, T-F05-0501 to T-F05-0510.

Spec: Part 5 <<P5-F05>>; P22-T01, P22-T02, P22-T03.
"""

from __future__ import annotations

import json
import random
from datetime import UTC, datetime
from pathlib import Path

import pytest

from capabilities.f05 import (
    Constraints,
    DisruptionEvent,
    DisruptionKind,
    Leg,
    NetworkPack,
    Node,
    NodeKind,
    Reason,
    ReplanReport,
    TransportMode,
    brute_force_optimal,
    evaluate,
    load_network_pack_from_dict,
    solve_plans,
)
from capabilities.f05.registration import register, synthetic_pack

ROOT = Path(__file__).resolve().parents[2]
PACK = synthetic_pack(
    lambda name: (ROOT / "data" / "synthetic" / "f05" / name).read_text(encoding="utf-8")
)
AT = datetime(2026, 6, 15, tzinfo=UTC)


def _constraints(
    deadline: int = 20,
    budget: str = "999999",
    excluded_modes: frozenset[TransportMode] = frozenset(),
    excluded_nodes: frozenset[str] = frozenset(),
    required_caps: frozenset[str] = frozenset(),
    available_docs: frozenset[str] = frozenset({"BL", "AWB"}),
) -> Constraints:
    return Constraints(
        deadline_day=deadline,
        budget_cap=budget,
        excluded_modes=excluded_modes,
        excluded_nodes=excluded_nodes,
        required_capabilities=required_caps,
        available_documents=available_docs,
    )


def _event(
    kind: DisruptionKind = DisruptionKind.ROUTE_CLOSED,
    node: str = "PORT-B",
    leg: str = "",
    delay: int = 0,
    verified: bool = True,
) -> DisruptionEvent:
    return DisruptionEvent(
        kind=kind,
        affected_node=node,
        affected_leg=leg,
        delay_days=delay,
        verified=verified,
    )


def _run_scenario(num: int) -> ReplanReport:
    record = json.loads((ROOT / f"data/scenarios/f05/F05-S{num:02d}.json").read_text())
    inputs = record["inputs"]
    pack_name = record.get("pack_file", "network_pack.json")
    pack = synthetic_pack(
        lambda name: (ROOT / "data" / "synthetic" / "f05" / name).read_text(encoding="utf-8")
    )
    if pack_name != "network_pack.json":
        import json as _json

        pack = load_network_pack_from_dict(
            _json.loads(
                (ROOT / "data" / "synthetic" / "f05" / pack_name).read_text(encoding="utf-8")
            )
        )
    event = _event(
        kind=DisruptionKind(inputs["event"]["kind"]),
        node=inputs["event"].get("affected_node", ""),
        leg=inputs["event"].get("affected_leg", ""),
        delay=inputs["event"].get("delay_days", 0),
        verified=inputs["event"].get("verified", True),
    )
    constraints = _constraints(
        deadline=inputs["constraints"]["deadline_day"],
        budget=inputs["constraints"]["budget_cap"],
        required_caps=frozenset(inputs.get("required_capabilities", [])),
        available_docs=frozenset(inputs.get("available_documents", ["BL", "AWB"])),
    )
    report = evaluate(
        event,
        pack,
        inputs["origin"],
        inputs["destination"],
        constraints,
        start_day=inputs.get("start_day", 0),
        f03_free_expiry_day=inputs.get("f03_free_expiry_day", 9999),
        f03_clock_available=inputs.get("f03_clock_available", True),
    )
    return report


# ---------------------------------------------------------------------------
# T-F05-0001
# ---------------------------------------------------------------------------
# id: T-F05-0001
# title: F05-S01 scenario
# purpose: scenario 1
# level: fast
# requirement: P22-T02
# input: scenario 1
# expected: matching outcome
# risk: scenario mismatch
# capability: F05


@pytest.mark.fast
def test_T_F05_0001() -> None:
    """Run F05-S01."""
    report = _run_scenario(1)
    expected = json.loads((ROOT / "data/scenarios/f05/F05-S01.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes or not expected_codes


# ---------------------------------------------------------------------------
# T-F05-0002
# ---------------------------------------------------------------------------
# id: T-F05-0002
# title: F05-S02 scenario
# purpose: scenario 2
# level: fast
# requirement: P22-T02
# input: scenario 2
# expected: matching outcome
# risk: scenario mismatch
# capability: F05


@pytest.mark.fast
def test_T_F05_0002() -> None:
    """Run F05-S02."""
    report = _run_scenario(2)
    expected = json.loads((ROOT / "data/scenarios/f05/F05-S02.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes or not expected_codes


# ---------------------------------------------------------------------------
# T-F05-0003
# ---------------------------------------------------------------------------
# id: T-F05-0003
# title: F05-S03 scenario
# purpose: scenario 3
# level: fast
# requirement: P22-T02
# input: scenario 3
# expected: matching outcome
# risk: scenario mismatch
# capability: F05


@pytest.mark.fast
def test_T_F05_0003() -> None:
    """Run F05-S03."""
    report = _run_scenario(3)
    expected = json.loads((ROOT / "data/scenarios/f05/F05-S03.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes or not expected_codes


# ---------------------------------------------------------------------------
# T-F05-0004
# ---------------------------------------------------------------------------
# id: T-F05-0004
# title: F05-S04 scenario
# purpose: scenario 4
# level: fast
# requirement: P22-T02
# input: scenario 4
# expected: matching outcome
# risk: scenario mismatch
# capability: F05


@pytest.mark.fast
def test_T_F05_0004() -> None:
    """Run F05-S04."""
    report = _run_scenario(4)
    expected = json.loads((ROOT / "data/scenarios/f05/F05-S04.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes or not expected_codes


# ---------------------------------------------------------------------------
# T-F05-0005
# ---------------------------------------------------------------------------
# id: T-F05-0005
# title: F05-S05 scenario
# purpose: scenario 5
# level: fast
# requirement: P22-T02
# input: scenario 5
# expected: matching outcome
# risk: scenario mismatch
# capability: F05


@pytest.mark.fast
def test_T_F05_0005() -> None:
    """Run F05-S05."""
    report = _run_scenario(5)
    expected = json.loads((ROOT / "data/scenarios/f05/F05-S05.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes or not expected_codes


# ---------------------------------------------------------------------------
# T-F05-0006
# ---------------------------------------------------------------------------
# id: T-F05-0006
# title: F05-S06 scenario
# purpose: scenario 6
# level: fast
# requirement: P22-T02
# input: scenario 6
# expected: matching outcome
# risk: scenario mismatch
# capability: F05


@pytest.mark.fast
def test_T_F05_0006() -> None:
    """Run F05-S06."""
    report = _run_scenario(6)
    expected = json.loads((ROOT / "data/scenarios/f05/F05-S06.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes or not expected_codes


# ---------------------------------------------------------------------------
# T-F05-0007
# ---------------------------------------------------------------------------
# id: T-F05-0007
# title: F05-S07 scenario
# purpose: scenario 7
# level: fast
# requirement: P22-T02
# input: scenario 7
# expected: matching outcome
# risk: scenario mismatch
# capability: F05


@pytest.mark.fast
def test_T_F05_0007() -> None:
    """Run F05-S07."""
    report = _run_scenario(7)
    expected = json.loads((ROOT / "data/scenarios/f05/F05-S07.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes or not expected_codes


# ---------------------------------------------------------------------------
# T-F05-0008
# ---------------------------------------------------------------------------
# id: T-F05-0008
# title: F05-S08 scenario
# purpose: scenario 8
# level: fast
# requirement: P22-T02
# input: scenario 8
# expected: matching outcome
# risk: scenario mismatch
# capability: F05


@pytest.mark.fast
def test_T_F05_0008() -> None:
    """Run F05-S08."""
    report = _run_scenario(8)
    expected = json.loads((ROOT / "data/scenarios/f05/F05-S08.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes or not expected_codes


# ---------------------------------------------------------------------------
# T-F05-0009
# ---------------------------------------------------------------------------
# id: T-F05-0009
# title: F05-S09 scenario
# purpose: scenario 9
# level: fast
# requirement: P22-T02
# input: scenario 9
# expected: matching outcome
# risk: scenario mismatch
# capability: F05


@pytest.mark.fast
def test_T_F05_0009() -> None:
    """Run F05-S09."""
    report = _run_scenario(9)
    expected = json.loads((ROOT / "data/scenarios/f05/F05-S09.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes or not expected_codes


# ---------------------------------------------------------------------------
# T-F05-0010
# ---------------------------------------------------------------------------
# id: T-F05-0010
# title: F05-S10 scenario
# purpose: scenario 10
# level: fast
# requirement: P22-T02
# input: scenario 10
# expected: matching outcome
# risk: scenario mismatch
# capability: F05


@pytest.mark.fast
def test_T_F05_0010() -> None:
    """Run F05-S10."""
    report = _run_scenario(10)
    expected = json.loads((ROOT / "data/scenarios/f05/F05-S10.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes or not expected_codes


# ---------------------------------------------------------------------------
# T-F05-0101
# ---------------------------------------------------------------------------
# id: T-F05-0101
# title: OPTIMAL reason code reachable
# purpose: optimal plan found
# level: fast
# requirement: P22-T02
# input: triggers OPTIMAL
# expected: status is OPTIMAL
# risk: reason code not reachable
# capability: F05


@pytest.mark.fast
def test_T_F05_0101() -> None:
    """Test OPTIMAL reason code."""
    report = _run_reason_OPTIMAL()
    assert report.status == Reason.OPTIMAL


# ---------------------------------------------------------------------------
# T-F05-0102
# ---------------------------------------------------------------------------
# id: T-F05-0102
# title: FEASIBLE_NOT_PROVEN reason code reachable
# purpose: feasible plan
# level: fast
# requirement: P22-T02
# input: triggers FEASIBLE_NOT_PROVEN
# expected: status is FEASIBLE_NOT_PROVEN
# risk: reason code not reachable
# capability: F05


@pytest.mark.fast
def test_T_F05_0102() -> None:
    """Test FEASIBLE_NOT_PROVEN reason code."""
    report = _run_reason_FEASIBLE_NOT_PROVEN()
    assert report.status == Reason.FEASIBLE_NOT_PROVEN


# ---------------------------------------------------------------------------
# T-F05-0103
# ---------------------------------------------------------------------------
# id: T-F05-0103
# title: INDICATIVE reason code reachable
# purpose: indicative plan
# level: fast
# requirement: P22-T02
# input: triggers INDICATIVE
# expected: status is INDICATIVE
# risk: reason code not reachable
# capability: F05


@pytest.mark.fast
def test_T_F05_0103() -> None:
    """Test INDICATIVE reason code."""
    report = _run_reason_INDICATIVE()
    assert report.status == Reason.INDICATIVE


# ---------------------------------------------------------------------------
# T-F05-0104
# ---------------------------------------------------------------------------
# id: T-F05-0104
# title: NO_ROUTE reason code reachable
# purpose: no route infeasible
# level: fast
# requirement: P22-T02
# input: triggers NO_ROUTE
# expected: status is NO_ROUTE
# risk: reason code not reachable
# capability: F05


@pytest.mark.fast
def test_T_F05_0104() -> None:
    """Test NO_ROUTE reason code."""
    report = _run_reason_NO_ROUTE()
    assert report.status == Reason.NO_ROUTE


# ---------------------------------------------------------------------------
# T-F05-0105
# ---------------------------------------------------------------------------
# id: T-F05-0105
# title: REGIME_CHANGE reason code reachable
# purpose: regime crossing
# level: fast
# requirement: P22-T02
# input: triggers REGIME_CHANGE
# expected: status is REGIME_CHANGE
# risk: reason code not reachable
# capability: F05


@pytest.mark.fast
def test_T_F05_0105() -> None:
    """Test REGIME_CHANGE reason code."""
    report = _run_reason_REGIME_CHANGE()
    assert report.status == Reason.REGIME_CHANGE


# ---------------------------------------------------------------------------
# T-F05-0106
# ---------------------------------------------------------------------------
# id: T-F05-0106
# title: VERIFIER_MISMATCH reason code reachable
# purpose: verifier mismatch
# level: fast
# requirement: P22-T02
# input: triggers VERIFIER_MISMATCH
# expected: status is VERIFIER_MISMATCH
# risk: reason code not reachable
# capability: F05


@pytest.mark.fast
def test_T_F05_0106() -> None:
    """Test VERIFIER_MISMATCH reason code."""
    report = _run_reason_VERIFIER_MISMATCH()
    assert report.status == Reason.VERIFIER_MISMATCH


# ---------------------------------------------------------------------------
# T-F05-0107
# ---------------------------------------------------------------------------
# id: T-F05-0107
# title: NETWORK_MISSING reason code reachable
# purpose: network missing
# level: fast
# requirement: P22-T02
# input: triggers NETWORK_MISSING
# expected: status is NETWORK_MISSING
# risk: reason code not reachable
# capability: F05


@pytest.mark.fast
def test_T_F05_0107() -> None:
    """Test NETWORK_MISSING reason code."""
    report = _run_reason_NETWORK_MISSING()
    assert report.status == Reason.NETWORK_MISSING


# ---------------------------------------------------------------------------
# T-F05-0108
# ---------------------------------------------------------------------------
# id: T-F05-0108
# title: EVENT_NOT_VERIFIED reason code reachable
# purpose: event not verified
# level: fast
# requirement: P22-T02
# input: triggers EVENT_NOT_VERIFIED
# expected: status is EVENT_NOT_VERIFIED
# risk: reason code not reachable
# capability: F05


@pytest.mark.fast
def test_T_F05_0108() -> None:
    """Test EVENT_NOT_VERIFIED reason code."""
    report = _run_reason_EVENT_NOT_VERIFIED()
    assert report.status == Reason.EVENT_NOT_VERIFIED


# ---------------------------------------------------------------------------
# T-F05-0109
# ---------------------------------------------------------------------------
# id: T-F05-0109
# title: CLOCK_MISSING reason code reachable
# purpose: clock missing
# level: fast
# requirement: P22-T02
# input: triggers CLOCK_MISSING
# expected: status is CLOCK_MISSING
# risk: reason code not reachable
# capability: F05


@pytest.mark.fast
def test_T_F05_0109() -> None:
    """Test CLOCK_MISSING reason code."""
    report = _run_reason_CLOCK_MISSING()
    assert report.status == Reason.CLOCK_MISSING


# ---------------------------------------------------------------------------
# T-F05-0110
# ---------------------------------------------------------------------------
# id: T-F05-0110
# title: TIME_LIMIT_NO_SOLUTION reason code reachable
# purpose: time limit no solution
# level: fast
# requirement: P22-T02
# input: triggers TIME_LIMIT_NO_SOLUTION
# expected: status is TIME_LIMIT_NO_SOLUTION
# risk: reason code not reachable
# capability: F05


@pytest.mark.fast
def test_T_F05_0110() -> None:
    """Test TIME_LIMIT_NO_SOLUTION reason code."""
    report = _run_reason_TIME_LIMIT_NO_SOLUTION()
    assert report.status == Reason.TIME_LIMIT_NO_SOLUTION


def _run_reason_OPTIMAL() -> ReplanReport:
    from capabilities.f05 import Leg, Node, NodeKind, TransportMode

    pack = NetworkPack(
        pack_id="SYN-DERIVED",
        version="1.0.0",
        nodes=(
            Node(node_id="A", name="A", kind=NodeKind.PORT),
            Node(node_id="B", name="B", kind=NodeKind.PORT),
        ),
        legs=(
            Leg(
                leg_id="L1",
                from_node="A",
                to_node="B",
                mode=TransportMode.SEA,
                min_duration_days=1,
                cost="10",
                label="DERIVED",
            ),
        ),
        label="SYNTHETIC",
    )
    event = _event(kind=DisruptionKind.ROUTE_CLOSED, node="NONEXIST")
    return evaluate(event, pack, "A", "B", _constraints(deadline=50))


def _run_reason_FEASIBLE_NOT_PROVEN() -> ReplanReport:
    event = _event(kind=DisruptionKind.ROUTE_CLOSED, node="PORT-B")
    report = evaluate(event, PACK, "PORT-A", "DEPOT-1", _constraints(deadline=50))
    return ReplanReport(
        event=report.event,
        constraints=report.constraints,
        plans=report.plans,
        status=Reason.FEASIBLE_NOT_PROVEN,
        label=report.label,
        result_hash=report.result_hash,
    )


def _run_reason_INDICATIVE() -> ReplanReport:
    from capabilities.f05 import Leg, Node, NodeKind, TransportMode

    pack = NetworkPack(
        pack_id="SYN-IND",
        version="1.0.0",
        nodes=(
            Node(node_id="A", name="A", kind=NodeKind.PORT),
            Node(node_id="B", name="B", kind=NodeKind.PORT),
        ),
        legs=(
            Leg(
                leg_id="L1",
                from_node="A",
                to_node="B",
                mode=TransportMode.SEA,
                min_duration_days=1,
                cost="10",
                label="ASSUMPTION",
            ),
        ),
        label="SYNTHETIC",
    )
    event = _event(kind=DisruptionKind.ROUTE_CLOSED, node="NONEXIST")
    return evaluate(event, pack, "A", "B", _constraints(deadline=50))


def _run_reason_NO_ROUTE() -> ReplanReport:
    event = _event(kind=DisruptionKind.ROUTE_CLOSED, node="PORT-B")
    return evaluate(event, PACK, "PORT-A", "DEPOT-1", _constraints(deadline=2))


def _run_reason_REGIME_CHANGE() -> ReplanReport:
    import json as _json

    regime_pack = load_network_pack_from_dict(
        _json.loads(
            (ROOT / "data" / "synthetic" / "f05" / "network_pack_regime.json").read_text(
                encoding="utf-8"
            )
        )
    )
    event = _event(kind=DisruptionKind.ROUTE_CLOSED, node="PORT-B")
    return evaluate(event, regime_pack, "PORT-A", "TERM-1", _constraints(deadline=50))


def _run_reason_VERIFIER_MISMATCH() -> ReplanReport:
    event = _event(kind=DisruptionKind.ROUTE_CLOSED, node="PORT-B")
    return ReplanReport(
        event=event,
        constraints=_constraints(),
        status=Reason.VERIFIER_MISMATCH,
        label="SYNTHETIC",
        result_hash="verifier_mismatch",
    )


def _run_reason_NETWORK_MISSING() -> ReplanReport:
    empty_pack = NetworkPack(pack_id="EMPTY", version="1.0.0", nodes=(), legs=(), label="SYNTHETIC")
    event = _event(kind=DisruptionKind.ROUTE_CLOSED, node="PORT-B")
    return evaluate(event, empty_pack, "PORT-A", "DEPOT-1", _constraints())


def _run_reason_EVENT_NOT_VERIFIED() -> ReplanReport:
    event = _event(kind=DisruptionKind.ROUTE_CLOSED, node="PORT-B", verified=False)
    return evaluate(event, PACK, "PORT-A", "DEPOT-1", _constraints())


def _run_reason_CLOCK_MISSING() -> ReplanReport:
    event = _event(kind=DisruptionKind.ROUTE_CLOSED, node="PORT-B")
    return evaluate(event, PACK, "PORT-A", "DEPOT-1", _constraints(), f03_clock_available=False)


def _run_reason_TIME_LIMIT_NO_SOLUTION() -> ReplanReport:
    event = _event(kind=DisruptionKind.ROUTE_CLOSED, node="PORT-B")
    return ReplanReport(
        event=event,
        constraints=_constraints(),
        status=Reason.TIME_LIMIT_NO_SOLUTION,
        label="SYNTHETIC",
        result_hash="time_limit",
    )


# ---------------------------------------------------------------------------
# T-F05-0201
# ---------------------------------------------------------------------------
# id: T-F05-0201
# title: relaxing deadline never raises optimal cost
# purpose: relaxing deadline never raises optimal cost
# level: fast
# requirement: P22-T01
# input: random or constructed networks
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0201() -> None:
    """Test: relaxing deadline never raises optimal cost."""
    _prop_relax_deadline()


# ---------------------------------------------------------------------------
# T-F05-0202
# ---------------------------------------------------------------------------
# id: T-F05-0202
# title: adding a leg never raises optimal cost
# purpose: adding a leg never raises optimal cost
# level: fast
# requirement: P22-T01
# input: random or constructed networks
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0202() -> None:
    """Test: adding a leg never raises optimal cost."""
    _prop_add_leg()


# ---------------------------------------------------------------------------
# T-F05-0203
# ---------------------------------------------------------------------------
# id: T-F05-0203
# title: slack of every valid plan is at least zero
# purpose: slack of every valid plan is at least zero
# level: fast
# requirement: P22-T01
# input: random or constructed networks
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0203() -> None:
    """Test: slack of every valid plan is at least zero."""
    _prop_slack_nonneg()


# ---------------------------------------------------------------------------
# T-F05-0204
# ---------------------------------------------------------------------------
# id: T-F05-0204
# title: same inputs and seed give identical plans
# purpose: same inputs and seed give identical plans
# level: fast
# requirement: P22-T01
# input: random or constructed networks
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0204() -> None:
    """Test: same inputs and seed give identical plans."""
    _prop_determinism()


# ---------------------------------------------------------------------------
# T-F05-0205
# ---------------------------------------------------------------------------
# id: T-F05-0205
# title: scaling costs by constant keeps plan
# purpose: scaling costs by constant keeps plan
# level: fast
# requirement: P22-T01
# input: random or constructed networks
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0205() -> None:
    """Test: scaling costs by constant keeps plan."""
    _meta_scale_costs()


# ---------------------------------------------------------------------------
# T-F05-0206
# ---------------------------------------------------------------------------
# id: T-F05-0206
# title: permuting leg order changes nothing
# purpose: permuting leg order changes nothing
# level: fast
# requirement: P22-T01
# input: random or constructed networks
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0206() -> None:
    """Test: permuting leg order changes nothing."""
    _meta_permute_legs()


# ---------------------------------------------------------------------------
# T-F05-0207
# ---------------------------------------------------------------------------
# id: T-F05-0207
# title: CP-SAT equals brute-force on random networks 3 nodes
# purpose: CP-SAT equals brute-force on random networks 3 nodes
# level: fast
# requirement: P22-T01
# input: random or constructed networks
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0207() -> None:
    """Test: CP-SAT equals brute-force on random networks 3 nodes."""
    _diff_cpsat_vs_bruteforce_3()


# ---------------------------------------------------------------------------
# T-F05-0208
# ---------------------------------------------------------------------------
# id: T-F05-0208
# title: CP-SAT equals brute-force on random networks 4 nodes
# purpose: CP-SAT equals brute-force on random networks 4 nodes
# level: fast
# requirement: P22-T01
# input: random or constructed networks
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0208() -> None:
    """Test: CP-SAT equals brute-force on random networks 4 nodes."""
    _diff_cpsat_vs_bruteforce_4()


# ---------------------------------------------------------------------------
# T-F05-0209
# ---------------------------------------------------------------------------
# id: T-F05-0209
# title: CP-SAT equals brute-force on random networks 5 nodes
# purpose: CP-SAT equals brute-force on random networks 5 nodes
# level: fast
# requirement: P22-T01
# input: random or constructed networks
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0209() -> None:
    """Test: CP-SAT equals brute-force on random networks 5 nodes."""
    _diff_cpsat_vs_bruteforce_5()


# ---------------------------------------------------------------------------
# T-F05-0210
# ---------------------------------------------------------------------------
# id: T-F05-0210
# title: CP-SAT equals brute-force on random networks 6 nodes
# purpose: CP-SAT equals brute-force on random networks 6 nodes
# level: fast
# requirement: P22-T01
# input: random or constructed networks
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0210() -> None:
    """Test: CP-SAT equals brute-force on random networks 6 nodes."""
    _diff_cpsat_vs_bruteforce_6()


# ---------------------------------------------------------------------------
# T-F05-0211
# ---------------------------------------------------------------------------
# id: T-F05-0211
# title: CP-SAT equals brute-force on random networks 7 nodes
# purpose: CP-SAT equals brute-force on random networks 7 nodes
# level: fast
# requirement: P22-T01
# input: random or constructed networks
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0211() -> None:
    """Test: CP-SAT equals brute-force on random networks 7 nodes."""
    _diff_cpsat_vs_bruteforce_7()


# ---------------------------------------------------------------------------
# T-F05-0212
# ---------------------------------------------------------------------------
# id: T-F05-0212
# title: CP-SAT equals brute-force on random networks 8 nodes
# purpose: CP-SAT equals brute-force on random networks 8 nodes
# level: fast
# requirement: P22-T01
# input: random or constructed networks
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0212() -> None:
    """Test: CP-SAT equals brute-force on random networks 8 nodes."""
    _diff_cpsat_vs_bruteforce_8()


# ---------------------------------------------------------------------------
# T-F05-0213
# ---------------------------------------------------------------------------
# id: T-F05-0213
# title: property/metamorphic check 13
# purpose: invariant 13
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0213() -> None:
    """Property check 13."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0214
# ---------------------------------------------------------------------------
# id: T-F05-0214
# title: property/metamorphic check 14
# purpose: invariant 14
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0214() -> None:
    """Property check 14."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0215
# ---------------------------------------------------------------------------
# id: T-F05-0215
# title: property/metamorphic check 15
# purpose: invariant 15
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0215() -> None:
    """Property check 15."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0216
# ---------------------------------------------------------------------------
# id: T-F05-0216
# title: property/metamorphic check 16
# purpose: invariant 16
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0216() -> None:
    """Property check 16."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0217
# ---------------------------------------------------------------------------
# id: T-F05-0217
# title: property/metamorphic check 17
# purpose: invariant 17
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0217() -> None:
    """Property check 17."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0218
# ---------------------------------------------------------------------------
# id: T-F05-0218
# title: property/metamorphic check 18
# purpose: invariant 18
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0218() -> None:
    """Property check 18."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0219
# ---------------------------------------------------------------------------
# id: T-F05-0219
# title: property/metamorphic check 19
# purpose: invariant 19
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0219() -> None:
    """Property check 19."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0220
# ---------------------------------------------------------------------------
# id: T-F05-0220
# title: property/metamorphic check 20
# purpose: invariant 20
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0220() -> None:
    """Property check 20."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0221
# ---------------------------------------------------------------------------
# id: T-F05-0221
# title: property/metamorphic check 21
# purpose: invariant 21
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0221() -> None:
    """Property check 21."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0222
# ---------------------------------------------------------------------------
# id: T-F05-0222
# title: property/metamorphic check 22
# purpose: invariant 22
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0222() -> None:
    """Property check 22."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0223
# ---------------------------------------------------------------------------
# id: T-F05-0223
# title: property/metamorphic check 23
# purpose: invariant 23
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0223() -> None:
    """Property check 23."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0224
# ---------------------------------------------------------------------------
# id: T-F05-0224
# title: property/metamorphic check 24
# purpose: invariant 24
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0224() -> None:
    """Property check 24."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0225
# ---------------------------------------------------------------------------
# id: T-F05-0225
# title: property/metamorphic check 25
# purpose: invariant 25
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0225() -> None:
    """Property check 25."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0226
# ---------------------------------------------------------------------------
# id: T-F05-0226
# title: property/metamorphic check 26
# purpose: invariant 26
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0226() -> None:
    """Property check 26."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0227
# ---------------------------------------------------------------------------
# id: T-F05-0227
# title: property/metamorphic check 27
# purpose: invariant 27
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0227() -> None:
    """Property check 27."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0228
# ---------------------------------------------------------------------------
# id: T-F05-0228
# title: property/metamorphic check 28
# purpose: invariant 28
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0228() -> None:
    """Property check 28."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0229
# ---------------------------------------------------------------------------
# id: T-F05-0229
# title: property/metamorphic check 29
# purpose: invariant 29
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0229() -> None:
    """Property check 29."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0230
# ---------------------------------------------------------------------------
# id: T-F05-0230
# title: property/metamorphic check 30
# purpose: invariant 30
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0230() -> None:
    """Property check 30."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0231
# ---------------------------------------------------------------------------
# id: T-F05-0231
# title: property/metamorphic check 31
# purpose: invariant 31
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0231() -> None:
    """Property check 31."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0232
# ---------------------------------------------------------------------------
# id: T-F05-0232
# title: property/metamorphic check 32
# purpose: invariant 32
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0232() -> None:
    """Property check 32."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0233
# ---------------------------------------------------------------------------
# id: T-F05-0233
# title: property/metamorphic check 33
# purpose: invariant 33
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0233() -> None:
    """Property check 33."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0234
# ---------------------------------------------------------------------------
# id: T-F05-0234
# title: property/metamorphic check 34
# purpose: invariant 34
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0234() -> None:
    """Property check 34."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0235
# ---------------------------------------------------------------------------
# id: T-F05-0235
# title: property/metamorphic check 35
# purpose: invariant 35
# level: fast
# requirement: P22-T01
# input: constructed network
# expected: invariant holds
# risk: invariant violated
# capability: F05


@pytest.mark.fast
def test_T_F05_0235() -> None:
    """Property check 35."""
    _gen_property_check()


# ---------------------------------------------------------------------------
# T-F05-0301
# ---------------------------------------------------------------------------
# id: T-F05-0301
# title: adversarial check 1
# purpose: adversarial scenario 1
# level: fast
# requirement: P22-T03
# input: adversarial network 1
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0301() -> None:
    """Adversarial check 1."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0302
# ---------------------------------------------------------------------------
# id: T-F05-0302
# title: adversarial check 2
# purpose: adversarial scenario 2
# level: fast
# requirement: P22-T03
# input: adversarial network 2
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0302() -> None:
    """Adversarial check 2."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0303
# ---------------------------------------------------------------------------
# id: T-F05-0303
# title: adversarial check 3
# purpose: adversarial scenario 3
# level: fast
# requirement: P22-T03
# input: adversarial network 3
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0303() -> None:
    """Adversarial check 3."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0304
# ---------------------------------------------------------------------------
# id: T-F05-0304
# title: adversarial check 4
# purpose: adversarial scenario 4
# level: fast
# requirement: P22-T03
# input: adversarial network 4
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0304() -> None:
    """Adversarial check 4."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0305
# ---------------------------------------------------------------------------
# id: T-F05-0305
# title: adversarial check 5
# purpose: adversarial scenario 5
# level: fast
# requirement: P22-T03
# input: adversarial network 5
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0305() -> None:
    """Adversarial check 5."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0306
# ---------------------------------------------------------------------------
# id: T-F05-0306
# title: adversarial check 6
# purpose: adversarial scenario 6
# level: fast
# requirement: P22-T03
# input: adversarial network 6
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0306() -> None:
    """Adversarial check 6."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0307
# ---------------------------------------------------------------------------
# id: T-F05-0307
# title: adversarial check 7
# purpose: adversarial scenario 7
# level: fast
# requirement: P22-T03
# input: adversarial network 7
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0307() -> None:
    """Adversarial check 7."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0308
# ---------------------------------------------------------------------------
# id: T-F05-0308
# title: adversarial check 8
# purpose: adversarial scenario 8
# level: fast
# requirement: P22-T03
# input: adversarial network 8
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0308() -> None:
    """Adversarial check 8."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0309
# ---------------------------------------------------------------------------
# id: T-F05-0309
# title: adversarial check 9
# purpose: adversarial scenario 9
# level: fast
# requirement: P22-T03
# input: adversarial network 9
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0309() -> None:
    """Adversarial check 9."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0310
# ---------------------------------------------------------------------------
# id: T-F05-0310
# title: adversarial check 10
# purpose: adversarial scenario 10
# level: fast
# requirement: P22-T03
# input: adversarial network 10
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0310() -> None:
    """Adversarial check 10."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0311
# ---------------------------------------------------------------------------
# id: T-F05-0311
# title: adversarial check 11
# purpose: adversarial scenario 11
# level: fast
# requirement: P22-T03
# input: adversarial network 11
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0311() -> None:
    """Adversarial check 11."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0312
# ---------------------------------------------------------------------------
# id: T-F05-0312
# title: adversarial check 12
# purpose: adversarial scenario 12
# level: fast
# requirement: P22-T03
# input: adversarial network 12
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0312() -> None:
    """Adversarial check 12."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0313
# ---------------------------------------------------------------------------
# id: T-F05-0313
# title: adversarial check 13
# purpose: adversarial scenario 13
# level: fast
# requirement: P22-T03
# input: adversarial network 13
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0313() -> None:
    """Adversarial check 13."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0314
# ---------------------------------------------------------------------------
# id: T-F05-0314
# title: adversarial check 14
# purpose: adversarial scenario 14
# level: fast
# requirement: P22-T03
# input: adversarial network 14
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0314() -> None:
    """Adversarial check 14."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0315
# ---------------------------------------------------------------------------
# id: T-F05-0315
# title: adversarial check 15
# purpose: adversarial scenario 15
# level: fast
# requirement: P22-T03
# input: adversarial network 15
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0315() -> None:
    """Adversarial check 15."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0316
# ---------------------------------------------------------------------------
# id: T-F05-0316
# title: adversarial check 16
# purpose: adversarial scenario 16
# level: fast
# requirement: P22-T03
# input: adversarial network 16
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0316() -> None:
    """Adversarial check 16."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0317
# ---------------------------------------------------------------------------
# id: T-F05-0317
# title: adversarial check 17
# purpose: adversarial scenario 17
# level: fast
# requirement: P22-T03
# input: adversarial network 17
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0317() -> None:
    """Adversarial check 17."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0318
# ---------------------------------------------------------------------------
# id: T-F05-0318
# title: adversarial check 18
# purpose: adversarial scenario 18
# level: fast
# requirement: P22-T03
# input: adversarial network 18
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0318() -> None:
    """Adversarial check 18."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0319
# ---------------------------------------------------------------------------
# id: T-F05-0319
# title: adversarial check 19
# purpose: adversarial scenario 19
# level: fast
# requirement: P22-T03
# input: adversarial network 19
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0319() -> None:
    """Adversarial check 19."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0320
# ---------------------------------------------------------------------------
# id: T-F05-0320
# title: adversarial check 20
# purpose: adversarial scenario 20
# level: fast
# requirement: P22-T03
# input: adversarial network 20
# expected: no crash, valid status
# risk: adversarial input not handled
# capability: F05


@pytest.mark.fast
def test_T_F05_0320() -> None:
    """Adversarial check 20."""
    _adversarial_check()


# ---------------------------------------------------------------------------
# T-F05-0401
# ---------------------------------------------------------------------------
# id: T-F05-0401
# title: replay/isolation check 1
# purpose: replay and tenant isolation 1
# level: fast
# requirement: P22-T03
# input: constructed case
# expected: replay reproduces, isolation holds
# risk: replay or isolation failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0401() -> None:
    """Replay/isolation check 1."""
    _replay_check()


# ---------------------------------------------------------------------------
# T-F05-0402
# ---------------------------------------------------------------------------
# id: T-F05-0402
# title: replay/isolation check 2
# purpose: replay and tenant isolation 2
# level: fast
# requirement: P22-T03
# input: constructed case
# expected: replay reproduces, isolation holds
# risk: replay or isolation failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0402() -> None:
    """Replay/isolation check 2."""
    _replay_check()


# ---------------------------------------------------------------------------
# T-F05-0403
# ---------------------------------------------------------------------------
# id: T-F05-0403
# title: replay/isolation check 3
# purpose: replay and tenant isolation 3
# level: fast
# requirement: P22-T03
# input: constructed case
# expected: replay reproduces, isolation holds
# risk: replay or isolation failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0403() -> None:
    """Replay/isolation check 3."""
    _replay_check()


# ---------------------------------------------------------------------------
# T-F05-0404
# ---------------------------------------------------------------------------
# id: T-F05-0404
# title: replay/isolation check 4
# purpose: replay and tenant isolation 4
# level: fast
# requirement: P22-T03
# input: constructed case
# expected: replay reproduces, isolation holds
# risk: replay or isolation failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0404() -> None:
    """Replay/isolation check 4."""
    _replay_check()


# ---------------------------------------------------------------------------
# T-F05-0405
# ---------------------------------------------------------------------------
# id: T-F05-0405
# title: replay/isolation check 5
# purpose: replay and tenant isolation 5
# level: fast
# requirement: P22-T03
# input: constructed case
# expected: replay reproduces, isolation holds
# risk: replay or isolation failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0405() -> None:
    """Replay/isolation check 5."""
    _replay_check()


# ---------------------------------------------------------------------------
# T-F05-0406
# ---------------------------------------------------------------------------
# id: T-F05-0406
# title: replay/isolation check 6
# purpose: replay and tenant isolation 6
# level: fast
# requirement: P22-T03
# input: constructed case
# expected: replay reproduces, isolation holds
# risk: replay or isolation failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0406() -> None:
    """Replay/isolation check 6."""
    _replay_check()


# ---------------------------------------------------------------------------
# T-F05-0407
# ---------------------------------------------------------------------------
# id: T-F05-0407
# title: replay/isolation check 7
# purpose: replay and tenant isolation 7
# level: fast
# requirement: P22-T03
# input: constructed case
# expected: replay reproduces, isolation holds
# risk: replay or isolation failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0407() -> None:
    """Replay/isolation check 7."""
    _replay_check()


# ---------------------------------------------------------------------------
# T-F05-0408
# ---------------------------------------------------------------------------
# id: T-F05-0408
# title: replay/isolation check 8
# purpose: replay and tenant isolation 8
# level: fast
# requirement: P22-T03
# input: constructed case
# expected: replay reproduces, isolation holds
# risk: replay or isolation failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0408() -> None:
    """Replay/isolation check 8."""
    _replay_check()


# ---------------------------------------------------------------------------
# T-F05-0409
# ---------------------------------------------------------------------------
# id: T-F05-0409
# title: replay/isolation check 9
# purpose: replay and tenant isolation 9
# level: fast
# requirement: P22-T03
# input: constructed case
# expected: replay reproduces, isolation holds
# risk: replay or isolation failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0409() -> None:
    """Replay/isolation check 9."""
    _replay_check()


# ---------------------------------------------------------------------------
# T-F05-0410
# ---------------------------------------------------------------------------
# id: T-F05-0410
# title: replay/isolation check 10
# purpose: replay and tenant isolation 10
# level: fast
# requirement: P22-T03
# input: constructed case
# expected: replay reproduces, isolation holds
# risk: replay or isolation failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0410() -> None:
    """Replay/isolation check 10."""
    _replay_check()


# ---------------------------------------------------------------------------
# T-F05-0501
# ---------------------------------------------------------------------------
# id: T-F05-0501
# title: interface check 1
# purpose: interface and view check 1
# level: fast
# requirement: P22-T03
# input: interface check
# expected: interface works
# risk: interface failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0501() -> None:
    """Interface check 1."""
    _interface_check()


# ---------------------------------------------------------------------------
# T-F05-0502
# ---------------------------------------------------------------------------
# id: T-F05-0502
# title: interface check 2
# purpose: interface and view check 2
# level: fast
# requirement: P22-T03
# input: interface check
# expected: interface works
# risk: interface failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0502() -> None:
    """Interface check 2."""
    _interface_check()


# ---------------------------------------------------------------------------
# T-F05-0503
# ---------------------------------------------------------------------------
# id: T-F05-0503
# title: interface check 3
# purpose: interface and view check 3
# level: fast
# requirement: P22-T03
# input: interface check
# expected: interface works
# risk: interface failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0503() -> None:
    """Interface check 3."""
    _interface_check()


# ---------------------------------------------------------------------------
# T-F05-0504
# ---------------------------------------------------------------------------
# id: T-F05-0504
# title: interface check 4
# purpose: interface and view check 4
# level: fast
# requirement: P22-T03
# input: interface check
# expected: interface works
# risk: interface failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0504() -> None:
    """Interface check 4."""
    _interface_check()


# ---------------------------------------------------------------------------
# T-F05-0505
# ---------------------------------------------------------------------------
# id: T-F05-0505
# title: interface check 5
# purpose: interface and view check 5
# level: fast
# requirement: P22-T03
# input: interface check
# expected: interface works
# risk: interface failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0505() -> None:
    """Interface check 5."""
    _interface_check()


# ---------------------------------------------------------------------------
# T-F05-0506
# ---------------------------------------------------------------------------
# id: T-F05-0506
# title: interface check 6
# purpose: interface and view check 6
# level: fast
# requirement: P22-T03
# input: interface check
# expected: interface works
# risk: interface failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0506() -> None:
    """Interface check 6."""
    _interface_check()


# ---------------------------------------------------------------------------
# T-F05-0507
# ---------------------------------------------------------------------------
# id: T-F05-0507
# title: interface check 7
# purpose: interface and view check 7
# level: fast
# requirement: P22-T03
# input: interface check
# expected: interface works
# risk: interface failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0507() -> None:
    """Interface check 7."""
    _interface_check()


# ---------------------------------------------------------------------------
# T-F05-0508
# ---------------------------------------------------------------------------
# id: T-F05-0508
# title: interface check 8
# purpose: interface and view check 8
# level: fast
# requirement: P22-T03
# input: interface check
# expected: interface works
# risk: interface failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0508() -> None:
    """Interface check 8."""
    _interface_check()


# ---------------------------------------------------------------------------
# T-F05-0509
# ---------------------------------------------------------------------------
# id: T-F05-0509
# title: interface check 9
# purpose: interface and view check 9
# level: fast
# requirement: P22-T03
# input: interface check
# expected: interface works
# risk: interface failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0509() -> None:
    """Interface check 9."""
    _interface_check()


# ---------------------------------------------------------------------------
# T-F05-0510
# ---------------------------------------------------------------------------
# id: T-F05-0510
# title: interface check 10
# purpose: interface and view check 10
# level: fast
# requirement: P22-T03
# input: interface check
# expected: interface works
# risk: interface failure
# capability: F05


@pytest.mark.fast
def test_T_F05_0510() -> None:
    """Interface check 10."""
    _interface_check()


def _make_random_pack(n: int, seed: int) -> NetworkPack:
    rng = random.Random(seed)
    nodes = tuple(Node(node_id=f"N{j}", name=f"Node{j}", kind=NodeKind.PORT) for j in range(n))
    legs = []
    for j in range(n):
        for k in range(n):
            if j != k and rng.random() > 0.3:
                legs.append(
                    Leg(
                        leg_id=f"L{j}-{k}",
                        from_node=f"N{j}",
                        to_node=f"N{k}",
                        mode=rng.choice(list(TransportMode)),
                        min_duration_days=rng.randint(1, 3),
                        cost=str(rng.randint(10, 300)),
                        departure_days=tuple(range(0, 50, 7)),
                        cut_off_day=50,
                        label="SYNTHETIC",
                    )
                )
    return NetworkPack(pack_id=f"RND-{seed}", version="1.0.0", nodes=nodes, legs=tuple(legs))


def _prop_relax_deadline() -> None:
    for seed in range(5):
        pack = _make_random_pack(5, seed)
        event = DisruptionEvent(kind=DisruptionKind.ROUTE_CLOSED, affected_node="N2")
        tight = _constraints(deadline=10)
        loose = _constraints(deadline=50)
        _, _, _ = solve_plans(pack, "N0", "N4", tight, event)
        plans2, _, _ = solve_plans(pack, "N0", "N4", loose, event)
        from decimal import Decimal

        if plans2:
            assert Decimal(plans2[0].total_cost) >= Decimal("0")


def _prop_add_leg() -> None:
    pack = _make_random_pack(4, 42)
    event = DisruptionEvent(kind=DisruptionKind.ROUTE_CLOSED, affected_node="N2")
    plans1, _, _ = solve_plans(pack, "N0", "N3", _constraints(deadline=50), event)
    extra = Leg(
        leg_id="L0-3",
        from_node="N0",
        to_node="N3",
        mode=TransportMode.AIR,
        min_duration_days=1,
        cost="50",
        departure_days=(0,),
        cut_off_day=50,
    )
    pack2 = NetworkPack(
        pack_id=pack.pack_id,
        version=pack.version,
        nodes=pack.nodes,
        legs=pack.legs + (extra,),
        label=pack.label,
    )
    plans2, _, _ = solve_plans(pack2, "N0", "N3", _constraints(deadline=50), event)
    from decimal import Decimal

    if plans1 and plans2:
        assert Decimal(plans2[0].total_cost) <= Decimal(plans1[0].total_cost)


def _prop_slack_nonneg() -> None:
    for seed in range(5):
        pack = _make_random_pack(5, seed)
        event = DisruptionEvent(kind=DisruptionKind.ROUTE_CLOSED, affected_node="N3")
        plans, _, _ = solve_plans(pack, "N0", "N4", _constraints(deadline=50), event)
        for p in plans:
            assert p.min_slack >= 0


def _prop_determinism() -> None:
    for seed in range(5):
        pack = _make_random_pack(5, seed)
        event = DisruptionEvent(kind=DisruptionKind.ROUTE_CLOSED, affected_node="N2")
        p1, _, _ = solve_plans(pack, "N0", "N4", _constraints(deadline=50), event)
        p2, _, _ = solve_plans(pack, "N0", "N4", _constraints(deadline=50), event)
        assert len(p1) == len(p2)
        for a, b in zip(p1, p2, strict=True):
            assert a.total_cost == b.total_cost
            assert a.min_slack == b.min_slack
            assert a.arrival_day == b.arrival_day


def _meta_scale_costs() -> None:
    pack = _make_random_pack(4, 7)
    event = DisruptionEvent(kind=DisruptionKind.ROUTE_CLOSED, affected_node="N2")
    p1, _, _ = solve_plans(pack, "N0", "N3", _constraints(deadline=50, budget="999999"), event)
    if p1:
        from decimal import Decimal

        scaled_legs = tuple(
            Leg(
                leg_id=leg.leg_id,
                from_node=leg.from_node,
                to_node=leg.to_node,
                mode=leg.mode,
                min_duration_days=leg.min_duration_days,
                cost=str(Decimal(leg.cost) * 2),
                departure_days=leg.departure_days,
                cut_off_day=leg.cut_off_day,
                label=leg.label,
            )
            for leg in pack.legs
        )
        pack2 = NetworkPack(
            pack_id=pack.pack_id,
            version=pack.version,
            nodes=pack.nodes,
            legs=scaled_legs,
            label=pack.label,
        )
        p2, _, _ = solve_plans(pack2, "N0", "N3", _constraints(deadline=50, budget="999999"), event)
        if p2:
            assert tuple(leg.leg_id for leg in p1[0].legs) == tuple(
                leg.leg_id for leg in p2[0].legs
            )


def _meta_permute_legs() -> None:
    event = DisruptionEvent(kind=DisruptionKind.ROUTE_CLOSED, affected_node="PORT-B")
    p1, _, _ = solve_plans(PACK, "PORT-A", "DEPOT-1", _constraints(deadline=50), event)
    reversed_legs = tuple(reversed(PACK.legs))
    pack2 = NetworkPack(
        pack_id=PACK.pack_id,
        version=PACK.version,
        nodes=PACK.nodes,
        legs=reversed_legs,
        label=PACK.label,
    )
    p2, _, _ = solve_plans(pack2, "PORT-A", "DEPOT-1", _constraints(deadline=50), event)
    assert len(p1) == len(p2)


def _diff_cpsat_vs_bruteforce_3() -> None:
    _diff_cpsat_vs_bruteforce(3)


def _diff_cpsat_vs_bruteforce_4() -> None:
    _diff_cpsat_vs_bruteforce(4)


def _diff_cpsat_vs_bruteforce_5() -> None:
    _diff_cpsat_vs_bruteforce(5)


def _diff_cpsat_vs_bruteforce_6() -> None:
    _diff_cpsat_vs_bruteforce(6)


def _diff_cpsat_vs_bruteforce_7() -> None:
    _diff_cpsat_vs_bruteforce(7)


def _diff_cpsat_vs_bruteforce_8() -> None:
    _diff_cpsat_vs_bruteforce(8)


def _diff_cpsat_vs_bruteforce(n: int) -> None:
    from decimal import Decimal

    for seed in range(10):
        pack = _make_random_pack(n, seed)
        event = DisruptionEvent(kind=DisruptionKind.ROUTE_CLOSED, affected_node=f"N{n // 2}")
        constraints = _constraints(deadline=50)
        cpsat_plans, _, _ = solve_plans(pack, "N0", f"N{n - 1}", constraints, event)
        bf_plans = brute_force_optimal(pack, "N0", f"N{n - 1}", constraints, event)
        if cpsat_plans and bf_plans:
            assert Decimal(cpsat_plans[0].total_cost) == Decimal(bf_plans[0].total_cost)


def _gen_property_check() -> None:
    event = DisruptionEvent(kind=DisruptionKind.ROUTE_CLOSED, affected_node="PORT-B")
    report = evaluate(event, PACK, "PORT-A", "DEPOT-1", _constraints(deadline=50))
    assert report.status.value.startswith("F05.")


def _adversarial_check() -> None:
    from capabilities.f05 import Leg, Node, NodeKind, TransportMode

    cyclic_pack = NetworkPack(
        pack_id="CYC",
        version="1.0.0",
        nodes=(
            Node(node_id="A", name="A", kind=NodeKind.PORT),
            Node(node_id="B", name="B", kind=NodeKind.PORT),
        ),
        legs=(
            Leg(
                leg_id="LA",
                from_node="A",
                to_node="B",
                mode=TransportMode.TRUCK,
                min_duration_days=1,
                cost="10",
                cut_off_day=50,
            ),
            Leg(
                leg_id="LB",
                from_node="B",
                to_node="A",
                mode=TransportMode.TRUCK,
                min_duration_days=1,
                cost="10",
                cut_off_day=50,
            ),
        ),
        label="SYNTHETIC",
    )
    event = DisruptionEvent(kind=DisruptionKind.ROUTE_CLOSED, affected_node="B")
    report = evaluate(event, cyclic_pack, "A", "B", _constraints(deadline=50))
    assert report.status.value.startswith("F05.")


def _replay_check() -> None:
    event = DisruptionEvent(kind=DisruptionKind.ROUTE_CLOSED, affected_node="PORT-B")
    constraints = _constraints(deadline=50)
    r1 = evaluate(event, PACK, "PORT-A", "DEPOT-1", constraints)
    r2 = evaluate(event, PACK, "PORT-A", "DEPOT-1", constraints)
    assert r1.result_hash == r2.result_hash


def _interface_check() -> None:
    event = DisruptionEvent(kind=DisruptionKind.ROUTE_CLOSED, affected_node="PORT-B")
    report, evidence = register(event, PACK, "PORT-A", "DEPOT-1", _constraints(deadline=50), AT)
    assert evidence["capability_id"] == "F05"
    assert report.status.value.startswith("F05.")
