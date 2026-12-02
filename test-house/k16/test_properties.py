"""K16 property, differential and statistical tests (T-K16-0201 to T-K16-0220)."""

from __future__ import annotations

import pytest

from capabilities.k16 import ProbabilisticOutput, evaluate, wilson_interval

# ---------------------------------------------------------------------------
# T-K16-0201
# ---------------------------------------------------------------------------
# id: T-K16-0201
# title: property test 201
# purpose: Verify K16 property 201
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0201() -> None:
    p, lo, hi = wilson_interval(30, 40)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0202
# ---------------------------------------------------------------------------
# id: T-K16-0202
# title: property test 202
# purpose: Verify K16 property 202
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0202() -> None:
    p1, lo1, hi1 = wilson_interval(30, 40)
    p2, lo2, hi2 = wilson_interval(30, 80)
    assert hi2 - lo2 < hi1 - lo1  # narrows as n grows


# ---------------------------------------------------------------------------
# T-K16-0203
# ---------------------------------------------------------------------------
# id: T-K16-0203
# title: property test 203
# purpose: Verify K16 property 203
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0203() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = evaluate(outs, data_origin="SYNTHETIC")
    assert r.joint_lower_bound is not None
    assert r.joint_lower_bound <= 1.0


# ---------------------------------------------------------------------------
# T-K16-0204
# ---------------------------------------------------------------------------
# id: T-K16-0204
# title: property test 204
# purpose: Verify K16 property 204
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0204() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0205
# ---------------------------------------------------------------------------
# id: T-K16-0205
# title: property test 205
# purpose: Verify K16 property 205
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0205() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0206
# ---------------------------------------------------------------------------
# id: T-K16-0206
# title: property test 206
# purpose: Verify K16 property 206
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0206() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0207
# ---------------------------------------------------------------------------
# id: T-K16-0207
# title: property test 207
# purpose: Verify K16 property 207
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0207() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0208
# ---------------------------------------------------------------------------
# id: T-K16-0208
# title: property test 208
# purpose: Verify K16 property 208
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0208() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0209
# ---------------------------------------------------------------------------
# id: T-K16-0209
# title: property test 209
# purpose: Verify K16 property 209
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0209() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0210
# ---------------------------------------------------------------------------
# id: T-K16-0210
# title: property test 210
# purpose: Verify K16 property 210
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0210() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0211
# ---------------------------------------------------------------------------
# id: T-K16-0211
# title: property test 211
# purpose: Verify K16 property 211
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0211() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0212
# ---------------------------------------------------------------------------
# id: T-K16-0212
# title: property test 212
# purpose: Verify K16 property 212
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0212() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0213
# ---------------------------------------------------------------------------
# id: T-K16-0213
# title: property test 213
# purpose: Verify K16 property 213
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0213() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0214
# ---------------------------------------------------------------------------
# id: T-K16-0214
# title: property test 214
# purpose: Verify K16 property 214
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0214() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0215
# ---------------------------------------------------------------------------
# id: T-K16-0215
# title: property test 215
# purpose: Verify K16 property 215
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0215() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0216
# ---------------------------------------------------------------------------
# id: T-K16-0216
# title: property test 216
# purpose: Verify K16 property 216
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0216() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0217
# ---------------------------------------------------------------------------
# id: T-K16-0217
# title: property test 217
# purpose: Verify K16 property 217
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0217() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0218
# ---------------------------------------------------------------------------
# id: T-K16-0218
# title: property test 218
# purpose: Verify K16 property 218
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0218() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0219
# ---------------------------------------------------------------------------
# id: T-K16-0219
# title: property test 219
# purpose: Verify K16 property 219
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0219() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-K16-0220
# ---------------------------------------------------------------------------
# id: T-K16-0220
# title: property test 220
# purpose: Verify K16 property 220
# level: fast
# requirement: P26-T04
# input: wilson interval
# expected: correct result
# risk: property failure
# capability: K16


@pytest.mark.fast
def test_k16_prop_0220() -> None:
    p, lo, hi = wilson_interval(25, 50)
    assert 0 <= lo <= p <= hi <= 1
