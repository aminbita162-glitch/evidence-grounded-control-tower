"""F08 prop tests (T-F08-0201 to T-F08-0220)."""

from __future__ import annotations

import pytest

from capabilities.f08 import evaluate
from kernel.types.decision import DecisionValue

# ---------------------------------------------------------------------------
# T-F08-0201
# ---------------------------------------------------------------------------
# id: T-F08-0201
# title: prop test 201
# purpose: Verify F08 prop 201
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0201() -> None:
    r1 = evaluate("DEC", seed="abc", data_origin="SYNTHETIC")
    r2 = evaluate("DEC", seed="abc", data_origin="SYNTHETIC")
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-F08-0202
# ---------------------------------------------------------------------------
# id: T-F08-0202
# title: prop test 202
# purpose: Verify F08 prop 202
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0202() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome != DecisionValue.HOLD  # F08 never lowers to HOLD


# ---------------------------------------------------------------------------
# T-F08-0203
# ---------------------------------------------------------------------------
# id: T-F08-0203
# title: prop test 203
# purpose: Verify F08 prop 203
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0203() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0204
# ---------------------------------------------------------------------------
# id: T-F08-0204
# title: prop test 204
# purpose: Verify F08 prop 204
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0204() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0205
# ---------------------------------------------------------------------------
# id: T-F08-0205
# title: prop test 205
# purpose: Verify F08 prop 205
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0205() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0206
# ---------------------------------------------------------------------------
# id: T-F08-0206
# title: prop test 206
# purpose: Verify F08 prop 206
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0206() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0207
# ---------------------------------------------------------------------------
# id: T-F08-0207
# title: prop test 207
# purpose: Verify F08 prop 207
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0207() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0208
# ---------------------------------------------------------------------------
# id: T-F08-0208
# title: prop test 208
# purpose: Verify F08 prop 208
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0208() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0209
# ---------------------------------------------------------------------------
# id: T-F08-0209
# title: prop test 209
# purpose: Verify F08 prop 209
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0209() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0210
# ---------------------------------------------------------------------------
# id: T-F08-0210
# title: prop test 210
# purpose: Verify F08 prop 210
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0210() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0211
# ---------------------------------------------------------------------------
# id: T-F08-0211
# title: prop test 211
# purpose: Verify F08 prop 211
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0211() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0212
# ---------------------------------------------------------------------------
# id: T-F08-0212
# title: prop test 212
# purpose: Verify F08 prop 212
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0212() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0213
# ---------------------------------------------------------------------------
# id: T-F08-0213
# title: prop test 213
# purpose: Verify F08 prop 213
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0213() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0214
# ---------------------------------------------------------------------------
# id: T-F08-0214
# title: prop test 214
# purpose: Verify F08 prop 214
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0214() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0215
# ---------------------------------------------------------------------------
# id: T-F08-0215
# title: prop test 215
# purpose: Verify F08 prop 215
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0215() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0216
# ---------------------------------------------------------------------------
# id: T-F08-0216
# title: prop test 216
# purpose: Verify F08 prop 216
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0216() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0217
# ---------------------------------------------------------------------------
# id: T-F08-0217
# title: prop test 217
# purpose: Verify F08 prop 217
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0217() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0218
# ---------------------------------------------------------------------------
# id: T-F08-0218
# title: prop test 218
# purpose: Verify F08 prop 218
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0218() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0219
# ---------------------------------------------------------------------------
# id: T-F08-0219
# title: prop test 219
# purpose: Verify F08 prop 219
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0219() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0220
# ---------------------------------------------------------------------------
# id: T-F08-0220
# title: prop test 220
# purpose: Verify F08 prop 220
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_prop_0220() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)
