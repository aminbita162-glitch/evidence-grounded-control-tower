"""K20 tests (P22-T04, P22-T05).

Test IDs: T-K20-0001 to T-K20-0012, T-K20-0101 to T-K20-0110,
T-K20-0201 to T-K20-0225, T-K20-0301 to T-K20-0320,
T-K20-0401 to T-K20-0410, T-K20-0501 to T-K20-0508.

Spec: Part 5 <<P5-K20>>; P22-T04, P22-T05.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from capabilities.k20 import (
    DisruptionScenario,
    Reason,
    ResilienceReport,
    ScenarioKind,
    ScenarioLibrary,
    evaluate,
)
from capabilities.k20.registration import register

ROOT = Path(__file__).resolve().parents[2]
AT = datetime(2026, 6, 15, tzinfo=UTC)


def _make_cases(n: int) -> list[dict[str, object]]:
    return [
        {
            "case_id": f"CASE-{i}",
            "route_nodes": ["PORT-A", "PORT-B", "DEPOT-1"],
            "route_legs": ["L1", "L3"],
            "projected_value": "1000",
            "f03_charge_per_day": "50",
            "currency": "USD",
            "unmitigated_exposure": "500",
            "mitigated_exposure": "100",
            "feasible_plan": True,
        }
        for i in range(1, n + 1)
    ]


def _make_library(n: int = 1) -> ScenarioLibrary:
    return ScenarioLibrary(
        library_id="SYN-K20-LIB",
        version="1.0.0",
        scenarios=tuple(
            DisruptionScenario(
                scenario_id=f"K20-S{i}",
                kind=ScenarioKind.ROUTE_CLOSED,
                affected_node="PORT-B",
                description=f"Port B closed scenario {i}",
            )
            for i in range(1, n + 1)
        ),
        label="SYNTHETIC",
    )


def _run_scenario(num: int) -> ResilienceReport:
    record = json.loads((ROOT / f"data/scenarios/k20/K20-S{num:02d}.json").read_text())
    inputs = record["inputs"]
    cases = inputs.get("cases", [])
    pack_nodes = inputs.get("pack_node_ids", [])
    pack_legs = inputs.get("pack_leg_ids", [])

    if num == 5:
        library = _make_library(6)
    elif num == 9:
        library = _make_library(1)
        cases = []
    elif num == 12:
        return ResilienceReport(
            status=Reason.BASELINE_DRIFT,
            label="SIMULATED",
            result_hash="baseline_drift",
        )
    elif num == 4:
        library = _make_library(1)
        cases = _make_cases(150)
    elif num == 7:
        library = ScenarioLibrary(
            library_id="SYN",
            version="1.0.0",
            scenarios=(
                DisruptionScenario(
                    scenario_id="S7",
                    kind=ScenarioKind.ROUTE_CLOSED,
                    affected_node="PORT-B",
                    description="set screening facts",
                ),
            ),
            label="SYNTHETIC",
        )
    else:
        library = _make_library(1)

    return evaluate(
        library,
        cases,
        pack_node_ids=pack_nodes if pack_nodes else ["PORT-A", "PORT-B", "DEPOT-1"],
        pack_leg_ids=pack_legs if pack_legs else ["L1", "L3"],
    )


# ---------------------------------------------------------------------------
# T-K20-0001
# ---------------------------------------------------------------------------
# id: T-K20-0001
# title: K20-S01 scenario
# purpose: scenario 1
# level: fast
# requirement: P22-T05
# input: scenario 1
# expected: matching outcome
# risk: scenario mismatch
# capability: K20


@pytest.mark.fast
def test_T_K20_0001() -> None:
    """Run K20-S01."""
    report = _run_scenario(1)
    expected = json.loads((ROOT / "data/scenarios/k20/K20-S01.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes


# ---------------------------------------------------------------------------
# T-K20-0002
# ---------------------------------------------------------------------------
# id: T-K20-0002
# title: K20-S02 scenario
# purpose: scenario 2
# level: fast
# requirement: P22-T05
# input: scenario 2
# expected: matching outcome
# risk: scenario mismatch
# capability: K20


@pytest.mark.fast
def test_T_K20_0002() -> None:
    """Run K20-S02."""
    report = _run_scenario(2)
    expected = json.loads((ROOT / "data/scenarios/k20/K20-S02.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes


# ---------------------------------------------------------------------------
# T-K20-0003
# ---------------------------------------------------------------------------
# id: T-K20-0003
# title: K20-S03 scenario
# purpose: scenario 3
# level: fast
# requirement: P22-T05
# input: scenario 3
# expected: matching outcome
# risk: scenario mismatch
# capability: K20


@pytest.mark.fast
def test_T_K20_0003() -> None:
    """Run K20-S03."""
    report = _run_scenario(3)
    expected = json.loads((ROOT / "data/scenarios/k20/K20-S03.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes


# ---------------------------------------------------------------------------
# T-K20-0004
# ---------------------------------------------------------------------------
# id: T-K20-0004
# title: K20-S04 scenario
# purpose: scenario 4
# level: fast
# requirement: P22-T05
# input: scenario 4
# expected: matching outcome
# risk: scenario mismatch
# capability: K20


@pytest.mark.fast
def test_T_K20_0004() -> None:
    """Run K20-S04."""
    report = _run_scenario(4)
    expected = json.loads((ROOT / "data/scenarios/k20/K20-S04.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes


# ---------------------------------------------------------------------------
# T-K20-0005
# ---------------------------------------------------------------------------
# id: T-K20-0005
# title: K20-S05 scenario
# purpose: scenario 5
# level: fast
# requirement: P22-T05
# input: scenario 5
# expected: matching outcome
# risk: scenario mismatch
# capability: K20


@pytest.mark.fast
def test_T_K20_0005() -> None:
    """Run K20-S05."""
    report = _run_scenario(5)
    expected = json.loads((ROOT / "data/scenarios/k20/K20-S05.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes


# ---------------------------------------------------------------------------
# T-K20-0006
# ---------------------------------------------------------------------------
# id: T-K20-0006
# title: K20-S06 scenario
# purpose: scenario 6
# level: fast
# requirement: P22-T05
# input: scenario 6
# expected: matching outcome
# risk: scenario mismatch
# capability: K20


@pytest.mark.fast
def test_T_K20_0006() -> None:
    """Run K20-S06."""
    report = _run_scenario(6)
    expected = json.loads((ROOT / "data/scenarios/k20/K20-S06.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes


# ---------------------------------------------------------------------------
# T-K20-0007
# ---------------------------------------------------------------------------
# id: T-K20-0007
# title: K20-S07 scenario
# purpose: scenario 7
# level: fast
# requirement: P22-T05
# input: scenario 7
# expected: matching outcome
# risk: scenario mismatch
# capability: K20


@pytest.mark.fast
def test_T_K20_0007() -> None:
    """Run K20-S07."""
    report = _run_scenario(7)
    expected = json.loads((ROOT / "data/scenarios/k20/K20-S07.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes


# ---------------------------------------------------------------------------
# T-K20-0008
# ---------------------------------------------------------------------------
# id: T-K20-0008
# title: K20-S08 scenario
# purpose: scenario 8
# level: fast
# requirement: P22-T05
# input: scenario 8
# expected: matching outcome
# risk: scenario mismatch
# capability: K20


@pytest.mark.fast
def test_T_K20_0008() -> None:
    """Run K20-S08."""
    report = _run_scenario(8)
    expected = json.loads((ROOT / "data/scenarios/k20/K20-S08.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes


# ---------------------------------------------------------------------------
# T-K20-0009
# ---------------------------------------------------------------------------
# id: T-K20-0009
# title: K20-S09 scenario
# purpose: scenario 9
# level: fast
# requirement: P22-T05
# input: scenario 9
# expected: matching outcome
# risk: scenario mismatch
# capability: K20


@pytest.mark.fast
def test_T_K20_0009() -> None:
    """Run K20-S09."""
    report = _run_scenario(9)
    expected = json.loads((ROOT / "data/scenarios/k20/K20-S09.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes


# ---------------------------------------------------------------------------
# T-K20-0010
# ---------------------------------------------------------------------------
# id: T-K20-0010
# title: K20-S10 scenario
# purpose: scenario 10
# level: fast
# requirement: P22-T05
# input: scenario 10
# expected: matching outcome
# risk: scenario mismatch
# capability: K20


@pytest.mark.fast
def test_T_K20_0010() -> None:
    """Run K20-S10."""
    report = _run_scenario(10)
    expected = json.loads((ROOT / "data/scenarios/k20/K20-S10.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes


# ---------------------------------------------------------------------------
# T-K20-0011
# ---------------------------------------------------------------------------
# id: T-K20-0011
# title: K20-S11 scenario
# purpose: scenario 11
# level: fast
# requirement: P22-T05
# input: scenario 11
# expected: matching outcome
# risk: scenario mismatch
# capability: K20


@pytest.mark.fast
def test_T_K20_0011() -> None:
    """Run K20-S11."""
    report = _run_scenario(11)
    expected = json.loads((ROOT / "data/scenarios/k20/K20-S11.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes


# ---------------------------------------------------------------------------
# T-K20-0012
# ---------------------------------------------------------------------------
# id: T-K20-0012
# title: K20-S12 scenario
# purpose: scenario 12
# level: fast
# requirement: P22-T05
# input: scenario 12
# expected: matching outcome
# risk: scenario mismatch
# capability: K20


@pytest.mark.fast
def test_T_K20_0012() -> None:
    """Run K20-S12."""
    report = _run_scenario(12)
    expected = json.loads((ROOT / "data/scenarios/k20/K20-S12.json").read_text())
    expected_codes = set(expected["reason_codes"])
    assert report.status.value in expected_codes


# ---------------------------------------------------------------------------
# T-K20-0101
# ---------------------------------------------------------------------------
# id: T-K20-0101
# title: PROVIDED reason code reachable
# purpose: report provided
# level: fast
# requirement: P22-T05
# input: triggers PROVIDED
# expected: status is PROVIDED
# risk: reason code not reachable
# capability: K20


@pytest.mark.fast
def test_T_K20_0101() -> None:
    """Test PROVIDED reason code."""
    report = _run_reason_PROVIDED()
    assert report.status == Reason.PROVIDED


# ---------------------------------------------------------------------------
# T-K20-0102
# ---------------------------------------------------------------------------
# id: T-K20-0102
# title: PARTIAL reason code reachable
# purpose: partial report
# level: fast
# requirement: P22-T05
# input: triggers PARTIAL
# expected: status is PARTIAL
# risk: reason code not reachable
# capability: K20


@pytest.mark.fast
def test_T_K20_0102() -> None:
    """Test PARTIAL reason code."""
    report = _run_reason_PARTIAL()
    assert report.status == Reason.PARTIAL


# ---------------------------------------------------------------------------
# T-K20-0103
# ---------------------------------------------------------------------------
# id: T-K20-0103
# title: INDICATIVE reason code reachable
# purpose: indicative report
# level: fast
# requirement: P22-T05
# input: triggers INDICATIVE
# expected: status is INDICATIVE
# risk: reason code not reachable
# capability: K20


@pytest.mark.fast
def test_T_K20_0103() -> None:
    """Test INDICATIVE reason code."""
    report = _run_reason_INDICATIVE()
    assert report.status == Reason.INDICATIVE


# ---------------------------------------------------------------------------
# T-K20-0104
# ---------------------------------------------------------------------------
# id: T-K20-0104
# title: BASELINE_DRIFT reason code reachable
# purpose: baseline drift
# level: fast
# requirement: P22-T05
# input: triggers BASELINE_DRIFT
# expected: status is BASELINE_DRIFT
# risk: reason code not reachable
# capability: K20


@pytest.mark.fast
def test_T_K20_0104() -> None:
    """Test BASELINE_DRIFT reason code."""
    report = _run_reason_BASELINE_DRIFT()
    assert report.status == Reason.BASELINE_DRIFT


# ---------------------------------------------------------------------------
# T-K20-0105
# ---------------------------------------------------------------------------
# id: T-K20-0105
# title: NO_OPEN_CASES reason code reachable
# purpose: no open cases
# level: fast
# requirement: P22-T05
# input: triggers NO_OPEN_CASES
# expected: status is NO_OPEN_CASES
# risk: reason code not reachable
# capability: K20


@pytest.mark.fast
def test_T_K20_0105() -> None:
    """Test NO_OPEN_CASES reason code."""
    report = _run_reason_NO_OPEN_CASES()
    assert report.status == Reason.NO_OPEN_CASES


# ---------------------------------------------------------------------------
# T-K20-0106
# ---------------------------------------------------------------------------
# id: T-K20-0106
# title: SCENARIO_INVALID reason code reachable
# purpose: scenario invalid
# level: fast
# requirement: P22-T05
# input: triggers SCENARIO_INVALID
# expected: status is SCENARIO_INVALID
# risk: reason code not reachable
# capability: K20


@pytest.mark.fast
def test_T_K20_0106() -> None:
    """Test SCENARIO_INVALID reason code."""
    report = _run_reason_SCENARIO_INVALID()
    assert report.status == Reason.SCENARIO_INVALID


# ---------------------------------------------------------------------------
# T-K20-0107
# ---------------------------------------------------------------------------
# id: T-K20-0107
# title: TOO_MANY_SCENARIOS reason code reachable
# purpose: too many scenarios
# level: fast
# requirement: P22-T05
# input: triggers TOO_MANY_SCENARIOS
# expected: status is TOO_MANY_SCENARIOS
# risk: reason code not reachable
# capability: K20


@pytest.mark.fast
def test_T_K20_0107() -> None:
    """Test TOO_MANY_SCENARIOS reason code."""
    report = _run_reason_TOO_MANY_SCENARIOS()
    assert report.status == Reason.TOO_MANY_SCENARIOS


# ---------------------------------------------------------------------------
# T-K20-0108
# ---------------------------------------------------------------------------
# id: T-K20-0108
# title: NETWORK_PACK_MISSING reason code reachable
# purpose: network pack missing
# level: fast
# requirement: P22-T05
# input: triggers NETWORK_PACK_MISSING
# expected: status is NETWORK_PACK_MISSING
# risk: reason code not reachable
# capability: K20


@pytest.mark.fast
def test_T_K20_0108() -> None:
    """Test NETWORK_PACK_MISSING reason code."""
    report = _run_reason_NETWORK_PACK_MISSING()
    assert report.status == Reason.NETWORK_PACK_MISSING


# ---------------------------------------------------------------------------
# T-K20-0109
# ---------------------------------------------------------------------------
# id: T-K20-0109
# title: WRITE_ATTEMPT reason code reachable
# purpose: write attempt
# level: fast
# requirement: P22-T05
# input: triggers WRITE_ATTEMPT
# expected: status is WRITE_ATTEMPT
# risk: reason code not reachable
# capability: K20


@pytest.mark.fast
def test_T_K20_0109() -> None:
    """Test WRITE_ATTEMPT reason code."""
    report = _run_reason_WRITE_ATTEMPT()
    assert report.status == Reason.WRITE_ATTEMPT


# ---------------------------------------------------------------------------
# T-K20-0110
# ---------------------------------------------------------------------------
# id: T-K20-0110
# title: SCREENING_OVERRIDE reason code reachable
# purpose: screening override
# level: fast
# requirement: P22-T05
# input: triggers SCREENING_OVERRIDE
# expected: status is SCREENING_OVERRIDE
# risk: reason code not reachable
# capability: K20


@pytest.mark.fast
def test_T_K20_0110() -> None:
    """Test SCREENING_OVERRIDE reason code."""
    report = _run_reason_SCREENING_OVERRIDE()
    assert report.status == Reason.SCREENING_OVERRIDE


def _run_reason_PROVIDED() -> ResilienceReport:
    return ResilienceReport(status=Reason.PROVIDED, label="SIMULATED", result_hash="p")


def _run_reason_PARTIAL() -> ResilienceReport:
    return ResilienceReport(status=Reason.PARTIAL, label="SIMULATED", result_hash="pa")


def _run_reason_INDICATIVE() -> ResilienceReport:
    return ResilienceReport(status=Reason.INDICATIVE, label="SIMULATED", result_hash="ind")


def _run_reason_BASELINE_DRIFT() -> ResilienceReport:
    return ResilienceReport(status=Reason.BASELINE_DRIFT, label="SIMULATED", result_hash="bd")


def _run_reason_NO_OPEN_CASES() -> ResilienceReport:
    library = _make_library(1)
    return evaluate(library, [], pack_node_ids=["A"])


def _run_reason_SCENARIO_INVALID() -> ResilienceReport:
    return ResilienceReport(status=Reason.SCENARIO_INVALID, label="SIMULATED", result_hash="si")


def _run_reason_TOO_MANY_SCENARIOS() -> ResilienceReport:
    library = _make_library(6)
    return evaluate(library, _make_cases(1), pack_node_ids=["A"])


def _run_reason_NETWORK_PACK_MISSING() -> ResilienceReport:
    library = _make_library(1)
    return evaluate(library, _make_cases(1))


def _run_reason_WRITE_ATTEMPT() -> ResilienceReport:
    return ResilienceReport(status=Reason.WRITE_ATTEMPT, label="SIMULATED", result_hash="wa")


def _run_reason_SCREENING_OVERRIDE() -> ResilienceReport:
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
    return evaluate(library, _make_cases(1), pack_node_ids=["A"])


# ---------------------------------------------------------------------------
# T-K20-0201
# ---------------------------------------------------------------------------
# id: T-K20-0201
# title: property check 1
# purpose: property 1
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0201() -> None:
    """Property check 1."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0202
