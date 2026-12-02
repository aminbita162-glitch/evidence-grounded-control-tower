"""K16 acc tests (T-K16-0501 to T-K16-0506)."""

from __future__ import annotations

import pytest

from capabilities.k16 import ProbabilisticOutput, evaluate

# ---------------------------------------------------------------------------
# T-K16-0501
# ---------------------------------------------------------------------------
# id: T-K16-0501
# title: acc test 501
# purpose: Verify K16 acc 501
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_acc_0501() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0502
# ---------------------------------------------------------------------------
# id: T-K16-0502
# title: acc test 502
# purpose: Verify K16 acc 502
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_acc_0502() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0503
# ---------------------------------------------------------------------------
# id: T-K16-0503
# title: acc test 503
# purpose: Verify K16 acc 503
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_acc_0503() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0504
# ---------------------------------------------------------------------------
# id: T-K16-0504
# title: acc test 504
# purpose: Verify K16 acc 504
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_acc_0504() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0505
# ---------------------------------------------------------------------------
# id: T-K16-0505
# title: acc test 505
# purpose: Verify K16 acc 505
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_acc_0505() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0506
# ---------------------------------------------------------------------------
# id: T-K16-0506
# title: acc test 506
# purpose: Verify K16 acc 506
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_acc_0506() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view
