"""Tests for the output honesty sweep (P28-T09).

Test IDs: T-SYS-0186 to T-SYS-0200.
Covers: every datum carries label and source, no ALLOW on weak data,
SYNTHETIC stamp propagation, reason codes from cited facts.

Spec: Part 2 §2.12 (PR-09, PR-10, PR-16, PR-17); P28-T09.
"""

from __future__ import annotations

import pytest

from tools.sysverify.honesty import (
    VALID_LABELS,
    WEAK_LABELS,
    HonestyResult,
    HonestyViolation,
    check_labels,
    check_no_allow_on_weak,
    check_reason_codes,
    check_synthetic_stamp,
    run_honesty_sweep,
)

# --------------------------------------------------------------------------- #
# T-SYS-0186 — Honesty sweep reports zero violations
# --------------------------------------------------------------------------- #
# id: T-SYS-0186
# title: Honesty sweep reports zero violations
# purpose: Verify the honesty sweep over the full corpus reports zero violations.
# level: fast
# requirement: P28-T09
# input: seed=42
# expected: zero violations
# risk: honesty violations are not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0186_honesty_sweep_zero_violations() -> None:
    """Honesty sweep reports zero violations."""
    result = run_honesty_sweep(42)
    assert result.ok
    assert len(result.violations) == 0


# --------------------------------------------------------------------------- #
# T-SYS-0187 — Check labels detects invalid label
# --------------------------------------------------------------------------- #
# id: T-SYS-0187
# title: Check labels detects invalid label
# purpose: Verify check_labels detects an invalid label.
# level: fast
# requirement: P28-T09, PR-09
# input: an invalid label
# expected: a violation is returned
# risk: invalid labels are not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0187_check_labels_invalid() -> None:
    """Check labels detects invalid label."""
    violations = check_labels("ABSTAIN", [], "INVALID_LABEL")
    assert len(violations) == 1
    assert violations[0].rule == "PR-09"


# --------------------------------------------------------------------------- #
# T-SYS-0188 — ALLOW on weak detected
# --------------------------------------------------------------------------- #
# id: T-SYS-0188
# title: ALLOW on weak detected
# purpose: Verify check_no_allow_on_weak detects ALLOW on SYNTHETIC.
# level: fast
# requirement: P28-T09, PR-01
# input: ALLOW on SYNTHETIC
# expected: a violation is returned
# risk: ALLOW on weak data is not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0188_allow_on_weak_detected() -> None:
    """ALLOW on weak detected."""
    violations = check_no_allow_on_weak("ALLOW", "SYNTHETIC")
    assert len(violations) == 1


# --------------------------------------------------------------------------- #
# T-SYS-0189 — ALLOW on strong passes
# --------------------------------------------------------------------------- #
# id: T-SYS-0189
# title: ALLOW on strong passes
# purpose: Verify check_no_allow_on_weak passes for ALLOW on OFFICIAL.
# level: fast
# requirement: P28-T09, PR-01
# input: ALLOW on OFFICIAL
# expected: no violations
# risk: false positive on strong labels
# capability: none


@pytest.mark.fast
def test_T_SYS_0189_allow_on_strong_passes() -> None:
    """ALLOW on strong passes."""
    violations = check_no_allow_on_weak("ALLOW", "OFFICIAL")
    assert len(violations) == 0


# --------------------------------------------------------------------------- #
# T-SYS-0190 — SYNTHETIC stamp detected
# --------------------------------------------------------------------------- #
# id: T-SYS-0190
# title: SYNTHETIC stamp detected
# purpose: Verify check_synthetic_stamp detects missing SYNTHETIC stamp.
# level: fast
# requirement: P28-T09, PR-09
# input: SYNTHETIC label without SYNTHETIC in reason codes
# expected: a violation is returned
# risk: missing SYNTHETIC stamp not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0190_synthetic_stamp_detected() -> None:
    """SYNTHETIC stamp detected."""
    violations = check_synthetic_stamp("SYNTHETIC", ["OTHER_REASON"])
    assert len(violations) == 1


# --------------------------------------------------------------------------- #
# T-SYS-0191 — SYNTHETIC stamp passes with stamp
# --------------------------------------------------------------------------- #
# id: T-SYS-0191
# title: SYNTHETIC stamp passes with stamp
# purpose: Verify check_synthetic_stamp passes when SYNTHETIC is in reason codes.
# level: fast
# requirement: P28-T09, PR-09
# input: SYNTHETIC label with SYNTHETIC in reason codes
# expected: no violations
# risk: false positive when stamp is present
# capability: none


@pytest.mark.fast
def test_T_SYS_0191_synthetic_stamp_passes() -> None:
    """SYNTHETIC stamp passes with stamp."""
    violations = check_synthetic_stamp("SYNTHETIC", ["WEAK_LABEL:field:SYNTHETIC"])
    assert len(violations) == 0


# --------------------------------------------------------------------------- #
# T-SYS-0192 — Empty reason codes detected
# --------------------------------------------------------------------------- #
# id: T-SYS-0192
# title: Empty reason codes detected
# purpose: Verify check_reason_codes detects empty reason codes.
# level: fast
# requirement: P28-T09, PR-17
# input: empty reason codes
# expected: a violation is returned
# risk: empty reason codes not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0192_reason_codes_empty_detected() -> None:
    """Empty reason codes detected."""
    violations = check_reason_codes([])
    assert len(violations) == 1