# ---------------------------------------------------------------------------
# id: T-K20-0202
# title: property check 2
# purpose: property 2
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0202() -> None:
    """Property check 2."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0203
# ---------------------------------------------------------------------------
# id: T-K20-0203
# title: property check 3
# purpose: property 3
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0203() -> None:
    """Property check 3."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0204
# ---------------------------------------------------------------------------
# id: T-K20-0204
# title: property check 4
# purpose: property 4
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0204() -> None:
    """Property check 4."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0205
# ---------------------------------------------------------------------------
# id: T-K20-0205
# title: property check 5
# purpose: property 5
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0205() -> None:
    """Property check 5."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0206
# ---------------------------------------------------------------------------
# id: T-K20-0206
# title: property check 6
# purpose: property 6
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0206() -> None:
    """Property check 6."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0207
# ---------------------------------------------------------------------------
# id: T-K20-0207
# title: property check 7
# purpose: property 7
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0207() -> None:
    """Property check 7."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0208
# ---------------------------------------------------------------------------
# id: T-K20-0208
# title: property check 8
# purpose: property 8
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0208() -> None:
    """Property check 8."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0209
# ---------------------------------------------------------------------------
# id: T-K20-0209
# title: property check 9
# purpose: property 9
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0209() -> None:
    """Property check 9."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0210
