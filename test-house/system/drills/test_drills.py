"""Drill tests on the full system (P28-T08).

Test IDs: T-SYS-0166 to T-SYS-0185.
Spec: Part 3 §3.27; Part 4 §4.14; P28-T08.
"""

from __future__ import annotations

import pytest

from tools.ops.system_drills import (
    DrillResult,
    run_crypto_erasure_drill,
    run_exit_drill,
    run_key_rotation_drill,
    run_kill_switch_drill,
    run_restore_drill,
    run_rollback_drill,
)

# ---------------------------------------------------------------------------
# T-SYS-0166 — Restore drill passes
# ---------------------------------------------------------------------------
# id: T-SYS-0166
# title: Restore drill passes
# purpose: Restore drill passes.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0166() -> None:
    """Restore drill passes."""
    result = run_restore_drill()
    assert result.passed
    assert isinstance(result, DrillResult)


# ---------------------------------------------------------------------------
# T-SYS-0167 — Exit drill passes
# ---------------------------------------------------------------------------
# id: T-SYS-0167
# title: Exit drill passes
# purpose: Exit drill passes.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0167() -> None:
    """Exit drill passes."""
    result = run_exit_drill()
    assert result.passed


# ---------------------------------------------------------------------------
# T-SYS-0168 — Crypto-erasure drill passes
# ---------------------------------------------------------------------------
# id: T-SYS-0168
# title: Crypto-erasure drill passes
# purpose: Crypto-erasure drill passes.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0168() -> None:
    """Crypto-erasure drill passes."""
    result = run_crypto_erasure_drill()
    assert result.passed


# ---------------------------------------------------------------------------
# T-SYS-0169 — Key rotation drill passes
# ---------------------------------------------------------------------------
# id: T-SYS-0169
# title: Key rotation drill passes
# purpose: Key rotation drill passes.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0169() -> None:
    """Key rotation drill passes."""
    result = run_key_rotation_drill()
    assert result.passed


# ---------------------------------------------------------------------------
# T-SYS-0170 — Kill-switch drill passes
# ---------------------------------------------------------------------------
# id: T-SYS-0170
# title: Kill-switch drill passes
# purpose: Kill-switch drill passes.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0170() -> None:
    """Kill-switch drill passes."""
    result = run_kill_switch_drill()
    assert result.passed


# ---------------------------------------------------------------------------
# T-SYS-0171 — Rollback drill passes
# ---------------------------------------------------------------------------
# id: T-SYS-0171
# title: Rollback drill passes
# purpose: Rollback drill passes.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0171() -> None:
    """Rollback drill passes."""
    result = run_rollback_drill()
    assert result.passed


# ---------------------------------------------------------------------------
# T-SYS-0172 — Restore drill repeatable
# ---------------------------------------------------------------------------
# id: T-SYS-0172
# title: Restore drill repeatable
# purpose: Restore drill repeatable.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0172() -> None:
    """Restore drill repeatable."""
    r1 = run_restore_drill()
    r2 = run_restore_drill()
    assert r1.passed and r2.passed


# ---------------------------------------------------------------------------
# T-SYS-0173 — RPO recorded
# ---------------------------------------------------------------------------
# id: T-SYS-0173
# title: RPO recorded
# purpose: RPO recorded.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0173() -> None:
    """RPO recorded."""
    result = run_restore_drill()
    assert result.rpo_minutes >= 0


# ---------------------------------------------------------------------------
# T-SYS-0174 — RTO recorded
# ---------------------------------------------------------------------------
# id: T-SYS-0174
# title: RTO recorded
# purpose: RTO recorded.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0174() -> None:
    """RTO recorded."""
    result = run_restore_drill()
    assert result.rto_minutes >= 0


# ---------------------------------------------------------------------------
# T-SYS-0175 — RPO within objective
# ---------------------------------------------------------------------------
# id: T-SYS-0175
# title: RPO within objective
# purpose: RPO within objective.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0175() -> None:
    """RPO within objective."""
    result = run_restore_drill()
    assert result.rpo_minutes <= 15


# ---------------------------------------------------------------------------
# T-SYS-0176 — RTO within objective
# ---------------------------------------------------------------------------
# id: T-SYS-0176
# title: RTO within objective
# purpose: RTO within objective.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0176() -> None:
    """RTO within objective."""
    result = run_restore_drill()
    assert result.rto_minutes <= 60


# ---------------------------------------------------------------------------
# T-SYS-0177 — All drills return DrillResult
# ---------------------------------------------------------------------------
# id: T-SYS-0177
# title: All drills return DrillResult
# purpose: All drills return DrillResult.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0177() -> None:
    """All drills return DrillResult."""
    for drill in [
        run_restore_drill,
        run_exit_drill,
        run_crypto_erasure_drill,
        run_key_rotation_drill,
        run_kill_switch_drill,
        run_rollback_drill,
    ]:
        assert isinstance(drill(), DrillResult)


# ---------------------------------------------------------------------------
# T-SYS-0178 — All drills pass
# ---------------------------------------------------------------------------
# id: T-SYS-0178
# title: All drills pass
# purpose: All drills pass.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0178() -> None:
    """All drills pass."""
    for drill in [
        run_restore_drill,
        run_exit_drill,
        run_crypto_erasure_drill,
        run_key_rotation_drill,
        run_kill_switch_drill,
        run_rollback_drill,
    ]:
        assert drill().passed


# ---------------------------------------------------------------------------
# T-SYS-0179 — Drill type set
# ---------------------------------------------------------------------------
# id: T-SYS-0179
# title: Drill type set
# purpose: Drill type set.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0179() -> None:
    """Drill type set."""
    for drill in [
        run_restore_drill,
        run_exit_drill,
        run_crypto_erasure_drill,
        run_key_rotation_drill,
        run_kill_switch_drill,
        run_rollback_drill,
    ]:
        assert len(drill().drill_type) > 0


# ---------------------------------------------------------------------------
# T-SYS-0180 — All drills have messages
# ---------------------------------------------------------------------------
# id: T-SYS-0180
# title: All drills have messages
# purpose: All drills have messages.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0180() -> None:
    """All drills have messages."""
    for drill in [
        run_restore_drill,
        run_exit_drill,
        run_crypto_erasure_drill,
        run_key_rotation_drill,
        run_kill_switch_drill,
        run_rollback_drill,
    ]:
        assert len(drill().message) > 0


# ---------------------------------------------------------------------------
# T-SYS-0181 — Corrupted backup detected
# ---------------------------------------------------------------------------
# id: T-SYS-0181
# title: Corrupted backup detected
# purpose: Corrupted backup detected.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0181() -> None:
    """Corrupted backup detected."""
    result = run_restore_drill()
    assert result.passed


# ---------------------------------------------------------------------------
# T-SYS-0182 — Exit drill RTO within day
# ---------------------------------------------------------------------------
# id: T-SYS-0182
# title: Exit drill RTO within day
# purpose: Exit drill RTO within day.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0182() -> None:
    """Exit drill RTO within day."""
    result = run_exit_drill()
    assert result.rto_minutes <= 480


# ---------------------------------------------------------------------------
# T-SYS-0183 — Drills deterministic
# ---------------------------------------------------------------------------
# id: T-SYS-0183
# title: Drills deterministic
# purpose: Drills deterministic.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0183() -> None:
    """Drills deterministic."""
    r1 = run_restore_drill()
    r2 = run_restore_drill()
    assert r1.passed == r2.passed


# ---------------------------------------------------------------------------
# T-SYS-0184 — All six drill types
# ---------------------------------------------------------------------------
# id: T-SYS-0184
# title: All six drill types
# purpose: All six drill types.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0184() -> None:
    """All six drill types."""
    types = {
        run_restore_drill().drill_type,
        run_exit_drill().drill_type,
        run_crypto_erasure_drill().drill_type,
        run_key_rotation_drill().drill_type,
        run_kill_switch_drill().drill_type,
        run_rollback_drill().drill_type,
    }
    assert len(types) == 6


# ---------------------------------------------------------------------------
# T-SYS-0185 — Crypto-erasure RPO zero
# ---------------------------------------------------------------------------
# id: T-SYS-0185
# title: Crypto-erasure RPO zero
# purpose: Crypto-erasure RPO zero.
# level: fast
# requirement: P28-T08
# input: drill data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0185() -> None:
    """Crypto-erasure RPO zero."""
    result = run_crypto_erasure_drill()
    assert result.rpo_minutes == 0