# --------------------------------------------------------------------------- #
# T-SYS-0193 — Reason codes passes with codes
# --------------------------------------------------------------------------- #
# id: T-SYS-0193
# title: Reason codes passes with codes
# purpose: Verify check_reason_codes passes with non-empty reason codes.
# level: fast
# requirement: P28-T09, PR-17
# input: non-empty reason codes
# expected: no violations
# risk: false positive with reason codes
# capability: none


@pytest.mark.fast
def test_T_SYS_0193_reason_codes_passes() -> None:
    """Reason codes passes with codes."""
    violations = check_reason_codes(["REASON_1"])
    assert len(violations) == 0


# --------------------------------------------------------------------------- #
# T-SYS-0194 — Honesty result ok property
# --------------------------------------------------------------------------- #
# id: T-SYS-0194
# title: Honesty result ok property
# purpose: Verify the HonestyResult.ok property returns True with no violations.
# level: fast
# requirement: P28-T09
# input: a result with no violations
# expected: ok is True
# risk: ok property is wrong
# capability: none


@pytest.mark.fast
def test_T_SYS_0194_honesty_result_ok() -> None:
    """Honesty result ok property."""
    result = HonestyResult(violations=[], checked_outputs=1)
    assert result.ok


# --------------------------------------------------------------------------- #
# T-SYS-0195 — Honesty result not ok with violations
# --------------------------------------------------------------------------- #
# id: T-SYS-0195
# title: Honesty result not ok with violations
# purpose: Verify the HonestyResult.ok property returns False with violations.
# level: fast
# requirement: P28-T09
# input: a result with violations
# expected: ok is False
# risk: ok property is wrong
# capability: none


@pytest.mark.fast
def test_T_SYS_0195_honesty_result_not_ok() -> None:
    """Honesty result not ok with violations."""
    v = HonestyViolation(rule="PR-01", field="test", message="test")
    result = HonestyResult(violations=[v], checked_outputs=1)
    assert not result.ok


# --------------------------------------------------------------------------- #
# T-SYS-0196 — Honesty sweep checked outputs
# --------------------------------------------------------------------------- #
# id: T-SYS-0196
# title: Honesty sweep checked outputs
# purpose: Verify the honesty sweep checks at least one output.
# level: fast
# requirement: P28-T09
# input: seed=42
# expected: checked_outputs >= 1
# risk: sweep checks zero outputs
# capability: none


@pytest.mark.fast
def test_T_SYS_0196_honesty_checked_outputs() -> None:
    """Honesty sweep checked outputs."""
    result = run_honesty_sweep(42)
    assert result.checked_outputs >= 1


# --------------------------------------------------------------------------- #
# T-SYS-0197 — Valid labels set correct
# --------------------------------------------------------------------------- #
# id: T-SYS-0197
# title: Valid labels set correct
# purpose: Verify the VALID_LABELS set contains the expected labels.
# level: fast
# requirement: P28-T09, Part 3 §3.8
# input: the VALID_LABELS set
# expected: contains OFFICIAL, DERIVED, SYNTHETIC
# risk: wrong label set
# capability: none


@pytest.mark.fast
def test_T_SYS_0197_valid_labels_correct() -> None:
    """Valid labels set correct."""
    assert "OFFICIAL" in VALID_LABELS
    assert "SYNTHETIC" in VALID_LABELS
    assert "DERIVED" in VALID_LABELS


# --------------------------------------------------------------------------- #
# T-SYS-0198 — Weak labels set correct
# --------------------------------------------------------------------------- #
# id: T-SYS-0198
# title: Weak labels set correct
# purpose: Verify the WEAK_LABELS set contains the expected labels.
# level: fast
# requirement: P28-T09, Part 3 §3.8
# input: the WEAK_LABELS set
# expected: contains SECONDARY, SYNTHETIC, UNVERIFIED
# risk: wrong weak label set
# capability: none


@pytest.mark.fast
def test_T_SYS_0198_weak_labels_correct() -> None:
    """Weak labels set correct."""
    assert "SECONDARY" in WEAK_LABELS
    assert "SYNTHETIC" in WEAK_LABELS
    assert "UNVERIFIED" in WEAK_LABELS


# --------------------------------------------------------------------------- #
# T-SYS-0199 — Honesty sweep across multiple seeds
# --------------------------------------------------------------------------- #
# id: T-SYS-0199
# title: Honesty sweep across multiple seeds
# purpose: Verify the honesty sweep passes across multiple seeds.
# level: fast
# requirement: P28-T09
# input: seeds 42, 99, 123
# expected: all pass
# risk: honesty violations on some seeds
# capability: none


@pytest.mark.fast
def test_T_SYS_0199_honesty_multiple_seeds() -> None:
    """Honesty sweep across multiple seeds."""
    for seed in (42, 99, 123):
        result = run_honesty_sweep(seed)
        assert result.ok


# --------------------------------------------------------------------------- #
# T-SYS-0200 — Honesty violation type
# --------------------------------------------------------------------------- #
# id: T-SYS-0200
# title: Honesty violation type
# purpose: Verify a HonestyViolation has rule, field, and message.
# level: fast
# requirement: P28-T09
# input: a HonestyViolation
# expected: all fields are set
# risk: wrong violation type
# capability: none


@pytest.mark.fast
def test_T_SYS_0200_honesty_violation_type() -> None:
    """Honesty violation type."""
    v = HonestyViolation(rule="PR-01", field="test", message="test message")
    assert v.rule == "PR-01"
    assert v.field == "test"
    assert v.message == "test message"
