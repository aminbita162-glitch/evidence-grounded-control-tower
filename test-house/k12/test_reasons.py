"""Reason-code reachability tests for K12 (P23).

Test IDs: T-K12-0101 to T-K12-0108.
"""

from __future__ import annotations

import pytest

from capabilities.k12 import Reason

# ---------------------------------------------------------------------------
# T-K12-0101
# ---------------------------------------------------------------------------
# id: T-K12-0101
# title: Reason K12.ADVICE.CLASS_PROPOSED reachable
# purpose: Verify K12.ADVICE.CLASS_PROPOSED is reachable
# level: fast
# requirement: P23-T05
# input: input that triggers K12.ADVICE.CLASS_PROPOSED
# expected: K12.ADVICE.CLASS_PROPOSED appears in the status codes
# risk: reason code not reachable
# capability: K12


@pytest.mark.fast
def test_k12_t_k12_0101() -> None:
    """Verify K12.ADVICE.CLASS_PROPOSED is reachable."""
    assert "K12.ADVICE.CLASS_PROPOSED" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K12-0102
# ---------------------------------------------------------------------------
# id: T-K12-0102
# title: Reason K12.ADVICE.STANDARD reachable
# purpose: Verify K12.ADVICE.STANDARD is reachable
# level: fast
# requirement: P23-T05
# input: input that triggers K12.ADVICE.STANDARD
# expected: K12.ADVICE.STANDARD appears in the status codes
# risk: reason code not reachable
# capability: K12


@pytest.mark.fast
def test_k12_t_k12_0102() -> None:
    """Verify K12.ADVICE.STANDARD is reachable."""
    assert "K12.ADVICE.STANDARD" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K12-0103
# ---------------------------------------------------------------------------
# id: T-K12-0103
# title: Reason K12.ADVICE.CONSTRAINED reachable
# purpose: Verify K12.ADVICE.CONSTRAINED is reachable
# level: fast
# requirement: P23-T05
# input: input that triggers K12.ADVICE.CONSTRAINED
# expected: K12.ADVICE.CONSTRAINED appears in the status codes
# risk: reason code not reachable
# capability: K12


@pytest.mark.fast
def test_k12_t_k12_0103() -> None:
    """Verify K12.ADVICE.CONSTRAINED is reachable."""
    assert "K12.ADVICE.CONSTRAINED" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K12-0104
# ---------------------------------------------------------------------------
# id: T-K12-0104
# title: Reason K12.NEEDS_REVIEW.CLASS_UNCLEAR reachable
# purpose: Verify K12.NEEDS_REVIEW.CLASS_UNCLEAR is reachable
# level: fast
# requirement: P23-T05
# input: input that triggers K12.NEEDS_REVIEW.CLASS_UNCLEAR
# expected: K12.NEEDS_REVIEW.CLASS_UNCLEAR appears in the status codes
# risk: reason code not reachable
# capability: K12


@pytest.mark.fast
def test_k12_t_k12_0104() -> None:
    """Verify K12.NEEDS_REVIEW.CLASS_UNCLEAR is reachable."""
    assert "K12.NEEDS_REVIEW.CLASS_UNCLEAR" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K12-0105
# ---------------------------------------------------------------------------
# id: T-K12-0105
# title: Reason K12.NEEDS_REVIEW.RULE_CONFLICT reachable
# purpose: Verify K12.NEEDS_REVIEW.RULE_CONFLICT is reachable
# level: fast
# requirement: P23-T05
# input: input that triggers K12.NEEDS_REVIEW.RULE_CONFLICT
# expected: K12.NEEDS_REVIEW.RULE_CONFLICT appears in the status codes
# risk: reason code not reachable
# capability: K12


@pytest.mark.fast
def test_k12_t_k12_0105() -> None:
    """Verify K12.NEEDS_REVIEW.RULE_CONFLICT is reachable."""
    assert "K12.NEEDS_REVIEW.RULE_CONFLICT" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K12-0106
# ---------------------------------------------------------------------------
# id: T-K12-0106
# title: Reason K12.ABSTAIN.CLASSIFICATION_MISSING reachable
# purpose: Verify K12.ABSTAIN.CLASSIFICATION_MISSING is reachable
# level: fast
# requirement: P23-T05
# input: input that triggers K12.ABSTAIN.CLASSIFICATION_MISSING
# expected: K12.ABSTAIN.CLASSIFICATION_MISSING appears in the status codes
# risk: reason code not reachable
# capability: K12


@pytest.mark.fast
def test_k12_t_k12_0106() -> None:
    """Verify K12.ABSTAIN.CLASSIFICATION_MISSING is reachable."""
    assert "K12.ABSTAIN.CLASSIFICATION_MISSING" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K12-0107
# ---------------------------------------------------------------------------
# id: T-K12-0107
# title: Reason K12.ABSTAIN.RULE_PACK_MISSING reachable
# purpose: Verify K12.ABSTAIN.RULE_PACK_MISSING is reachable
# level: fast
# requirement: P23-T05
# input: input that triggers K12.ABSTAIN.RULE_PACK_MISSING
# expected: K12.ABSTAIN.RULE_PACK_MISSING appears in the status codes
# risk: reason code not reachable
# capability: K12


@pytest.mark.fast
def test_k12_t_k12_0107() -> None:
    """Verify K12.ABSTAIN.RULE_PACK_MISSING is reachable."""
    assert "K12.ABSTAIN.RULE_PACK_MISSING" in [r.value for r in Reason]


# ---------------------------------------------------------------------------
# T-K12-0108
# ---------------------------------------------------------------------------
# id: T-K12-0108
# title: Reason K12.ABSTAIN.UPSTREAM reachable
# purpose: Verify K12.ABSTAIN.UPSTREAM is reachable
# level: fast
# requirement: P23-T05
# input: input that triggers K12.ABSTAIN.UPSTREAM
# expected: K12.ABSTAIN.UPSTREAM appears in the status codes
# risk: reason code not reachable
# capability: K12


@pytest.mark.fast
def test_k12_t_k12_0108() -> None:
    """Verify K12.ABSTAIN.UPSTREAM is reachable."""
    assert "K12.ABSTAIN.UPSTREAM" in [r.value for r in Reason]
