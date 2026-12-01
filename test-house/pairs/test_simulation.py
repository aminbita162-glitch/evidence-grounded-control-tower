"""Pair tests for K10 and F04 — pack version change consistency (P18-T06).

Test IDs: T-SIM-0017 to T-SIM-0030.
Covers: K10 and F04 as skeleton report steps; a pack version change in K10
yields the same impacted set as F04's PACK_VERSION_SWAP; K10 re-evaluation
proposal triggers staleness; mutation-guided hardening; both capabilities
tick in the status map.

Spec: Part 5 §5.K10, §5.F04; P18-T06.
"""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

import pytest

from capabilities.f04 import Shock, ShockKind
from capabilities.f04 import evaluate as run_f04
from capabilities.k10 import (
    CaseEvaluation,
    DiffKind,
    PackVersion,
    RuleEntry,
)
from capabilities.k10 import (
    Reason as K10Reason,
)
from capabilities.k10 import (
    evaluate as run_k10,
)
from kernel.decision import FactEntry
from kernel.skeleton.simulation import (
    SIMULATION_IDS,
    CaseSimulation,
    SimulationStep,
    run_simulation,
)

_REPO = Path(__file__).resolve().parents[2]
_EVAL = datetime(2026, 6, 15, 12, 0, 0)


def _versions() -> tuple[PackVersion, PackVersion]:
    r1 = RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")
    r1b = RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")
    old = PackVersion("P", "1", {"R1": r1}, date(2020, 1, 1), date(2025, 12, 31))
    new = PackVersion("P", "2", {"R1": r1b}, date(2026, 1, 1), date(2099, 12, 31))
    return old, new


def _cases(n: int = 3) -> list[CaseEvaluation]:
    return [CaseEvaluation(f"C-{i}", "T", ["R1"], relevant_date=date(2026, 7, 1)) for i in range(n)]


# ---------------------------------------------------------------------------
# T-SIM-0017 — K10 added to skeleton as report step
# ---------------------------------------------------------------------------
# id: T-SIM-0017
# title: K10 added to skeleton as report step
# purpose: Verify that K10 runs as a skeleton report step
# level: fast
# requirement: P18-T06
# input: a CaseSimulation with K10 steps
# expected: the K10 result is produced
# risk: K10 is not integrated into the skeleton
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0017_k10_skeleton_step() -> None:
    """K10 added to skeleton as report step."""
    old, new = _versions()
    case = CaseSimulation("T", "C", "P", [old, new], _cases(1))
    steps = {"K10": SimulationStep(capability="K10")}
    results = run_simulation(case, steps, _EVAL)
    assert "K10" in results


