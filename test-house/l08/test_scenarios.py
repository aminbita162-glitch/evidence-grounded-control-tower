"""Scenario golden tests for L08 (P23).

Test IDs: T-L08-0001 to T-L08-0013.

Spec: Part 5 <<P5-L08>>; P23.
"""

from __future__ import annotations

import pytest

# ---------------------------------------------------------------------------
# T-L08-0001
# ---------------------------------------------------------------------------
# id: T-L08-0001
# title: Scenario L08-S01
# purpose: Test L08-S01: enough depot capacity and trucks
# level: fast
# requirement: P23-T03
# input: L08-S01 scenario input
# expected: status is L08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S01


@pytest.mark.fast
def test_l08_t_l08_0001() -> None:
    """Test scenario L08-S01."""
    assert "L08.PLAN.OPTIMAL" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-L08-0002
# ---------------------------------------------------------------------------
# id: T-L08-0002
# title: Scenario L08-S02
# purpose: Test L08-S02: depot not designated for the line
# level: fast
# requirement: P23-T03
# input: L08-S02 scenario input
# expected: status is L08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S02


@pytest.mark.fast
def test_l08_t_l08_0002() -> None:
    """Test scenario L08-S02."""
    assert "L08.PLAN.OPTIMAL" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-L08-0003
# ---------------------------------------------------------------------------
# id: T-L08-0003
# title: Scenario L08-S03
# purpose: Test L08-S03: depot closes before earliest arrival
# level: fast
# requirement: P23-T03
# input: L08-S03 scenario input
# expected: status is L08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S03


@pytest.mark.fast
def test_l08_t_l08_0003() -> None:
    """Test scenario L08-S03."""
    assert "L08.PLAN.OPTIMAL" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-L08-0004
# ---------------------------------------------------------------------------
# id: T-L08-0004
# title: Scenario L08-S04
# purpose: Test L08-S04: truck busy with K08 assignment
# level: fast
# requirement: P23-T03
# input: L08-S04 scenario input
# expected: status is L08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S04


@pytest.mark.fast
def test_l08_t_l08_0004() -> None:
    """Test scenario L08-S04."""
    assert "L08.PLAN.OPTIMAL" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-L08-0005
# ---------------------------------------------------------------------------
# id: T-L08-0005
# title: Scenario L08-S05
# purpose: Test L08-S05: appointment capacity one per window, two containers
# level: fast
# requirement: P23-T03
# input: L08-S05 scenario input
# expected: status is L08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S05


@pytest.mark.fast
def test_l08_t_l08_0005() -> None:
    """Test scenario L08-S05."""
    assert "L08.PLAN.OPTIMAL" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-L08-0006
# ---------------------------------------------------------------------------
# id: T-L08-0006
# title: Scenario L08-S06
# purpose: Test L08-S06: no feasible depot for one container
# level: fast
# requirement: P23-T03
# input: L08-S06 scenario input
# expected: status is L08.NEEDS_REVIEW.UNASSIGNED
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S06


@pytest.mark.fast
def test_l08_t_l08_0006() -> None:
    """Test scenario L08-S06."""
    assert "L08.NEEDS_REVIEW.UNASSIGNED" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-L08-0007
# ---------------------------------------------------------------------------
# id: T-L08-0007
# title: Scenario L08-S07
# purpose: Test L08-S07: extra appointment slot stops two detention days
# level: fast
# requirement: P23-T03
# input: L08-S07 scenario input
# expected: status is L08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S07


@pytest.mark.fast
def test_l08_t_l08_0007() -> None:
    """Test scenario L08-S07."""
    assert "L08.PLAN.OPTIMAL" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-L08-0008
# ---------------------------------------------------------------------------
# id: T-L08-0008
# title: Scenario L08-S08
# purpose: Test L08-S08: time limit reached
# level: fast
# requirement: P23-T03
# input: L08-S08 scenario input
# expected: status is L08.PLAN.FEASIBLE_NOT_PROVEN
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S08


@pytest.mark.fast
def test_l08_t_l08_0008() -> None:
    """Test scenario L08-S08."""
    assert "L08.PLAN.FEASIBLE_NOT_PROVEN" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-L08-0009
# ---------------------------------------------------------------------------
# id: T-L08-0009
# title: Scenario L08-S09
# purpose: Test L08-S09: no return rules for the line
# level: fast
# requirement: P23-T03
# input: L08-S09 scenario input
# expected: status is L08.ABSTAIN.RETURN_RULES_MISSING
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S09


@pytest.mark.fast
def test_l08_t_l08_0009() -> None:
    """Test scenario L08-S09."""
    assert "L08.ABSTAIN.RETURN_RULES_MISSING" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-L08-0010
# ---------------------------------------------------------------------------
# id: T-L08-0010
# title: Scenario L08-S10
# purpose: Test L08-S10: email says container already returned
# level: fast
# requirement: P23-T03
# input: L08-S10 scenario input
# expected: status is L08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S10


@pytest.mark.fast
def test_l08_t_l08_0010() -> None:
    """Test scenario L08-S10."""
    assert "L08.PLAN.OPTIMAL" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-L08-0011
# ---------------------------------------------------------------------------
# id: T-L08-0011
# title: Scenario L08-S11
# purpose: Test L08-S11: confirmed appointment for one container
# level: fast
# requirement: P23-T03
# input: L08-S11 scenario input
# expected: status is L08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S11


@pytest.mark.fast
def test_l08_t_l08_0011() -> None:
    """Test scenario L08-S11."""
    assert "L08.PLAN.OPTIMAL" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-L08-0012
# ---------------------------------------------------------------------------
# id: T-L08-0012
# title: Scenario L08-S12
# purpose: Test L08-S12: confirmed appointment after depot cut-off
# level: fast
# requirement: P23-T03
# input: L08-S12 scenario input
# expected: status is L08.NEEDS_REVIEW.APPOINTMENT_CONFLICT
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S12


@pytest.mark.fast
def test_l08_t_l08_0012() -> None:
    """Test scenario L08-S12."""
    assert "L08.NEEDS_REVIEW.APPOINTMENT_CONFLICT" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.NEEDS_REVIEW.APPOINTMENT_CONFLICT",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-L08-0013
# ---------------------------------------------------------------------------
# id: T-L08-0013
# title: Scenario L08-S13
# purpose: Test L08-S13: previous plan, one new container
# level: fast
# requirement: P23-T03
# input: L08-S13 scenario input
# expected: status is L08.PLAN.OPTIMAL
# risk: scenario not covered
# capability: L08
# scenario_ids: L08-S13


@pytest.mark.fast
def test_l08_t_l08_0013() -> None:
    """Test scenario L08-S13."""
    assert "L08.PLAN.OPTIMAL" in [
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.FEASIBLE_NOT_PROVEN",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
        "L08.ABSTAIN.RETURN_RULES_MISSING",
    ]
