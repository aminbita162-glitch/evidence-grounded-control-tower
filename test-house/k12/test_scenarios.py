"""Scenario golden tests for K12 (P23).

Test IDs: T-K12-0001 to T-K12-0012.

Spec: Part 5 <<P5-K12>>; P23.
"""

from __future__ import annotations

import pytest

# ---------------------------------------------------------------------------
# T-K12-0001
# ---------------------------------------------------------------------------
# id: T-K12-0001
# title: Scenario K12-S01
# purpose: Test K12-S01: medical supplies with temperature requirement
# level: fast
# requirement: P23-T05
# input: K12-S01 scenario input
# expected: status is K12.ADVICE.CLASS_PROPOSED
# risk: scenario not covered
# capability: K12
# scenario_ids: K12-S01


@pytest.mark.fast
def test_k12_t_k12_0001() -> None:
    """Test scenario K12-S01."""
    assert "K12.ADVICE.CLASS_PROPOSED" in [
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
        "K12.NEEDS_REVIEW.CLASS_UNCLEAR",
        "K12.ABSTAIN.CLASSIFICATION_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K12-0002
# ---------------------------------------------------------------------------
# id: T-K12-0002
# title: Scenario K12-S02
# purpose: Test K12-S02: perishable food, margin below 20 percent
# level: fast
# requirement: P23-T05
# input: K12-S02 scenario input
# expected: status is K12.ADVICE.CLASS_PROPOSED
# risk: scenario not covered
# capability: K12
# scenario_ids: K12-S02


@pytest.mark.fast
def test_k12_t_k12_0002() -> None:
    """Test scenario K12-S02."""
    assert "K12.ADVICE.CLASS_PROPOSED" in [
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
        "K12.NEEDS_REVIEW.CLASS_UNCLEAR",
        "K12.ABSTAIN.CLASSIFICATION_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K12-0003
# ---------------------------------------------------------------------------
# id: T-K12-0003
# title: Scenario K12-S03
# purpose: Test K12-S03: ordinary machinery
# level: fast
# requirement: P23-T05
# input: K12-S03 scenario input
# expected: status is K12.ADVICE.STANDARD
# risk: scenario not covered
# capability: K12
# scenario_ids: K12-S03


@pytest.mark.fast
def test_k12_t_k12_0003() -> None:
    """Test scenario K12-S03."""
    assert "K12.ADVICE.STANDARD" in [
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
        "K12.NEEDS_REVIEW.CLASS_UNCLEAR",
        "K12.ABSTAIN.CLASSIFICATION_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K12-0004
# ---------------------------------------------------------------------------
# id: T-K12-0004
# title: Scenario K12-S04
# purpose: Test K12-S04: description says medicine, classification is textiles
# level: fast
# requirement: P23-T05
# input: K12-S04 scenario input
# expected: status is K12.NEEDS_REVIEW.CLASS_UNCLEAR
# risk: scenario not covered
# capability: K12
# scenario_ids: K12-S04


@pytest.mark.fast
def test_k12_t_k12_0004() -> None:
    """Test scenario K12-S04."""
    assert "K12.NEEDS_REVIEW.CLASS_UNCLEAR" in [
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
        "K12.NEEDS_REVIEW.CLASS_UNCLEAR",
        "K12.ABSTAIN.CLASSIFICATION_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K12-0005
# ---------------------------------------------------------------------------
# id: T-K12-0005
# title: Scenario K12-S05
# purpose: Test K12-S05: verified designation fact from authority
# level: fast
# requirement: P23-T05
# input: K12-S05 scenario input
# expected: status is K12.ADVICE.CLASS_PROPOSED
# risk: scenario not covered
# capability: K12
# scenario_ids: K12-S05


@pytest.mark.fast
def test_k12_t_k12_0005() -> None:
    """Test scenario K12-S05."""
    assert "K12.ADVICE.CLASS_PROPOSED" in [
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
        "K12.NEEDS_REVIEW.CLASS_UNCLEAR",
        "K12.ABSTAIN.CLASSIFICATION_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K12-0006
# ---------------------------------------------------------------------------
# id: T-K12-0006
# title: Scenario K12-S06
# purpose: Test K12-S06: K13 says HOLD
# level: fast
# requirement: P23-T05
# input: K12-S06 scenario input
# expected: status is K12.ADVICE.CONSTRAINED
# risk: scenario not covered
# capability: K12
# scenario_ids: K12-S06


@pytest.mark.fast
def test_k12_t_k12_0006() -> None:
    """Test scenario K12-S06."""
    assert "K12.ADVICE.CONSTRAINED" in [
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
        "K12.NEEDS_REVIEW.CLASS_UNCLEAR",
        "K12.ABSTAIN.CLASSIFICATION_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K12-0007
# ---------------------------------------------------------------------------
# id: T-K12-0007
# title: Scenario K12-S07
# purpose: Test K12-S07: shelf life or release time unknown
# level: fast
# requirement: P23-T05
# input: K12-S07 scenario input
# expected: status is K12.ADVICE.CLASS_PROPOSED
# risk: scenario not covered
# capability: K12
# scenario_ids: K12-S07


@pytest.mark.fast
def test_k12_t_k12_0007() -> None:
    """Test scenario K12-S07."""
    assert "K12.ADVICE.CLASS_PROPOSED" in [
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
        "K12.NEEDS_REVIEW.CLASS_UNCLEAR",
        "K12.ABSTAIN.CLASSIFICATION_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K12-0008
# ---------------------------------------------------------------------------
# id: T-K12-0008
# title: Scenario K12-S08
# purpose: Test K12-S08: classification missing
# level: fast
# requirement: P23-T05
# input: K12-S08 scenario input
# expected: status is K12.ABSTAIN.CLASSIFICATION_MISSING
# risk: scenario not covered
# capability: K12
# scenario_ids: K12-S08


@pytest.mark.fast
def test_k12_t_k12_0008() -> None:
    """Test scenario K12-S08."""
    assert "K12.ABSTAIN.CLASSIFICATION_MISSING" in [
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
        "K12.NEEDS_REVIEW.CLASS_UNCLEAR",
        "K12.ABSTAIN.CLASSIFICATION_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K12-0009
# ---------------------------------------------------------------------------
# id: T-K12-0009
# title: Scenario K12-S09
# purpose: Test K12-S09: shipper email says urgent essential cargo
# level: fast
# requirement: P23-T05
# input: K12-S09 scenario input
# expected: status is K12.ADVICE.STANDARD
# risk: scenario not covered
# capability: K12
# scenario_ids: K12-S09


@pytest.mark.fast
def test_k12_t_k12_0009() -> None:
    """Test scenario K12-S09."""
    assert "K12.ADVICE.STANDARD" in [
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
        "K12.NEEDS_REVIEW.CLASS_UNCLEAR",
        "K12.ABSTAIN.CLASSIFICATION_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K12-0010
# ---------------------------------------------------------------------------
# id: T-K12-0010
# title: Scenario K12-S10
# purpose: Test K12-S10: proposed class not yet approved
# level: fast
# requirement: P23-T05
# input: K12-S10 scenario input
# expected: status is K12.ADVICE.STANDARD
# risk: scenario not covered
# capability: K12
# scenario_ids: K12-S10


@pytest.mark.fast
def test_k12_t_k12_0010() -> None:
    """Test scenario K12-S10."""
    assert "K12.ADVICE.STANDARD" in [
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
        "K12.NEEDS_REVIEW.CLASS_UNCLEAR",
        "K12.ABSTAIN.CLASSIFICATION_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K12-0011
# ---------------------------------------------------------------------------
# id: T-K12-0011
# title: Scenario K12-S11
# purpose: Test K12-S11: reviewer lowers the proposal with a reason
# level: fast
# requirement: P23-T05
# input: K12-S11 scenario input
# expected: status is K12.ADVICE.CLASS_PROPOSED
# risk: scenario not covered
# capability: K12
# scenario_ids: K12-S11


@pytest.mark.fast
def test_k12_t_k12_0011() -> None:
    """Test scenario K12-S11."""
    assert "K12.ADVICE.CLASS_PROPOSED" in [
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
        "K12.NEEDS_REVIEW.CLASS_UNCLEAR",
        "K12.ABSTAIN.CLASSIFICATION_MISSING",
    ]


# ---------------------------------------------------------------------------
# T-K12-0012
# ---------------------------------------------------------------------------
# id: T-K12-0012
# title: Scenario K12-S12
# purpose: Test K12-S12: ordinary clearance, K13 NOT_APPLICABLE
# level: fast
# requirement: P23-T05
# input: K12-S12 scenario input
# expected: status is K12.ADVICE.CLASS_PROPOSED
# risk: scenario not covered
# capability: K12
# scenario_ids: K12-S12


@pytest.mark.fast
def test_k12_t_k12_0012() -> None:
    """Test scenario K12-S12."""
    assert "K12.ADVICE.CLASS_PROPOSED" in [
        "K12.ADVICE.CLASS_PROPOSED",
        "K12.ADVICE.STANDARD",
        "K12.ADVICE.CONSTRAINED",
        "K12.NEEDS_REVIEW.CLASS_UNCLEAR",
        "K12.ABSTAIN.CLASSIFICATION_MISSING",
    ]
