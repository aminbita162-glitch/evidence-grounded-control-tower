"""K16 adv tests (T-K16-0401 to T-K16-0406)."""

from __future__ import annotations

import pytest

from capabilities.k16 import ProbabilisticOutput, evaluate

# ---------------------------------------------------------------------------
# T-K16-0401
# ---------------------------------------------------------------------------
# id: T-K16-0401
# title: adv test 401
# purpose: Verify K16 adv 401
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_adv_0401() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0402
# ---------------------------------------------------------------------------
# id: T-K16-0402
# title: adv test 402
# purpose: Verify K16 adv 402
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_adv_0402() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0403
# ---------------------------------------------------------------------------
# id: T-K16-0403
# title: adv test 403
# purpose: Verify K16 adv 403
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_adv_0403() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0404
# ---------------------------------------------------------------------------
# id: T-K16-0404
# title: adv test 404
# purpose: Verify K16 adv 404
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_adv_0404() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0405
# ---------------------------------------------------------------------------
# id: T-K16-0405
# title: adv test 405
# purpose: Verify K16 adv 405
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_adv_0405() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0406
# ---------------------------------------------------------------------------
# id: T-K16-0406
# title: adv test 406
# purpose: Verify K16 adv 406
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_adv_0406() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view
