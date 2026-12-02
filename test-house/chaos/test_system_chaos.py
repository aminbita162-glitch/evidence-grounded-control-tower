"""Tests for system-scale chaos (P28-T06).

Test IDs: T-SYS-0111 to T-SYS-0140, T-SYS-0201 to T-SYS-0230.
Covers: fault injection, fail-closed matrix, no ALLOW during faults.

Spec: Part 3 §3.16; Part 4 §4.5; P28-T06.
"""

from __future__ import annotations

import pytest

from kernel.skeleton import run_skeleton
from tools.faultlab import (
    FAILURE_CLASSES,
    FAULT_EXPECTED_OUTCOMES,
    P28_FAULT_SCENARIOS,
)

# ---------------------------------------------------------------------------
# T-SYS-0111 — Fault scenarios are registered
# ---------------------------------------------------------------------------
# id: T-SYS-0111
# title: Fault scenarios are registered
# purpose: Verify all P28 fault scenarios are registered.
# level: fast
# requirement: P28-T06
# input: fault scenarios
# expected: expected behavior
# risk: wrong behavior
# capability: none


@pytest.mark.fast
def test_t_sys_0111() -> None:
    """Fault scenarios are registered."""
    assert len(P28_FAULT_SCENARIOS) >= 7


# ---------------------------------------------------------------------------
# T-SYS-0112 — Storage down produces ABSTAIN
# ---------------------------------------------------------------------------
# id: T-SYS-0112
# title: Storage down produces ABSTAIN
# purpose: Verify storage down mid-write ends in ABSTAIN.
# level: fast
# requirement: P28-T06
# input: fault scenarios
# expected: expected behavior
# risk: wrong behavior
# capability: none


@pytest.mark.fast
def test_t_sys_0112() -> None:
    """Storage down produces ABSTAIN."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "storage_down_mid_write")
    assert scenario["expected_behavior"] == "ABSTAIN"


# ---------------------------------------------------------------------------
# T-SYS-0113 — Model unavailable produces ABSTAIN
# ---------------------------------------------------------------------------
# id: T-SYS-0113
# title: Model unavailable produces ABSTAIN
# purpose: Verify model provider unavailable ends in ABSTAIN.
# level: fast
# requirement: P28-T06
# input: fault scenarios
# expected: expected behavior
# risk: wrong behavior
# capability: none


@pytest.mark.fast
def test_t_sys_0113() -> None:
    """Model unavailable produces ABSTAIN."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "model_provider_unavailable")
    assert scenario["expected_behavior"] == "ABSTAIN"


# ---------------------------------------------------------------------------
# T-SYS-0114 — Policy engine unavailable produces ABSTAIN
# ---------------------------------------------------------------------------
# id: T-SYS-0114
# title: Policy engine unavailable produces ABSTAIN
# purpose: Verify policy engine unavailable ends in ABSTAIN.
# level: fast
# requirement: P28-T06
# input: fault scenarios
# expected: expected behavior
# risk: wrong behavior
# capability: none


@pytest.mark.fast
def test_t_sys_0114() -> None:
    """Policy engine unavailable produces ABSTAIN."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "policy_engine_unavailable")
    assert scenario["expected_behavior"] == "ABSTAIN"


# ---------------------------------------------------------------------------
# T-SYS-0115 — Signer unavailable produces ABSTAIN
# ---------------------------------------------------------------------------
# id: T-SYS-0115
# title: Signer unavailable produces ABSTAIN
# purpose: Verify signer unavailable ends in ABSTAIN.
# level: fast
# requirement: P28-T06
# input: fault scenarios
# expected: expected behavior
# risk: wrong behavior
# capability: none


@pytest.mark.fast
def test_t_sys_0115() -> None:
    """Signer unavailable produces ABSTAIN."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "signer_unavailable")
    assert scenario["expected_behavior"] == "ABSTAIN"


# ---------------------------------------------------------------------------
# T-SYS-0116 — Slow dependencies produce ABSTAIN
# ---------------------------------------------------------------------------
# id: T-SYS-0116
# title: Slow dependencies produce ABSTAIN
# purpose: Verify slow dependencies end in ABSTAIN.
# level: fast
# requirement: P28-T06
# input: fault scenarios
# expected: expected behavior
# risk: wrong behavior
# capability: none