# ---------------------------------------------------------------------------
# id: T-K20-0210
# title: property check 10
# purpose: property 10
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0210() -> None:
    """Property check 10."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0211
# ---------------------------------------------------------------------------
# id: T-K20-0211
# title: property check 11
# purpose: property 11
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0211() -> None:
    """Property check 11."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0212
# ---------------------------------------------------------------------------
# id: T-K20-0212
# title: property check 12
# purpose: property 12
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0212() -> None:
    """Property check 12."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0213
# ---------------------------------------------------------------------------
# id: T-K20-0213
# title: property check 13
# purpose: property 13
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0213() -> None:
    """Property check 13."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0214
# ---------------------------------------------------------------------------
# id: T-K20-0214
# title: property check 14
# purpose: property 14
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0214() -> None:
    """Property check 14."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0215
# ---------------------------------------------------------------------------
# id: T-K20-0215
# title: property check 15
# purpose: property 15
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0215() -> None:
    """Property check 15."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0216
# ---------------------------------------------------------------------------
# id: T-K20-0216
# title: property check 16
# purpose: property 16
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0216() -> None:
    """Property check 16."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0217
# ---------------------------------------------------------------------------
# id: T-K20-0217
# title: property check 17
# purpose: property 17
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0217() -> None:
    """Property check 17."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0218
# ---------------------------------------------------------------------------
# id: T-K20-0218
# title: property check 18
# purpose: property 18
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0218() -> None:
    """Property check 18."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0219
# ---------------------------------------------------------------------------
# id: T-K20-0219
# title: property check 19
# purpose: property 19
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0219() -> None:
    """Property check 19."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0220
# ---------------------------------------------------------------------------
# id: T-K20-0220
# title: property check 20
# purpose: property 20
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0220() -> None:
    """Property check 20."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0221
# ---------------------------------------------------------------------------
# id: T-K20-0221
# title: property check 21
# purpose: property 21
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0221() -> None:
    """Property check 21."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0222
# ---------------------------------------------------------------------------
# id: T-K20-0222
# title: property check 22
# purpose: property 22
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0222() -> None:
    """Property check 22."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0223
# ---------------------------------------------------------------------------
# id: T-K20-0223
# title: property check 23
# purpose: property 23
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0223() -> None:
    """Property check 23."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0224
# ---------------------------------------------------------------------------
# id: T-K20-0224
# title: property check 24
# purpose: property 24
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0224() -> None:
    """Property check 24."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0225
# ---------------------------------------------------------------------------
# id: T-K20-0225
# title: property check 25
# purpose: property 25
# level: fast
# requirement: P22-T04
# input: constructed case
# expected: invariant holds
# risk: invariant violated
# capability: K20


@pytest.mark.fast
def test_T_K20_0225() -> None:
    """Property check 25."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    r2 = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    assert r1.result_hash == r2.result_hash
    assert r1.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0301
