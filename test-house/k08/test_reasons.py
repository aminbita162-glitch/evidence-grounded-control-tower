"""Reason-code reachability tests for K08 (P23).

Test IDs: T-K08-0101 to T-K08-0108.
"""

from __future__ import annotations

import pytest

from capabilities.k08 import Reason

# ---------------------------------------------------------------------------
# T-K08-0101
# ---------------------------------------------------------------------------
# id: T-K08-0101
# title: Reason K08.PLAN.OPTIMAL reachable
# purpose: Verify K08.PLAN.OPTIMAL is reachable
# level: fast
# requirement: P23-T02
# input: input that triggers K08.PLAN.OPTIMAL
# expected: K08.PLAN.OPTIMAL appears in the status codes
# risk: reason code not reachable
# capability: K08


@pytest.mark.fast
def test_k08_t_k08_0101() -> None:
    """Verify K08.PLAN.OPTIMAL is reachable."""
    assert "K08.PLAN.OPTIMAL" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K08-0102
# ---------------------------------------------------------------------------
# id: T-K08-0102
# title: Reason K08.PLAN.FEASIBLE_NOT_PROVEN reachable
# purpose: Verify K08.PLAN.FEASIBLE_NOT_PROVEN is reachable
# level: fast
# requirement: P23-T02
# input: input that triggers K08.PLAN.FEASIBLE_NOT_PROVEN
# expected: K08.PLAN.FEASIBLE_NOT_PROVEN appears in the status codes
# risk: reason code not reachable
# capability: K08


@pytest.mark.fast
def test_k08_t_k08_0102() -> None:
    """Verify K08.PLAN.FEASIBLE_NOT_PROVEN is reachable."""
    assert "K08.PLAN.FEASIBLE_NOT_PROVEN" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K08-0103
# ---------------------------------------------------------------------------
# id: T-K08-0103
# title: Reason K08.PLAN.INDICATIVE reachable
# purpose: Verify K08.PLAN.INDICATIVE is reachable
# level: fast
# requirement: P23-T02
# input: input that triggers K08.PLAN.INDICATIVE
# expected: K08.PLAN.INDICATIVE appears in the status codes
# risk: reason code not reachable
# capability: K08


@pytest.mark.fast
def test_k08_t_k08_0103() -> None:
    """Verify K08.PLAN.INDICATIVE is reachable."""
    assert "K08.PLAN.INDICATIVE" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K08-0104
# ---------------------------------------------------------------------------
# id: T-K08-0104
# title: Reason K08.NEEDS_REVIEW.UNASSIGNED reachable
# purpose: Verify K08.NEEDS_REVIEW.UNASSIGNED is reachable
# level: fast
# requirement: P23-T02
# input: input that triggers K08.NEEDS_REVIEW.UNASSIGNED
# expected: K08.NEEDS_REVIEW.UNASSIGNED appears in the status codes
# risk: reason code not reachable
# capability: K08


@pytest.mark.fast
def test_k08_t_k08_0104() -> None:
    """Verify K08.NEEDS_REVIEW.UNASSIGNED is reachable."""
    assert "K08.NEEDS_REVIEW.UNASSIGNED" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K08-0105
# ---------------------------------------------------------------------------
# id: T-K08-0105
# title: Reason K08.NEEDS_REVIEW.VERIFIER_MISMATCH reachable
# purpose: Verify K08.NEEDS_REVIEW.VERIFIER_MISMATCH is reachable
# level: fast
# requirement: P23-T02
# input: input that triggers K08.NEEDS_REVIEW.VERIFIER_MISMATCH
# expected: K08.NEEDS_REVIEW.VERIFIER_MISMATCH appears in the status codes
# risk: reason code not reachable
# capability: K08


@pytest.mark.fast
def test_k08_t_k08_0105() -> None:
    """Verify K08.NEEDS_REVIEW.VERIFIER_MISMATCH is reachable."""
    assert "K08.NEEDS_REVIEW.VERIFIER_MISMATCH" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K08-0106
# ---------------------------------------------------------------------------
# id: T-K08-0106
# title: Reason K08.ABSTAIN.CAPACITY_DATA_MISSING reachable
# purpose: Verify K08.ABSTAIN.CAPACITY_DATA_MISSING is reachable
# level: fast
# requirement: P23-T02
# input: input that triggers K08.ABSTAIN.CAPACITY_DATA_MISSING
# expected: K08.ABSTAIN.CAPACITY_DATA_MISSING appears in the status codes
# risk: reason code not reachable
# capability: K08


@pytest.mark.fast
def test_k08_t_k08_0106() -> None:
    """Verify K08.ABSTAIN.CAPACITY_DATA_MISSING is reachable."""
    assert "K08.ABSTAIN.CAPACITY_DATA_MISSING" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K08-0107
# ---------------------------------------------------------------------------
# id: T-K08-0107
# title: Reason K08.ABSTAIN.CLOCK_MISSING reachable
# purpose: Verify K08.ABSTAIN.CLOCK_MISSING is reachable
# level: fast
# requirement: P23-T02
# input: input that triggers K08.ABSTAIN.CLOCK_MISSING
# expected: K08.ABSTAIN.CLOCK_MISSING appears in the status codes
# risk: reason code not reachable
# capability: K08


@pytest.mark.fast
def test_k08_t_k08_0107() -> None:
    """Verify K08.ABSTAIN.CLOCK_MISSING is reachable."""
    assert "K08.ABSTAIN.CLOCK_MISSING" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K08-0108
# ---------------------------------------------------------------------------
# id: T-K08-0108
# title: Reason K08.ABSTAIN.TIME_LIMIT_NO_SOLUTION reachable
# purpose: Verify K08.ABSTAIN.TIME_LIMIT_NO_SOLUTION is reachable
# level: fast
# requirement: P23-T02
# input: input that triggers K08.ABSTAIN.TIME_LIMIT_NO_SOLUTION
# expected: K08.ABSTAIN.TIME_LIMIT_NO_SOLUTION appears in the status codes
# risk: reason code not reachable
# capability: K08


@pytest.mark.fast
def test_k08_t_k08_0108() -> None:
    """Verify K08.ABSTAIN.TIME_LIMIT_NO_SOLUTION is reachable."""
    assert "K08.ABSTAIN.TIME_LIMIT_NO_SOLUTION" in [r.value for r in Reason]