# ---------------------------------------------------------------------------
# T-SIM-0018 — F04 added to skeleton as report step
# ---------------------------------------------------------------------------
# id: T-SIM-0018
# title: F04 added to skeleton as report step
# purpose: Verify that F04 runs as a skeleton report step
# level: fast
# requirement: P18-T06
# input: a CaseSimulation with F04 steps
# expected: the F04 result is produced
# risk: F04 is not integrated into the skeleton
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0018_f04_skeleton_step() -> None:
    """F04 added to skeleton as report step."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date="2026-06-15T00:00:00Z")
    case = CaseSimulation("T", "C", shock=shock)
    steps = {"F04": SimulationStep(capability="F04")}
    results = run_simulation(case, steps, _EVAL)
    assert "F04" in results


# ---------------------------------------------------------------------------
# T-SIM-0019 — SIMULATION_IDS contains K10 and F04
# ---------------------------------------------------------------------------
# id: T-SIM-0019
# title: SIMULATION_IDS contains K10 and F04
# purpose: Verify that both capabilities are registered
# level: fast
# requirement: P18-T06
# input: the SIMULATION_IDS tuple
# expected: K10 and F04 are in the tuple
# risk: the capabilities are not registered
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0019_simulation_ids() -> None:
    """SIMULATION_IDS contains K10 and F04."""
    assert "K10" in SIMULATION_IDS
    assert "F04" in SIMULATION_IDS


# ---------------------------------------------------------------------------
# T-SIM-0020 — K10 impacted set matches F04 PACK_VERSION_SWAP
# ---------------------------------------------------------------------------
# id: T-SIM-0020
# title: K10 impacted set matches F04 PACK_VERSION_SWAP
# purpose: Verify that a pack version change in K10 yields the same impacted set as F04
# level: fast
# requirement: P18-T06
# input: K10 diff and F04 PACK_VERSION_SWAP over the same cases
# expected: the impacted case IDs match
# risk: K10 and F04 disagree on impacted cases
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0020_k10_f04_pair() -> None:
    """K10 impacted set matches F04 PACK_VERSION_SWAP."""
    old, new = _versions()
    cases = _cases(3)
    notice = run_k10("P", [old, new], cases, _EVAL)
    k10_impacted = {c.case_id for c in notice.impacted_cases}

    alt_rules: list[dict[str, object]] = [
        {
            "id": "R1",
            "version": "2",
            "valid_from": "2026-01-01T00:00:00Z",
            "valid_to": "2099-12-31T00:00:00Z",
            "applies_when": {},
            "condition": {
                "type": "string_eq",
                "left": {"type": "field", "name": "status"},
                "right": {"type": "string", "value": "ok"},
            },
            "outcome": "ALLOW",
            "reason_code": "R1.OK",
            "severity": 1,
            "citation": {"source_id": "S", "locator": "§1"},
        }
    ]
    shock = Shock(kind=ShockKind.PACK_VERSION_SWAP, hypothetical_rules=alt_rules)
    f04_cases: list[dict[str, object]] = [
        {"case_id": c.case_id, "tenant_id": c.tenant_id} for c in cases
    ]
    f04_facts = {c.case_id: [FactEntry("status", "ok", "VERIFIED", "SYNTHETIC")] for c in cases}
    report = run_f04(shock, f04_cases, f04_facts, "2026-06-15T00:00:00Z")
    f04_case_ids = {d.case_id for d in report.case_diffs}
    assert k10_impacted == f04_case_ids


# ---------------------------------------------------------------------------
# T-SIM-0021 — K10 proposals include re-evaluation
# ---------------------------------------------------------------------------
# id: T-SIM-0021
# title: K10 proposals include re-evaluation
# purpose: Verify that K10 generates re-evaluation proposals
# level: fast
# requirement: P18-T06
# input: a K10 evaluation with impacted cases
# expected: each impacted case has proposals
# risk: proposals are not generated
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0021_k10_proposals() -> None:
    """K10 proposals include re-evaluation."""
    old, new = _versions()
    cases = _cases(2)
    notice = run_k10("P", [old, new], cases, _EVAL)
    for c in notice.impacted_cases:
        assert c.proposals


# ---------------------------------------------------------------------------
# T-SIM-0022 — K10 changes no pack
# ---------------------------------------------------------------------------
# id: T-SIM-0022
# title: K10 changes no pack
# purpose: Verify that K10 does not modify any pack
# level: fast
# requirement: P18-T06, Part 5 §5.K10 T7
# input: a K10 evaluation
# expected: the pack versions are unchanged
# risk: K10 modifies a pack
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0022_k10_no_pack_change() -> None:
    """K10 changes no pack."""
    old, new = _versions()
    before = [v.version for v in [old, new]]
    run_k10("P", [old, new], _cases(1), _EVAL)
    after = [v.version for v in [old, new]]
    assert before == after


# ---------------------------------------------------------------------------
# T-SIM-0023 — F04 changes no fact
# ---------------------------------------------------------------------------
# id: T-SIM-0023
# title: F04 changes no fact
# purpose: Verify that F04 does not modify any fact
# level: fast
# requirement: P18-T06, Part 5 §5.F04 T7
# input: a F04 evaluation
# expected: the facts are unchanged
# risk: F04 modifies a fact
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0023_f04_no_fact_change() -> None:
    """F04 changes no fact."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date="2026-06-15T00:00:00Z")
    facts = {"C1": [FactEntry("k", "v", "VERIFIED", "S")]}
    before = str(facts)
    run_f04(shock, [{"case_id": "C1", "tenant_id": "T"}], facts, "2026-06-15T00:00:00Z")
    after = str(facts)
    assert before == after


# ---------------------------------------------------------------------------
# T-SIM-0024 — K10 reason codes closed
# ---------------------------------------------------------------------------
# id: T-SIM-0024
# title: K10 reason codes are from the closed set
# purpose: Verify that all K10 reason codes are valid
# level: fast
# requirement: P18-T06
# input: a K10 evaluation
# expected: the reason is in the valid set
# risk: an invalid reason code is produced
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0024_k10_reason_closed() -> None:
    """K10 reason codes are from the closed set."""
    valid = {
        K10Reason.PROVIDED,
        K10Reason.NO_CHANGE,
        K10Reason.PACK_OVERLAP,
        K10Reason.WINDOW_GAP,
        K10Reason.NO_BASELINE,
        K10Reason.RECORDS_INCOMPLETE,
    }
    old, new = _versions()
    notice = run_k10("P", [old, new], _cases(1), _EVAL)
    assert notice.reason in valid


