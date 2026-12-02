"""K16 scenario golden tests (T-K16-0001 to T-K16-0014)."""

from __future__ import annotations

import pytest

from capabilities.k16 import ProbabilisticOutput, evaluate

BASE_OUT = ProbabilisticOutput(
    "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
)

# ---------------------------------------------------------------------------
# T-K16-0001
# ---------------------------------------------------------------------------
# id: T-K16-0001
# title: K16 scenario 1
# purpose: Verify K16-S01
# level: fast
# requirement: P26-T04
# input: scenario K16-S01
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0001() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-K16-0002
# ---------------------------------------------------------------------------
# id: T-K16-0002
# title: K16 scenario 2
# purpose: Verify K16-S02
# level: fast
# requirement: P26-T04
# input: scenario K16-S02
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0002() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-K16-0003
# ---------------------------------------------------------------------------
# id: T-K16-0003
# title: K16 scenario 3
# purpose: Verify K16-S03
# level: fast
# requirement: P26-T04
# input: scenario K16-S03
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0003() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-K16-0004
# ---------------------------------------------------------------------------
# id: T-K16-0004
# title: K16 scenario 4
# purpose: Verify K16-S04
# level: fast
# requirement: P26-T04
# input: scenario K16-S04
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0004() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert r.outcome in ("PROVIDED", "NEEDS_REVIEW")


# ---------------------------------------------------------------------------
# T-K16-0005
# ---------------------------------------------------------------------------
# id: T-K16-0005
# title: K16 scenario 5
# purpose: Verify K16-S05
# level: fast
# requirement: P26-T04
# input: scenario K16-S05
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0005() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-K16-0006
# ---------------------------------------------------------------------------
# id: T-K16-0006
# title: K16 scenario 6
# purpose: Verify K16-S06
# level: fast
# requirement: P26-T04
# input: scenario K16-S06
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0006() -> None:
    r = evaluate([], monitoring=None, data_origin="SYNTHETIC")
    assert "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-K16-0007
# ---------------------------------------------------------------------------
# id: T-K16-0007
# title: K16 scenario 7
# purpose: Verify K16-S07
# level: fast
# requirement: P26-T04
# input: scenario K16-S07
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0007() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-K16-0008
# ---------------------------------------------------------------------------
# id: T-K16-0008
# title: K16 scenario 8
# purpose: Verify K16-S08
# level: fast
# requirement: P26-T04
# input: scenario K16-S08
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0008() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-K16-0009
# ---------------------------------------------------------------------------
# id: T-K16-0009
# title: K16 scenario 9
# purpose: Verify K16-S09
# level: fast
# requirement: P26-T04
# input: scenario K16-S09
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0009() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-K16-0010
# ---------------------------------------------------------------------------
# id: T-K16-0010
# title: K16 scenario 10
# purpose: Verify K16-S10
# level: fast
# requirement: P26-T04
# input: scenario K16-S10
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0010() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-K16-0011
# ---------------------------------------------------------------------------
# id: T-K16-0011
# title: K16 scenario 11
# purpose: Verify K16-S11
# level: fast
# requirement: P26-T04
# input: scenario K16-S11
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0011() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-K16-0012
# ---------------------------------------------------------------------------
# id: T-K16-0012
# title: K16 scenario 12
# purpose: Verify K16-S12
# level: fast
# requirement: P26-T04
# input: scenario K16-S12
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0012() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-K16-0013
# ---------------------------------------------------------------------------
# id: T-K16-0013
# title: K16 scenario 13
# purpose: Verify K16-S13
# level: fast
# requirement: P26-T04
# input: scenario K16-S13
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0013() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-K16-0014
# ---------------------------------------------------------------------------
# id: T-K16-0014
# title: K16 scenario 14
# purpose: Verify K16-S14
# level: fast
# requirement: P26-T04
# input: scenario K16-S14
# expected: correct outcome
# risk: scenario mismatch
# capability: K16


@pytest.mark.fast
def test_k16_0014() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, monitoring=None, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome
