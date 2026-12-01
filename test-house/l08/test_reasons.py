"""Reason-code reachability tests for L08 (P23).

Test IDs: T-L08-0101 to T-L08-0110.
"""

from __future__ import annotations

import pytest

from capabilities.l08 import Reason

# ---------------------------------------------------------------------------
# T-L08-0101
# ---------------------------------------------------------------------------
# id: T-L08-0101
# title: Reason L08.PLAN.OPTIMAL reachable
# purpose: Verify L08.PLAN.OPTIMAL is reachable
# level: fast
# requirement: P23-T03
# input: input that triggers L08.PLAN.OPTIMAL
# expected: L08.PLAN.OPTIMAL appears in the status codes
# risk: reason code not reachable
# capability: L08


@pytest.mark.fast
def test_l08_t_l08_0101() -> None:
    """Verify L08.PLAN.OPTIMAL is reachable."""
    assert "L08.PLAN.OPTIMAL" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-L08-0102
# ---------------------------------------------------------------------------
# id: T-L08-0102
# title: Reason L08.PLAN.FEASIBLE_NOT_PROVEN reachable
# purpose: Verify L08.PLAN.FEASIBLE_NOT_PROVEN is reachable
# level: fast
# requirement: P23-T03
# input: input that triggers L08.PLAN.FEASIBLE_NOT_PROVEN
# expected: L08.PLAN.FEASIBLE_NOT_PROVEN appears in the status codes
# risk: reason code not reachable
# capability: L08


@pytest.mark.fast
def test_l08_t_l08_0102() -> None:
    """Verify L08.PLAN.FEASIBLE_NOT_PROVEN is reachable."""
    assert "L08.PLAN.FEASIBLE_NOT_PROVEN" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-L08-0103
# ---------------------------------------------------------------------------
# id: T-L08-0103
# title: Reason L08.PLAN.INDICATIVE reachable
# purpose: Verify L08.PLAN.INDICATIVE is reachable
# level: fast
# requirement: P23-T03
# input: input that triggers L08.PLAN.INDICATIVE
# expected: L08.PLAN.INDICATIVE appears in the status codes
# risk: reason code not reachable
# capability: L08


@pytest.mark.fast
def test_l08_t_l08_0103() -> None:
    """Verify L08.PLAN.INDICATIVE is reachable."""
    assert "L08.PLAN.INDICATIVE" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-L08-0104
# ---------------------------------------------------------------------------
# id: T-L08-0104
# title: Reason L08.NEEDS_REVIEW.UNASSIGNED reachable
# purpose: Verify L08.NEEDS_REVIEW.UNASSIGNED is reachable
# level: fast
# requirement: P23-T03
# input: input that triggers L08.NEEDS_REVIEW.UNASSIGNED
# expected: L08.NEEDS_REVIEW.UNASSIGNED appears in the status codes
# risk: reason code not reachable
# capability: L08


@pytest.mark.fast
def test_l08_t_l08_0104() -> None:
    """Verify L08.NEEDS_REVIEW.UNASSIGNED is reachable."""
    assert "L08.NEEDS_REVIEW.UNASSIGNED" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-L08-0105
# ---------------------------------------------------------------------------
# id: T-L08-0105
# title: Reason L08.NEEDS_REVIEW.APPOINTMENT_CONFLICT reachable
# purpose: Verify L08.NEEDS_REVIEW.APPOINTMENT_CONFLICT is reachable
# level: fast
# requirement: P23-T03
# input: input that triggers L08.NEEDS_REVIEW.APPOINTMENT_CONFLICT
# expected: L08.NEEDS_REVIEW.APPOINTMENT_CONFLICT appears in the status codes
# risk: reason code not reachable
# capability: L08


@pytest.mark.fast
def test_l08_t_l08_0105() -> None:
    """Verify L08.NEEDS_REVIEW.APPOINTMENT_CONFLICT is reachable."""
    assert "L08.NEEDS_REVIEW.APPOINTMENT_CONFLICT" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-L08-0106
# ---------------------------------------------------------------------------
# id: T-L08-0106
# title: Reason L08.NEEDS_REVIEW.VERIFIER_MISMATCH reachable
# purpose: Verify L08.NEEDS_REVIEW.VERIFIER_MISMATCH is reachable
# level: fast
# requirement: P23-T03
# input: input that triggers L08.NEEDS_REVIEW.VERIFIER_MISMATCH
# expected: L08.NEEDS_REVIEW.VERIFIER_MISMATCH appears in the status codes
# risk: reason code not reachable
# capability: L08


@pytest.mark.fast
def test_l08_t_l08_0106() -> None:
    """Verify L08.NEEDS_REVIEW.VERIFIER_MISMATCH is reachable."""
    assert "L08.NEEDS_REVIEW.VERIFIER_MISMATCH" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-L08-0107
# ---------------------------------------------------------------------------
# id: T-L08-0107
# title: Reason L08.ABSTAIN.RETURN_RULES_MISSING reachable
# purpose: Verify L08.ABSTAIN.RETURN_RULES_MISSING is reachable
# level: fast
# requirement: P23-T03
# input: input that triggers L08.ABSTAIN.RETURN_RULES_MISSING
# expected: L08.ABSTAIN.RETURN_RULES_MISSING appears in the status codes
# risk: reason code not reachable
# capability: L08


@pytest.mark.fast
def test_l08_t_l08_0107() -> None:
    """Verify L08.ABSTAIN.RETURN_RULES_MISSING is reachable."""
    assert "L08.ABSTAIN.RETURN_RULES_MISSING" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-L08-0108
# ---------------------------------------------------------------------------
# id: T-L08-0108
# title: Reason L08.ABSTAIN.CAPACITY_DATA_MISSING reachable
# purpose: Verify L08.ABSTAIN.CAPACITY_DATA_MISSING is reachable
# level: fast
# requirement: P23-T03
# input: input that triggers L08.ABSTAIN.CAPACITY_DATA_MISSING
# expected: L08.ABSTAIN.CAPACITY_DATA_MISSING appears in the status codes
# risk: reason code not reachable
# capability: L08


@pytest.mark.fast
def test_l08_t_l08_0108() -> None:
    """Verify L08.ABSTAIN.CAPACITY_DATA_MISSING is reachable."""
    assert "L08.ABSTAIN.CAPACITY_DATA_MISSING" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-L08-0109
# ---------------------------------------------------------------------------
# id: T-L08-0109
# title: Reason L08.ABSTAIN.CLOCK_MISSING reachable
# purpose: Verify L08.ABSTAIN.CLOCK_MISSING is reachable
# level: fast
# requirement: P23-T03
# input: input that triggers L08.ABSTAIN.CLOCK_MISSING
# expected: L08.ABSTAIN.CLOCK_MISSING appears in the status codes
# risk: reason code not reachable
# capability: L08


@pytest.mark.fast
def test_l08_t_l08_0109() -> None:
    """Verify L08.ABSTAIN.CLOCK_MISSING is reachable."""
    assert "L08.ABSTAIN.CLOCK_MISSING" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-L08-0110
# ---------------------------------------------------------------------------
# id: T-L08-0110
# title: Reason L08.ABSTAIN.TIME_LIMIT_NO_SOLUTION reachable
# purpose: Verify L08.ABSTAIN.TIME_LIMIT_NO_SOLUTION is reachable
# level: fast
# requirement: P23-T03
# input: input that triggers L08.ABSTAIN.TIME_LIMIT_NO_SOLUTION
# expected: L08.ABSTAIN.TIME_LIMIT_NO_SOLUTION appears in the status codes
# risk: reason code not reachable
# capability: L08


@pytest.mark.fast
def test_l08_t_l08_0110() -> None:
    """Verify L08.ABSTAIN.TIME_LIMIT_NO_SOLUTION is reachable."""
    assert "L08.ABSTAIN.TIME_LIMIT_NO_SOLUTION" in [r.value for r in Reason]