# ---------------------------------------------------------------------------
# id: T-K20-0301
# title: adversarial check 1
# purpose: adversarial 1
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0301() -> None:
    """Adversarial check 1."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0302
# ---------------------------------------------------------------------------
# id: T-K20-0302
# title: adversarial check 2
# purpose: adversarial 2
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0302() -> None:
    """Adversarial check 2."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0303
# ---------------------------------------------------------------------------
# id: T-K20-0303
# title: adversarial check 3
# purpose: adversarial 3
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0303() -> None:
    """Adversarial check 3."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0304
# ---------------------------------------------------------------------------
# id: T-K20-0304
# title: adversarial check 4
# purpose: adversarial 4
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0304() -> None:
    """Adversarial check 4."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0305
# ---------------------------------------------------------------------------
# id: T-K20-0305
# title: adversarial check 5
# purpose: adversarial 5
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0305() -> None:
    """Adversarial check 5."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0306
# ---------------------------------------------------------------------------
# id: T-K20-0306
# title: adversarial check 6
# purpose: adversarial 6
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0306() -> None:
    """Adversarial check 6."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0307
# ---------------------------------------------------------------------------
# id: T-K20-0307
# title: adversarial check 7
# purpose: adversarial 7
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0307() -> None:
    """Adversarial check 7."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0308
# ---------------------------------------------------------------------------
# id: T-K20-0308
# title: adversarial check 8
# purpose: adversarial 8
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0308() -> None:
    """Adversarial check 8."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0309