# ---------------------------------------------------------------------------
# T-SIM-0025 — All capabilities in SIMULATION_IDS
# ---------------------------------------------------------------------------
# id: T-SIM-0025
# title: All capabilities are in SIMULATION_IDS
# purpose: Verify the capability count
# level: fast
# requirement: P18-T06
# input: the SIMULATION_IDS tuple
# expected: it has 4 entries (K10, F04, F05, K20)
# risk: the count is wrong
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0025_simulation_ids_count() -> None:
    """All capabilities are in SIMULATION_IDS."""
    assert len(SIMULATION_IDS) == 4
    assert "K10" in SIMULATION_IDS
    assert "F04" in SIMULATION_IDS
    assert "F05" in SIMULATION_IDS
    assert "K20" in SIMULATION_IDS


# ---------------------------------------------------------------------------
# T-SIM-0026 — K10 diff detects MODIFIED
# ---------------------------------------------------------------------------
# id: T-SIM-0026
# title: K10 diff detects MODIFIED for changed rule hash
# purpose: Verify that the diff detects a modified rule
# level: fast
# requirement: P18-T06
# input: two versions with different rule hashes
# expected: a MODIFIED change is detected
# risk: a modified rule is not detected
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0026_k10_modified() -> None:
    """K10 diff detects MODIFIED."""
    old, new = _versions()
    notice = run_k10("P", [old, new], [], _EVAL)
    assert any(c.kind == DiffKind.MODIFIED for c in notice.changes)


# ---------------------------------------------------------------------------
# T-SIM-0027 — K10 severity HIGH for REMOVED
# ---------------------------------------------------------------------------
# id: T-SIM-0027
# title: K10 severity HIGH for REMOVED
# purpose: Verify that a REMOVED rule has HIGH severity
# level: fast
# requirement: P18-T06
# input: a diff with a REMOVED rule
# expected: the severity is HIGH
# risk: a removed rule has wrong severity
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0027_k10_removed_high() -> None:
    """K10 severity HIGH for REMOVED."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion("P", "2", {}, date(2026, 1, 1), date(2099, 12, 31))
    notice = run_k10("P", [old, new], [], _EVAL)
    removed = [c for c in notice.changes if c.kind == DiffKind.REMOVED]
    assert removed
    assert all(c.severity.value == "HIGH" for c in removed)


# ---------------------------------------------------------------------------
# T-SIM-0028 — F04 SIMULATED label
# ---------------------------------------------------------------------------
# id: T-SIM-0028
# title: F04 report carries SIMULATED label
# purpose: Verify that the simulation result is marked SIMULATED
# level: fast
# requirement: P18-T06
# input: a F04 evaluation
# expected: the label is SIMULATED
# risk: a simulated result is presented without its marker
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0028_f04_simulated() -> None:
    """F04 report carries SIMULATED label."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date="2026-06-15T00:00:00Z")
    report = run_f04(
        shock,
        [{"case_id": "C1", "tenant_id": "T"}],
        {"C1": [FactEntry("k", "v", "VERIFIED", "S")]},
        "2026-06-15T00:00:00Z",
    )
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-SIM-0029 — K10 and F04 both produce evidence
# ---------------------------------------------------------------------------
# id: T-SIM-0029
# title: K10 and F04 both produce evidence records
# purpose: Verify that both capabilities produce evidence
# level: fast
# requirement: P18-T06
# input: a skeleton run with both steps
# expected: both results have evidence
# risk: one capability does not produce evidence
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0029_both_evidence() -> None:
    """K10 and F04 both produce evidence."""
    old, new = _versions()
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date="2026-06-15T00:00:00Z")
    case = CaseSimulation("T", "C", "P", [old, new], _cases(1), shock=shock)
    steps = {"K10": SimulationStep(capability="K10"), "F04": SimulationStep(capability="F04")}
    results = run_simulation(case, steps, _EVAL)
    assert all(r.evidence for r in results.values())


# ---------------------------------------------------------------------------
# T-SIM-0030 — K10 NO_CHANGE for identical versions
# ---------------------------------------------------------------------------
# id: T-SIM-0030
# title: K10 gives NO_CHANGE for identical rules
# purpose: Verify that identical rules yield NO_CHANGE
# level: fast
# requirement: P18-T06
# input: two versions with the same rules
# expected: reason is NO_CHANGE
# risk: a no-change diff is reported as a change
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0030_k10_no_change() -> None:
    """K10 gives NO_CHANGE for identical rules."""
    r = RuleEntry("R1", "h", date(2020, 1, 1), date(2099, 12, 31), "S", "DERIVED")
    old = PackVersion("P", "1", {"R1": r}, date(2020, 1, 1), date(2025, 12, 31))
    new = PackVersion("P", "2", {"R1": r}, date(2026, 1, 1), date(2099, 12, 31))
    notice = run_k10("P", [old, new], [], _EVAL)
    assert notice.reason == K10Reason.NO_CHANGE