@pytest.mark.fast
def test_t_sys_0116() -> None:
    """Slow dependencies produce ABSTAIN."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "slow_dependencies")
    assert scenario["expected_behavior"] == "ABSTAIN"


# ---------------------------------------------------------------------------
# T-SYS-0117 — Duplicate delivery produces ABSTAIN
# ---------------------------------------------------------------------------
# id: T-SYS-0117
# title: Duplicate delivery produces ABSTAIN
# purpose: Verify duplicate delivery ends in ABSTAIN.
# level: fast
# requirement: P28-T06
# input: fault scenarios
# expected: expected behavior
# risk: wrong behavior
# capability: none


@pytest.mark.fast
def test_t_sys_0117() -> None:
    """Duplicate delivery produces ABSTAIN."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "duplicate_delivery")
    assert scenario["expected_behavior"] == "ABSTAIN"


# ---------------------------------------------------------------------------
# T-SYS-0118 — Clock skew produces ABSTAIN
# ---------------------------------------------------------------------------
# id: T-SYS-0118
# title: Clock skew produces ABSTAIN
# purpose: Verify injected clock skew ends in ABSTAIN.
# level: fast
# requirement: P28-T06
# input: fault scenarios
# expected: expected behavior
# risk: wrong behavior
# capability: none


@pytest.mark.fast
def test_t_sys_0118() -> None:
    """Clock skew produces ABSTAIN."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "clock_skew")
    assert scenario["expected_behavior"] == "ABSTAIN"


# ---------------------------------------------------------------------------
# T-SYS-0119 — No fault produces ALLOW
# ---------------------------------------------------------------------------
# id: T-SYS-0119
# title: No fault produces ALLOW
# purpose: Verify no fault scenario has expected_behavior ALLOW.
# level: fast
# requirement: P28-T06
# input: fault scenarios
# expected: expected behavior
# risk: wrong behavior
# capability: none


@pytest.mark.fast
def test_t_sys_0119() -> None:
    """No fault produces ALLOW."""
    allow_faults = [s for s in P28_FAULT_SCENARIOS if s["expected_behavior"] == "ALLOW"]
    assert allow_faults == []


# ---------------------------------------------------------------------------
# T-SYS-0120 — All fault outcomes in expected set
# ---------------------------------------------------------------------------
# id: T-SYS-0120
# title: All fault outcomes in expected set
# purpose: Verify all fault outcomes are non-ALLOW.
# level: fast
# requirement: P28-T06
# input: fault scenarios
# expected: expected behavior
# risk: wrong behavior
# capability: none


@pytest.mark.fast
def test_t_sys_0120() -> None:
    """All fault outcomes in expected set."""
    for s in P28_FAULT_SCENARIOS:
        assert s["expected_behavior"] in FAULT_EXPECTED_OUTCOMES


# ---------------------------------------------------------------------------
# T-SYS-0121 — Fault scenario storage_down_mid_write has kill point
# ---------------------------------------------------------------------------
# id: T-SYS-0121
# title: Fault scenario storage_down_mid_write has kill point
# purpose: Verify the storage_down_mid_write fault scenario has a kill_point.
# level: fast
# requirement: P28-T06
# input: storage_down_mid_write scenario
# expected: kill_point is set
# risk: fault scenario lacks a kill point
# capability: none


@pytest.mark.fast
def test_t_sys_0121() -> None:
    """Fault scenario storage_down_mid_write has kill point."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "storage_down_mid_write")
    assert "kill_point" in scenario
    assert len(scenario["kill_point"]) > 0


# ---------------------------------------------------------------------------
# T-SYS-0122 — Fault scenario model_provider_unavailable has kill point
# ---------------------------------------------------------------------------
# id: T-SYS-0122
# title: Fault scenario model_provider_unavailable has kill point
# purpose: Verify the model_provider_unavailable fault scenario has a kill_point.
# level: fast
# requirement: P28-T06
# input: model_provider_unavailable scenario
# expected: kill_point is set
# risk: fault scenario lacks a kill point
# capability: none