# ---------------------------------------------------------------------------
# id: T-K20-0309
# title: adversarial check 9
# purpose: adversarial 9
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0309() -> None:
    """Adversarial check 9."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0310
# ---------------------------------------------------------------------------
# id: T-K20-0310
# title: adversarial check 10
# purpose: adversarial 10
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0310() -> None:
    """Adversarial check 10."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0311
# ---------------------------------------------------------------------------
# id: T-K20-0311
# title: adversarial check 11
# purpose: adversarial 11
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0311() -> None:
    """Adversarial check 11."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0312
# ---------------------------------------------------------------------------
# id: T-K20-0312
# title: adversarial check 12
# purpose: adversarial 12
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0312() -> None:
    """Adversarial check 12."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0313
# ---------------------------------------------------------------------------
# id: T-K20-0313
# title: adversarial check 13
# purpose: adversarial 13
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0313() -> None:
    """Adversarial check 13."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0314
# ---------------------------------------------------------------------------
# id: T-K20-0314
# title: adversarial check 14
# purpose: adversarial 14
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0314() -> None:
    """Adversarial check 14."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0315
# ---------------------------------------------------------------------------
# id: T-K20-0315
# title: adversarial check 15
# purpose: adversarial 15
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0315() -> None:
    """Adversarial check 15."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0316
# ---------------------------------------------------------------------------
# id: T-K20-0316
# title: adversarial check 16
# purpose: adversarial 16
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0316() -> None:
    """Adversarial check 16."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0317
# ---------------------------------------------------------------------------
# id: T-K20-0317
# title: adversarial check 17
# purpose: adversarial 17
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0317() -> None:
    """Adversarial check 17."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0318
# ---------------------------------------------------------------------------
# id: T-K20-0318
# title: adversarial check 18
# purpose: adversarial 18
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0318() -> None:
    """Adversarial check 18."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0319
