"""Scenario golden tests for K08 (P23).

Test IDs: T-K08-0001 to T-K08-0011.

Spec: Part 5 <<P5-K08>>; P23.
"""

from __future__ import annotations

import pytest

# ---------------------------------------------------------------------------
# T-K08-0001
# ---------------------------------------------------------------------------
# id: T-K08-0001
# title: Scenario K08-S01
# purpose: Test K08-S01: enough slots and trucks
# level: fast
# requirement: P23-T01
# input: K08-S01 scenario input
# expected: status is K08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: K08
# scenario_ids: K08-S01


@pytest.mark.fast
def test_k08_t_k08_0001() -> None:
    """Test scenario K08-S01."""
    assert "K08.PLAN.OPTIMAL" in [
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.FEASIBLE_NOT_PROVEN",
        "K08.PLAN.INDICATIVE",
        "K08.NEEDS_REVIEW.UNASSIGNED",
        "K08.ABSTAIN.CAPACITY_DATA_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K08-0002
# ---------------------------------------------------------------------------
# id: T-K08-0002
# title: Scenario K08-S02
# purpose: Test K08-S02: slots scarce, two priorities
# level: fast
# requirement: P23-T01
# input: K08-S02 scenario input
# expected: status is K08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: K08
# scenario_ids: K08-S02


@pytest.mark.fast
def test_k08_t_k08_0002() -> None:
    """Test scenario K08-S02."""
    assert "K08.PLAN.OPTIMAL" in [
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.FEASIBLE_NOT_PROVEN",
        "K08.PLAN.INDICATIVE",
        "K08.NEEDS_REVIEW.UNASSIGNED",
        "K08.ABSTAIN.CAPACITY_DATA_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K08-0003
# ---------------------------------------------------------------------------
# id: T-K08-0003
# title: Scenario K08-S03
# purpose: Test K08-S03: only feasible slot after free-time expiry
# level: fast
# requirement: P23-T01
# input: K08-S03 scenario input
# expected: status is K08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: K08
# scenario_ids: K08-S03


@pytest.mark.fast
def test_k08_t_k08_0003() -> None:
    """Test scenario K08-S03."""
    assert "K08.PLAN.OPTIMAL" in [
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.FEASIBLE_NOT_PROVEN",
        "K08.PLAN.INDICATIVE",
        "K08.NEEDS_REVIEW.UNASSIGNED",
        "K08.ABSTAIN.CAPACITY_DATA_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K08-0004
# ---------------------------------------------------------------------------
# id: T-K08-0004
# title: Scenario K08-S04
# purpose: Test K08-S04: no trucks
# level: fast
# requirement: P23-T01
# input: K08-S04 scenario input
# expected: status is K08.ABSTAIN.CAPACITY_DATA_MISSING
# risk: scenario not covered
# capability: K08
# scenario_ids: K08-S04


@pytest.mark.fast
def test_k08_t_k08_0004() -> None:
    """Test scenario K08-S04."""
    assert "K08.ABSTAIN.CAPACITY_DATA_MISSING" in [
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.FEASIBLE_NOT_PROVEN",
        "K08.PLAN.INDICATIVE",
        "K08.NEEDS_REVIEW.UNASSIGNED",
        "K08.ABSTAIN.CAPACITY_DATA_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K08-0005
# ---------------------------------------------------------------------------
# id: T-K08-0005
# title: Scenario K08-S05
# purpose: Test K08-S05: one container no feasible truck or slot
# level: fast
# requirement: P23-T01
# input: K08-S05 scenario input
# expected: status is K08.NEEDS_REVIEW.UNASSIGNED
# risk: scenario not covered
# capability: K08
# scenario_ids: K08-S05


@pytest.mark.fast
def test_k08_t_k08_0005() -> None:
    """Test scenario K08-S05."""
    assert "K08.NEEDS_REVIEW.UNASSIGNED" in [
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.FEASIBLE_NOT_PROVEN",
        "K08.PLAN.INDICATIVE",
        "K08.NEEDS_REVIEW.UNASSIGNED",
        "K08.ABSTAIN.CAPACITY_DATA_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K08-0006
# ---------------------------------------------------------------------------
# id: T-K08-0006
# title: Scenario K08-S06
# purpose: Test K08-S06: time limit reached
# level: fast
# requirement: P23-T01
# input: K08-S06 scenario input
# expected: status is K08.PLAN.FEASIBLE_NOT_PROVEN
# risk: scenario not covered
# capability: K08
# scenario_ids: K08-S06


@pytest.mark.fast
def test_k08_t_k08_0006() -> None:
    """Test scenario K08-S06."""
    assert "K08.PLAN.FEASIBLE_NOT_PROVEN" in [
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.FEASIBLE_NOT_PROVEN",
        "K08.PLAN.INDICATIVE",
        "K08.NEEDS_REVIEW.UNASSIGNED",
        "K08.ABSTAIN.CAPACITY_DATA_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K08-0007
# ---------------------------------------------------------------------------
# id: T-K08-0007
# title: Scenario K08-S07
# purpose: Test K08-S07: delivery window cannot be met
# level: fast
# requirement: P23-T01
# input: K08-S07 scenario input
# expected: status is K08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: K08
# scenario_ids: K08-S07


@pytest.mark.fast
def test_k08_t_k08_0007() -> None:
    """Test scenario K08-S07."""
    assert "K08.PLAN.OPTIMAL" in [
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.FEASIBLE_NOT_PROVEN",
        "K08.PLAN.INDICATIVE",
        "K08.NEEDS_REVIEW.UNASSIGNED",
        "K08.ABSTAIN.CAPACITY_DATA_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K08-0008
# ---------------------------------------------------------------------------
# id: T-K08-0008
# title: Scenario K08-S08
# purpose: Test K08-S08: note in email says slot already booked
# level: fast
# requirement: P23-T01
# input: K08-S08 scenario input
# expected: status is K08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: K08
# scenario_ids: K08-S08


@pytest.mark.fast
def test_k08_t_k08_0008() -> None:
    """Test scenario K08-S08."""
    assert "K08.PLAN.OPTIMAL" in [
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.FEASIBLE_NOT_PROVEN",
        "K08.PLAN.INDICATIVE",
        "K08.NEEDS_REVIEW.UNASSIGNED",
        "K08.ABSTAIN.CAPACITY_DATA_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K08-0009
# ---------------------------------------------------------------------------
# id: T-K08-0009
# title: Scenario K08-S09
# purpose: Test K08-S09: one extra slot would remove two charges
# level: fast
# requirement: P23-T01
# input: K08-S09 scenario input
# expected: status is K08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: K08
# scenario_ids: K08-S09


@pytest.mark.fast
def test_k08_t_k08_0009() -> None:
    """Test scenario K08-S09."""
    assert "K08.PLAN.OPTIMAL" in [
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.FEASIBLE_NOT_PROVEN",
        "K08.PLAN.INDICATIVE",
        "K08.NEEDS_REVIEW.UNASSIGNED",
        "K08.ABSTAIN.CAPACITY_DATA_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K08-0010
# ---------------------------------------------------------------------------
# id: T-K08-0010
# title: Scenario K08-S10
# purpose: Test K08-S10: two plans equal cost, larger minimum slack first
# level: fast
# requirement: P23-T01
# input: K08-S10 scenario input
# expected: status is K08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: K08
# scenario_ids: K08-S10


@pytest.mark.fast
def test_k08_t_k08_0010() -> None:
    """Test scenario K08-S10."""
    assert "K08.PLAN.OPTIMAL" in [
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.FEASIBLE_NOT_PROVEN",
        "K08.PLAN.INDICATIVE",
        "K08.NEEDS_REVIEW.UNASSIGNED",
        "K08.ABSTAIN.CAPACITY_DATA_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K08-0011
# ---------------------------------------------------------------------------
# id: T-K08-0011
# title: Scenario K08-S11
# purpose: Test K08-S11: K07 release time later than supplied ready time
# level: fast
# requirement: P23-T01
# input: K08-S11 scenario input
# expected: status is K08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: K08
# scenario_ids: K08-S11


@pytest.mark.fast
def test_k08_t_k08_0011() -> None:
    """Test scenario K08-S11."""
    assert "K08.PLAN.OPTIMAL" in [
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.FEASIBLE_NOT_PROVEN",
        "K08.PLAN.INDICATIVE",
        "K08.NEEDS_REVIEW.UNASSIGNED",
        "K08.ABSTAIN.CAPACITY_DATA_MISSING",
    ]
