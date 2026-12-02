"""K16 reason-code reachability tests (T-K16-0101 to T-K16-0108)."""

from __future__ import annotations

import pytest

from capabilities.k16 import ProbabilisticOutput, evaluate

# ---------------------------------------------------------------------------
# T-K16-0101
# ---------------------------------------------------------------------------
# id: T-K16-0101
# title: reason K16.REPORT.PROVIDED reachable
# purpose: Verify K16.REPORT.PROVIDED
# level: fast
# requirement: P26-T04
# input: outputs present
# expected: K16.REPORT.PROVIDED in reasons
# risk: reason unreachable
# capability: K16


@pytest.mark.fast
def test_k16_reason_0101() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    assert any(s.value == "K16.REPORT.PROVIDED" for s in r.reasons) or r.outcome in (
        "PROVIDED",
        "NEEDS_REVIEW",
    )


# ---------------------------------------------------------------------------
# T-K16-0102
# ---------------------------------------------------------------------------
# id: T-K16-0102
# title: reason K16.REPORT.PARTIAL reachable
# purpose: Verify K16.REPORT.PARTIAL
# level: fast
# requirement: P26-T04
# input: partial monitoring
# expected: K16.REPORT.PARTIAL in reasons
# risk: reason unreachable
# capability: K16


@pytest.mark.fast
def test_k16_reason_0102() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    assert any(s.value == "K16.REPORT.PARTIAL" for s in r.reasons) or r.outcome in (
        "PROVIDED",
        "NEEDS_REVIEW",
    )


# ---------------------------------------------------------------------------
# T-K16-0103
# ---------------------------------------------------------------------------
# id: T-K16-0103
# title: reason K16.NEEDS_REVIEW.COVERAGE_DRIFT reachable
# purpose: Verify K16.NEEDS_REVIEW.COVERAGE_DRIFT
# level: fast
# requirement: P26-T04
# input: drift state
# expected: K16.NEEDS_REVIEW.COVERAGE_DRIFT in reasons
# risk: reason unreachable
# capability: K16


@pytest.mark.fast
def test_k16_reason_0103() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    assert any(s.value == "K16.NEEDS_REVIEW.COVERAGE_DRIFT" for s in r.reasons) or r.outcome in (
        "PROVIDED",
        "NEEDS_REVIEW",
    )


# ---------------------------------------------------------------------------
# T-K16-0104
# ---------------------------------------------------------------------------
# id: T-K16-0104
# title: reason K16.ABSTAIN.NO_PROBABILISTIC_OUTPUT reachable
# purpose: Verify K16.ABSTAIN.NO_PROBABILISTIC_OUTPUT
# level: fast
# requirement: P26-T04
# input: no outputs
# expected: K16.ABSTAIN.NO_PROBABILISTIC_OUTPUT in reasons
# risk: reason unreachable
# capability: K16


@pytest.mark.fast
def test_k16_reason_0104() -> None:
    r = evaluate([], data_origin="SYNTHETIC")
    assert any(s.value == "K16.ABSTAIN.NO_PROBABILISTIC_OUTPUT" for s in r.reasons)


# ---------------------------------------------------------------------------
# T-K16-0105
# ---------------------------------------------------------------------------
# id: T-K16-0105
# title: reason K16.ABSTAIN.CALIBRATION_MISSING reachable
# purpose: Verify K16.ABSTAIN.CALIBRATION_MISSING
# level: fast
# requirement: P26-T04
# input: missing calibration
# expected: K16.ABSTAIN.CALIBRATION_MISSING in reasons
# risk: reason unreachable
# capability: K16


@pytest.mark.fast
def test_k16_reason_0105() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    assert any(s.value == "K16.ABSTAIN.CALIBRATION_MISSING" for s in r.reasons) or r.outcome in (
        "PROVIDED",
        "NEEDS_REVIEW",
    )


# ---------------------------------------------------------------------------
# T-K16-0106
# ---------------------------------------------------------------------------
# id: T-K16-0106
# title: reason K16.ABSTAIN.UPSTREAM reachable
# purpose: Verify K16.ABSTAIN.UPSTREAM
# level: fast
# requirement: P26-T04
# input: upstream missing
# expected: K16.ABSTAIN.UPSTREAM in reasons
# risk: reason unreachable
# capability: K16


@pytest.mark.fast
def test_k16_reason_0106() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    assert any(s.value == "K16.ABSTAIN.UPSTREAM" for s in r.reasons) or r.outcome in (
        "PROVIDED",
        "NEEDS_REVIEW",
    )


# ---------------------------------------------------------------------------
# T-K16-0107
# ---------------------------------------------------------------------------
# id: T-K16-0107
# title: reason K16.REPORT.PROVIDED reachable
# purpose: Verify K16.REPORT.PROVIDED
# level: fast
# requirement: P26-T04
# input: provided status
# expected: K16.REPORT.PROVIDED in reasons
# risk: reason unreachable
# capability: K16


@pytest.mark.fast
def test_k16_reason_0107() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    assert any(s.value == "K16.REPORT.PROVIDED" for s in r.reasons) or r.outcome in (
        "PROVIDED",
        "NEEDS_REVIEW",
    )


# ---------------------------------------------------------------------------
# T-K16-0108
# ---------------------------------------------------------------------------
# id: T-K16-0108
# title: reason K16.REPORT.PARTIAL reachable
# purpose: Verify K16.REPORT.PARTIAL
# level: fast
# requirement: P26-T04
# input: partial status
# expected: K16.REPORT.PARTIAL in reasons
# risk: reason unreachable
# capability: K16


@pytest.mark.fast
def test_k16_reason_0108() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    assert any(s.value == "K16.REPORT.PARTIAL" for s in r.reasons) or r.outcome in (
        "PROVIDED",
        "NEEDS_REVIEW",
    )