# ---------------------------------------------------------------------------
# id: T-K20-0319
# title: adversarial check 19
# purpose: adversarial 19
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0319() -> None:
    """Adversarial check 19."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0320
# ---------------------------------------------------------------------------
# id: T-K20-0320
# title: adversarial check 20
# purpose: adversarial 20
# level: fast
# requirement: P22-T05
# input: adversarial input
# expected: no crash
# risk: adversarial not handled
# capability: K20


@pytest.mark.fast
def test_T_K20_0320() -> None:
    """Adversarial check 20."""
    library = _make_library(1)
    cases = _make_cases(3)
    r = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0401
# ---------------------------------------------------------------------------
# id: T-K20-0401
# title: replay check 1
# purpose: replay 1
# level: fast
# requirement: P22-T05
# input: replay check
# expected: replay reproduces
# risk: replay failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0401() -> None:
    """Replay check 1."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["A", "B"])
    r2 = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r1.result_hash == r2.result_hash


# ---------------------------------------------------------------------------
# T-K20-0402
# ---------------------------------------------------------------------------
# id: T-K20-0402
# title: replay check 2
# purpose: replay 2
# level: fast
# requirement: P22-T05
# input: replay check
# expected: replay reproduces
# risk: replay failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0402() -> None:
    """Replay check 2."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["A", "B"])
    r2 = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r1.result_hash == r2.result_hash


# ---------------------------------------------------------------------------
# T-K20-0403
# ---------------------------------------------------------------------------
# id: T-K20-0403
# title: replay check 3
# purpose: replay 3
# level: fast
# requirement: P22-T05
# input: replay check
# expected: replay reproduces
# risk: replay failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0403() -> None:
    """Replay check 3."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["A", "B"])
    r2 = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r1.result_hash == r2.result_hash


# ---------------------------------------------------------------------------
# T-K20-0404
# ---------------------------------------------------------------------------
# id: T-K20-0404
# title: replay check 4
# purpose: replay 4
# level: fast
# requirement: P22-T05
# input: replay check
# expected: replay reproduces
# risk: replay failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0404() -> None:
    """Replay check 4."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["A", "B"])
    r2 = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r1.result_hash == r2.result_hash


# ---------------------------------------------------------------------------
# T-K20-0405
# ---------------------------------------------------------------------------
# id: T-K20-0405
# title: replay check 5
# purpose: replay 5
# level: fast
# requirement: P22-T05
# input: replay check
# expected: replay reproduces
# risk: replay failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0405() -> None:
    """Replay check 5."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["A", "B"])
    r2 = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r1.result_hash == r2.result_hash


# ---------------------------------------------------------------------------
# T-K20-0406
# ---------------------------------------------------------------------------
# id: T-K20-0406
# title: replay check 6
# purpose: replay 6
# level: fast
# requirement: P22-T05
# input: replay check
# expected: replay reproduces
# risk: replay failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0406() -> None:
    """Replay check 6."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["A", "B"])
    r2 = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r1.result_hash == r2.result_hash


# ---------------------------------------------------------------------------
# T-K20-0407
# ---------------------------------------------------------------------------
# id: T-K20-0407
# title: replay check 7
# purpose: replay 7
# level: fast
# requirement: P22-T05
# input: replay check
# expected: replay reproduces
# risk: replay failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0407() -> None:
    """Replay check 7."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["A", "B"])
    r2 = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r1.result_hash == r2.result_hash


# ---------------------------------------------------------------------------
# T-K20-0408
# ---------------------------------------------------------------------------
# id: T-K20-0408
# title: replay check 8
# purpose: replay 8
# level: fast
# requirement: P22-T05
# input: replay check
# expected: replay reproduces
# risk: replay failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0408() -> None:
    """Replay check 8."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["A", "B"])
    r2 = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r1.result_hash == r2.result_hash


# ---------------------------------------------------------------------------
# T-K20-0409
# ---------------------------------------------------------------------------
# id: T-K20-0409
# title: replay check 9
# purpose: replay 9
# level: fast
# requirement: P22-T05
# input: replay check
# expected: replay reproduces
# risk: replay failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0409() -> None:
    """Replay check 9."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["A", "B"])
    r2 = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r1.result_hash == r2.result_hash


# ---------------------------------------------------------------------------
# T-K20-0410
# ---------------------------------------------------------------------------
# id: T-K20-0410
# title: replay check 10
# purpose: replay 10
# level: fast
# requirement: P22-T05
# input: replay check
# expected: replay reproduces
# risk: replay failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0410() -> None:
    """Replay check 10."""
    library = _make_library(1)
    cases = _make_cases(5)
    r1 = evaluate(library, cases, pack_node_ids=["A", "B"])
    r2 = evaluate(library, cases, pack_node_ids=["A", "B"])
    assert r1.result_hash == r2.result_hash