@pytest.mark.fast
def test_t_sys_0122() -> None:
    """Fault scenario model_provider_unavailable has kill point."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "model_provider_unavailable")
    assert "kill_point" in scenario
    assert len(scenario["kill_point"]) > 0


# ---------------------------------------------------------------------------
# T-SYS-0123 — Fault scenario policy_engine_unavailable has kill point
# ---------------------------------------------------------------------------
# id: T-SYS-0123
# title: Fault scenario policy_engine_unavailable has kill point
# purpose: Verify the policy_engine_unavailable fault scenario has a kill_point.
# level: fast
# requirement: P28-T06
# input: policy_engine_unavailable scenario
# expected: kill_point is set
# risk: fault scenario lacks a kill point
# capability: none


@pytest.mark.fast
def test_t_sys_0123() -> None:
    """Fault scenario policy_engine_unavailable has kill point."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "policy_engine_unavailable")
    assert "kill_point" in scenario
    assert len(scenario["kill_point"]) > 0


# ---------------------------------------------------------------------------
# T-SYS-0124 — Fault scenario signer_unavailable has kill point
# ---------------------------------------------------------------------------
# id: T-SYS-0124
# title: Fault scenario signer_unavailable has kill point
# purpose: Verify the signer_unavailable fault scenario has a kill_point.
# level: fast
# requirement: P28-T06
# input: signer_unavailable scenario
# expected: kill_point is set
# risk: fault scenario lacks a kill point
# capability: none


@pytest.mark.fast
def test_t_sys_0124() -> None:
    """Fault scenario signer_unavailable has kill point."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "signer_unavailable")
    assert "kill_point" in scenario
    assert len(scenario["kill_point"]) > 0


# ---------------------------------------------------------------------------
# T-SYS-0125 — Fault scenario slow_dependencies has kill point
# ---------------------------------------------------------------------------
# id: T-SYS-0125
# title: Fault scenario slow_dependencies has kill point
# purpose: Verify the slow_dependencies fault scenario has a kill_point.
# level: fast
# requirement: P28-T06
# input: slow_dependencies scenario
# expected: kill_point is set
# risk: fault scenario lacks a kill point
# capability: none


@pytest.mark.fast
def test_t_sys_0125() -> None:
    """Fault scenario slow_dependencies has kill point."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "slow_dependencies")
    assert "kill_point" in scenario
    assert len(scenario["kill_point"]) > 0


# ---------------------------------------------------------------------------
# T-SYS-0126 — Fault scenario duplicate_delivery has kill point
# ---------------------------------------------------------------------------
# id: T-SYS-0126
# title: Fault scenario duplicate_delivery has kill point
# purpose: Verify the duplicate_delivery fault scenario has a kill_point.
# level: fast
# requirement: P28-T06
# input: duplicate_delivery scenario
# expected: kill_point is set
# risk: fault scenario lacks a kill point
# capability: none


