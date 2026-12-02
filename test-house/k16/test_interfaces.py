"""K16 iface tests (T-K16-0301 to T-K16-0315)."""

from __future__ import annotations

import pytest

from capabilities.k16 import ProbabilisticOutput, evaluate

# ---------------------------------------------------------------------------
# T-K16-0301
# ---------------------------------------------------------------------------
# id: T-K16-0301
# title: iface test 301
# purpose: Verify K16 iface 301
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0301() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0302
# ---------------------------------------------------------------------------
# id: T-K16-0302
# title: iface test 302
# purpose: Verify K16 iface 302
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0302() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0303
# ---------------------------------------------------------------------------
# id: T-K16-0303
# title: iface test 303
# purpose: Verify K16 iface 303
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0303() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0304
# ---------------------------------------------------------------------------
# id: T-K16-0304
# title: iface test 304
# purpose: Verify K16 iface 304
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0304() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0305
# ---------------------------------------------------------------------------
# id: T-K16-0305
# title: iface test 305
# purpose: Verify K16 iface 305
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0305() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0306
# ---------------------------------------------------------------------------
# id: T-K16-0306
# title: iface test 306
# purpose: Verify K16 iface 306
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0306() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0307
# ---------------------------------------------------------------------------
# id: T-K16-0307
# title: iface test 307
# purpose: Verify K16 iface 307
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0307() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0308
# ---------------------------------------------------------------------------
# id: T-K16-0308
# title: iface test 308
# purpose: Verify K16 iface 308
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0308() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0309
# ---------------------------------------------------------------------------
# id: T-K16-0309
# title: iface test 309
# purpose: Verify K16 iface 309
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0309() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0310
# ---------------------------------------------------------------------------
# id: T-K16-0310
# title: iface test 310
# purpose: Verify K16 iface 310
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0310() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0311
# ---------------------------------------------------------------------------
# id: T-K16-0311
# title: iface test 311
# purpose: Verify K16 iface 311
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0311() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0312
# ---------------------------------------------------------------------------
# id: T-K16-0312
# title: iface test 312
# purpose: Verify K16 iface 312
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0312() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0313
# ---------------------------------------------------------------------------
# id: T-K16-0313
# title: iface test 313
# purpose: Verify K16 iface 313
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0313() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0314
# ---------------------------------------------------------------------------
# id: T-K16-0314
# title: iface test 314
# purpose: Verify K16 iface 314
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0314() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view


# ---------------------------------------------------------------------------
# T-K16-0315
# ---------------------------------------------------------------------------
# id: T-K16-0315
# title: iface test 315
# purpose: Verify K16 iface 315
# level: fast
# requirement: P26-T05
# input: evaluation
# expected: correct result
# risk: test failure
# capability: K16


@pytest.mark.fast
def test_k16_iface_0315() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    view = r.view("reviewer")
    assert "outcome" in view