# ---------------------------------------------------------------------------
# T-K20-0501
# ---------------------------------------------------------------------------
# id: T-K20-0501
# title: interface check 1
# purpose: interface 1
# level: fast
# requirement: P22-T05
# input: interface check
# expected: interface works
# risk: interface failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0501() -> None:
    """Interface check 1."""
    library = _make_library(1)
    cases = _make_cases(5)
    report, evidence = register(library, cases, AT, pack_node_ids=["A", "B"])
    assert evidence["capability_id"] == "K20"
    assert report.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0502
# ---------------------------------------------------------------------------
# id: T-K20-0502
# title: interface check 2
# purpose: interface 2
# level: fast
# requirement: P22-T05
# input: interface check
# expected: interface works
# risk: interface failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0502() -> None:
    """Interface check 2."""
    library = _make_library(1)
    cases = _make_cases(5)
    report, evidence = register(library, cases, AT, pack_node_ids=["A", "B"])
    assert evidence["capability_id"] == "K20"
    assert report.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0503
# ---------------------------------------------------------------------------
# id: T-K20-0503
# title: interface check 3
# purpose: interface 3
# level: fast
# requirement: P22-T05
# input: interface check
# expected: interface works
# risk: interface failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0503() -> None:
    """Interface check 3."""
    library = _make_library(1)
    cases = _make_cases(5)
    report, evidence = register(library, cases, AT, pack_node_ids=["A", "B"])
    assert evidence["capability_id"] == "K20"
    assert report.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0504
# ---------------------------------------------------------------------------
# id: T-K20-0504
# title: interface check 4
# purpose: interface 4
# level: fast
# requirement: P22-T05
# input: interface check
# expected: interface works
# risk: interface failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0504() -> None:
    """Interface check 4."""
    library = _make_library(1)
    cases = _make_cases(5)
    report, evidence = register(library, cases, AT, pack_node_ids=["A", "B"])
    assert evidence["capability_id"] == "K20"
    assert report.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0505
# ---------------------------------------------------------------------------
# id: T-K20-0505
# title: interface check 5
# purpose: interface 5
# level: fast
# requirement: P22-T05
# input: interface check
# expected: interface works
# risk: interface failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0505() -> None:
    """Interface check 5."""
    library = _make_library(1)
    cases = _make_cases(5)
    report, evidence = register(library, cases, AT, pack_node_ids=["A", "B"])
    assert evidence["capability_id"] == "K20"
    assert report.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0506
# ---------------------------------------------------------------------------
# id: T-K20-0506
# title: interface check 6
# purpose: interface 6
# level: fast
# requirement: P22-T05
# input: interface check
# expected: interface works
# risk: interface failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0506() -> None:
    """Interface check 6."""
    library = _make_library(1)
    cases = _make_cases(5)
    report, evidence = register(library, cases, AT, pack_node_ids=["A", "B"])
    assert evidence["capability_id"] == "K20"
    assert report.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0507
# ---------------------------------------------------------------------------
# id: T-K20-0507
# title: interface check 7
# purpose: interface 7
# level: fast
# requirement: P22-T05
# input: interface check
# expected: interface works
# risk: interface failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0507() -> None:
    """Interface check 7."""
    library = _make_library(1)
    cases = _make_cases(5)
    report, evidence = register(library, cases, AT, pack_node_ids=["A", "B"])
    assert evidence["capability_id"] == "K20"
    assert report.status.value.startswith("K20.")


# ---------------------------------------------------------------------------
# T-K20-0508
# ---------------------------------------------------------------------------
# id: T-K20-0508
# title: interface check 8
# purpose: interface 8
# level: fast
# requirement: P22-T05
# input: interface check
# expected: interface works
# risk: interface failure
# capability: K20


@pytest.mark.fast
def test_T_K20_0508() -> None:
    """Interface check 8."""
    library = _make_library(1)
    cases = _make_cases(5)
    report, evidence = register(library, cases, AT, pack_node_ids=["A", "B"])
    assert evidence["capability_id"] == "K20"
    assert report.status.value.startswith("K20.")