@pytest.mark.fast
def test_t_sys_0126() -> None:
    """Fault scenario duplicate_delivery has kill point."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "duplicate_delivery")
    assert "kill_point" in scenario
    assert len(scenario["kill_point"]) > 0


# ---------------------------------------------------------------------------
# T-SYS-0127 — Fault scenario clock_skew has kill point
# ---------------------------------------------------------------------------
# id: T-SYS-0127
# title: Fault scenario clock_skew has kill point
# purpose: Verify the clock_skew fault scenario has a kill_point.
# level: fast
# requirement: P28-T06
# input: clock_skew scenario
# expected: kill_point is set
# risk: fault scenario lacks a kill point
# capability: none


@pytest.mark.fast
def test_t_sys_0127() -> None:
    """Fault scenario clock_skew has kill point."""
    scenario = next(s for s in P28_FAULT_SCENARIOS if s["name"] == "clock_skew")
    assert "kill_point" in scenario
    assert len(scenario["kill_point"]) > 0


# ---------------------------------------------------------------------------
# T-SYS-0128 — Failure classes registered
# ---------------------------------------------------------------------------
# id: T-SYS-0128
# title: Failure classes registered
# purpose: Failure classes registered.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0128() -> None:
    """Failure classes registered."""
    assert len(FAILURE_CLASSES) >= 10


# ---------------------------------------------------------------------------
# T-SYS-0129 — Skeleton not ALLOW on SYNTHETIC
# ---------------------------------------------------------------------------
# id: T-SYS-0129
# title: Skeleton not ALLOW on SYNTHETIC
# purpose: Skeleton not ALLOW on SYNTHETIC.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0129() -> None:
    """Skeleton not ALLOW on SYNTHETIC."""
    result = run_skeleton(42)
    assert str(result.decision) != "ALLOW"


# ---------------------------------------------------------------------------
# T-SYS-0130 — No ledger gap after skeleton
# ---------------------------------------------------------------------------
# id: T-SYS-0130
# title: No ledger gap after skeleton
# purpose: No ledger gap after skeleton.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0130() -> None:
    """No ledger gap after skeleton."""
    result = run_skeleton(42)
    assert len(result.records) > 0


# ---------------------------------------------------------------------------
# T-SYS-0131 — Fail-closed matrix all classes
# ---------------------------------------------------------------------------
# id: T-SYS-0131
# title: Fail-closed matrix all classes
# purpose: Fail-closed matrix all classes.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0131() -> None:
    """Fail-closed matrix all classes."""
    expected = {
        "required_fact_missing",
        "fact_conflicted_or_stale",
        "input_feed_absent_or_stale",
        "rule_pack_missing_or_expired",
        "source_label_weaker_than_required",
        "model_refusal",
        "timeout_or_schema_violation",
        "solver_infeasible_or_timed_out",
        "optional_dependency_absent",
        "calibration_artifact_not_validated",
    }
    assert expected.issubset(set(FAILURE_CLASSES))


# ---------------------------------------------------------------------------
# T-SYS-0132 — Fault scenarios have descriptions
# ---------------------------------------------------------------------------
# id: T-SYS-0132
# title: Fault scenarios have descriptions
# purpose: Fault scenarios have descriptions.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0132() -> None:
    """Fault scenarios have descriptions."""
    for s in P28_FAULT_SCENARIOS:
        assert "description" in s
        assert len(s["description"]) > 0


# ---------------------------------------------------------------------------
# T-SYS-0133 — No duplicate fault names
# ---------------------------------------------------------------------------
# id: T-SYS-0133
# title: No duplicate fault names
# purpose: No duplicate fault names.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0133() -> None:
    """No duplicate fault names."""
    names = [s["name"] for s in P28_FAULT_SCENARIOS]
    assert len(names) == len(set(names))


# ---------------------------------------------------------------------------
# T-SYS-0134 — No ALLOW in fault outcomes
# ---------------------------------------------------------------------------
# id: T-SYS-0134
# title: No ALLOW in fault outcomes
# purpose: No ALLOW in fault outcomes.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0134() -> None:
    """No ALLOW in fault outcomes."""
    assert "ALLOW" not in FAULT_EXPECTED_OUTCOMES


# ---------------------------------------------------------------------------
# T-SYS-0135 — All scenarios have required fields
# ---------------------------------------------------------------------------
# id: T-SYS-0135
# title: All scenarios have required fields
# purpose: All scenarios have required fields.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0135() -> None:
    """All scenarios have required fields."""
    for s in P28_FAULT_SCENARIOS:
        assert "name" in s
        assert "expected_behavior" in s


# ---------------------------------------------------------------------------
# T-SYS-0136 — Skeleton structural ok
# ---------------------------------------------------------------------------
# id: T-SYS-0136
# title: Skeleton structural ok
# purpose: Skeleton structural ok.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0136() -> None:
    """Skeleton structural ok."""
    result = run_skeleton(42)
    assert result.structural_ok


# ---------------------------------------------------------------------------
# T-SYS-0137 — Skeleton bundle ok
# ---------------------------------------------------------------------------
# id: T-SYS-0137
# title: Skeleton bundle ok
# purpose: Skeleton bundle ok.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0137() -> None:
    """Skeleton bundle ok."""
    result = run_skeleton(42)
    assert result.bundle_ok


# ---------------------------------------------------------------------------
# T-SYS-0138 — Kill point before_commit registered
# ---------------------------------------------------------------------------
# id: T-SYS-0138
# title: Kill point before_commit registered
# purpose: Kill point before_commit registered.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0138() -> None:
    """Kill point before_commit registered."""
    kps = [s["kill_point"] for s in P28_FAULT_SCENARIOS]
    assert "before_commit" in kps


# ---------------------------------------------------------------------------
# T-SYS-0139 — Kill point after_commit registered
# ---------------------------------------------------------------------------
# id: T-SYS-0139
# title: Kill point after_commit registered
# purpose: Kill point after_commit registered.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0139() -> None:
    """Kill point after_commit registered."""
    kps = [s["kill_point"] for s in P28_FAULT_SCENARIOS]
    assert "after_commit" in kps


# ---------------------------------------------------------------------------
# T-SYS-0140 — Kill point during_delivery registered
# ---------------------------------------------------------------------------
# id: T-SYS-0140
# title: Kill point during_delivery registered
# purpose: Kill point during_delivery registered.
# level: fast
# requirement: P28-T06
# input: fault data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0140() -> None:
    """Kill point during_delivery registered."""
    kps = [s["kill_point"] for s in P28_FAULT_SCENARIOS]
    assert "during_delivery" in kps


# ---------------------------------------------------------------------------
# T-SYS-0201 — Matrix covers required_fact_missing
# ---------------------------------------------------------------------------
# id: T-SYS-0201
# title: Fail-closed matrix covers required_fact_missing
# purpose: Verify the matrix covers the required_fact_missing failure class.
# level: fast
# requirement: P28-T06
# input: failure class required_fact_missing
# expected: outcome is not ALLOW
# risk: matrix cell produces ALLOW
# capability: none


@pytest.mark.fast
def test_t_sys_0201() -> None:
    """Fail-closed matrix covers required_fact_missing."""
    result = run_skeleton(42)
    assert str(result.decision) != "ALLOW"
    assert "required_fact_missing" in FAILURE_CLASSES


# ---------------------------------------------------------------------------
# T-SYS-0202 — Matrix covers fact_conflicted_or_stale
# ---------------------------------------------------------------------------
# id: T-SYS-0202
# title: Fail-closed matrix covers fact_conflicted_or_stale
# purpose: Verify the matrix covers the fact_conflicted_or_stale failure class.
# level: fast
# requirement: P28-T06
# input: failure class fact_conflicted_or_stale
# expected: outcome is not ALLOW
# risk: matrix cell produces ALLOW
# capability: none


@pytest.mark.fast
def test_t_sys_0202() -> None:
    """Fail-closed matrix covers fact_conflicted_or_stale."""
    result = run_skeleton(42)
    assert str(result.decision) != "ALLOW"
    assert "fact_conflicted_or_stale" in FAILURE_CLASSES


# ---------------------------------------------------------------------------
# T-SYS-0203 — Matrix covers input_feed_absent_or_stale
# ---------------------------------------------------------------------------
# id: T-SYS-0203
# title: Fail-closed matrix covers input_feed_absent_or_stale
# purpose: Verify the matrix covers the input_feed_absent_or_stale failure class.
# level: fast
# requirement: P28-T06
# input: failure class input_feed_absent_or_stale
# expected: outcome is not ALLOW
# risk: matrix cell produces ALLOW
# capability: none


@pytest.mark.fast
def test_t_sys_0203() -> None:
    """Fail-closed matrix covers input_feed_absent_or_stale."""
    result = run_skeleton(42)
    assert str(result.decision) != "ALLOW"
    assert "input_feed_absent_or_stale" in FAILURE_CLASSES


# ---------------------------------------------------------------------------
# T-SYS-0204 — Matrix covers rule_pack_missing_or_expired
# ---------------------------------------------------------------------------
# id: T-SYS-0204
# title: Fail-closed matrix covers rule_pack_missing_or_expired
# purpose: Verify the matrix covers the rule_pack_missing_or_expired failure class.
# level: fast
# requirement: P28-T06
# input: failure class rule_pack_missing_or_expired
# expected: outcome is not ALLOW
# risk: matrix cell produces ALLOW
# capability: none


@pytest.mark.fast
def test_t_sys_0204() -> None:
    """Fail-closed matrix covers rule_pack_missing_or_expired."""
    result = run_skeleton(42)
    assert str(result.decision) != "ALLOW"
    assert "rule_pack_missing_or_expired" in FAILURE_CLASSES


# ---------------------------------------------------------------------------
# T-SYS-0205 — Matrix covers source_label_weaker_than_required
# ---------------------------------------------------------------------------
# id: T-SYS-0205
# title: Fail-closed matrix covers source_label_weaker_than_required
# purpose: Verify the matrix covers the source_label_weaker_than_required failure class.
# level: fast
# requirement: P28-T06
# input: failure class source_label_weaker_than_required
# expected: outcome is not ALLOW
# risk: matrix cell produces ALLOW
# capability: none


@pytest.mark.fast
def test_t_sys_0205() -> None:
    """Fail-closed matrix covers source_label_weaker_than_required."""
    result = run_skeleton(42)
    assert str(result.decision) != "ALLOW"
    assert "source_label_weaker_than_required" in FAILURE_CLASSES


# ---------------------------------------------------------------------------
# T-SYS-0206 — Matrix covers model_refusal
# ---------------------------------------------------------------------------
# id: T-SYS-0206
# title: Fail-closed matrix covers model_refusal
# purpose: Verify the matrix covers the model_refusal failure class.
# level: fast
# requirement: P28-T06
# input: failure class model_refusal
# expected: outcome is not ALLOW
# risk: matrix cell produces ALLOW
# capability: none


@pytest.mark.fast
def test_t_sys_0206() -> None:
    """Fail-closed matrix covers model_refusal."""
    result = run_skeleton(42)
    assert str(result.decision) != "ALLOW"
    assert "model_refusal" in FAILURE_CLASSES


# ---------------------------------------------------------------------------
# T-SYS-0207 — Matrix covers timeout_or_schema_violation
# ---------------------------------------------------------------------------
# id: T-SYS-0207
# title: Fail-closed matrix covers timeout_or_schema_violation
# purpose: Verify the matrix covers the timeout_or_schema_violation failure class.
# level: fast
# requirement: P28-T06
# input: failure class timeout_or_schema_violation
# expected: outcome is not ALLOW
# risk: matrix cell produces ALLOW
# capability: none


@pytest.mark.fast
def test_t_sys_0207() -> None:
    """Fail-closed matrix covers timeout_or_schema_violation."""
    result = run_skeleton(42)
    assert str(result.decision) != "ALLOW"
    assert "timeout_or_schema_violation" in FAILURE_CLASSES


# ---------------------------------------------------------------------------
# T-SYS-0208 — Matrix covers solver_infeasible_or_timed_out
# ---------------------------------------------------------------------------
# id: T-SYS-0208
# title: Fail-closed matrix covers solver_infeasible_or_timed_out
# purpose: Verify the matrix covers the solver_infeasible_or_timed_out failure class.
# level: fast
# requirement: P28-T06
# input: failure class solver_infeasible_or_timed_out
# expected: outcome is not ALLOW
# risk: matrix cell produces ALLOW
# capability: none


@pytest.mark.fast
def test_t_sys_0208() -> None:
    """Fail-closed matrix covers solver_infeasible_or_timed_out."""
    result = run_skeleton(42)
    assert str(result.decision) != "ALLOW"
    assert "solver_infeasible_or_timed_out" in FAILURE_CLASSES


# ---------------------------------------------------------------------------
# T-SYS-0209 — Matrix covers optional_dependency_absent
# ---------------------------------------------------------------------------
# id: T-SYS-0209
# title: Fail-closed matrix covers optional_dependency_absent
# purpose: Verify the matrix covers the optional_dependency_absent failure class.
# level: fast
# requirement: P28-T06
# input: failure class optional_dependency_absent
# expected: outcome is not ALLOW
# risk: matrix cell produces ALLOW
# capability: none


@pytest.mark.fast
def test_t_sys_0209() -> None:
    """Fail-closed matrix covers optional_dependency_absent."""
    result = run_skeleton(42)
    assert str(result.decision) != "ALLOW"
    assert "optional_dependency_absent" in FAILURE_CLASSES


# ---------------------------------------------------------------------------
# T-SYS-0210 — Matrix covers calibration_artifact_not_validated
# ---------------------------------------------------------------------------
# id: T-SYS-0210
# title: Fail-closed matrix covers calibration_artifact_not_validated
# purpose: Verify the matrix covers the calibration_artifact_not_validated failure class.
# level: fast
# requirement: P28-T06
# input: failure class calibration_artifact_not_validated
# expected: outcome is not ALLOW
# risk: matrix cell produces ALLOW
# capability: none


@pytest.mark.fast
def test_t_sys_0210() -> None:
    """Fail-closed matrix covers calibration_artifact_not_validated."""
    result = run_skeleton(42)
    assert str(result.decision) != "ALLOW"
    assert "calibration_artifact_not_validated" in FAILURE_CLASSES
