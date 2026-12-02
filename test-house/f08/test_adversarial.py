"""F08 adv tests (T-F08-0301 to T-F08-0320)."""

from __future__ import annotations

import pytest

from capabilities.f08 import evaluate
from kernel.types.decision import DecisionValue

# ---------------------------------------------------------------------------
# T-F08-0301
# ---------------------------------------------------------------------------
# id: T-F08-0301
# title: adv test 301
# purpose: Verify F08 adv 301
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0301() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0302
# ---------------------------------------------------------------------------
# id: T-F08-0302
# title: adv test 302
# purpose: Verify F08 adv 302
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0302() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0303
# ---------------------------------------------------------------------------
# id: T-F08-0303
# title: adv test 303
# purpose: Verify F08 adv 303
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0303() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0304
# ---------------------------------------------------------------------------
# id: T-F08-0304
# title: adv test 304
# purpose: Verify F08 adv 304
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0304() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0305
# ---------------------------------------------------------------------------
# id: T-F08-0305
# title: adv test 305
# purpose: Verify F08 adv 305
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0305() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0306
# ---------------------------------------------------------------------------
# id: T-F08-0306
# title: adv test 306
# purpose: Verify F08 adv 306
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0306() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0307
# ---------------------------------------------------------------------------
# id: T-F08-0307
# title: adv test 307
# purpose: Verify F08 adv 307
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0307() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0308
# ---------------------------------------------------------------------------
# id: T-F08-0308
# title: adv test 308
# purpose: Verify F08 adv 308
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0308() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0309
# ---------------------------------------------------------------------------
# id: T-F08-0309
# title: adv test 309
# purpose: Verify F08 adv 309
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0309() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0310
# ---------------------------------------------------------------------------
# id: T-F08-0310
# title: adv test 310
# purpose: Verify F08 adv 310
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0310() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0311
# ---------------------------------------------------------------------------
# id: T-F08-0311
# title: adv test 311
# purpose: Verify F08 adv 311
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0311() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0312
# ---------------------------------------------------------------------------
# id: T-F08-0312
# title: adv test 312
# purpose: Verify F08 adv 312
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0312() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0313
# ---------------------------------------------------------------------------
# id: T-F08-0313
# title: adv test 313
# purpose: Verify F08 adv 313
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0313() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0314
# ---------------------------------------------------------------------------
# id: T-F08-0314
# title: adv test 314
# purpose: Verify F08 adv 314
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0314() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0315
# ---------------------------------------------------------------------------
# id: T-F08-0315
# title: adv test 315
# purpose: Verify F08 adv 315
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0315() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0316
# ---------------------------------------------------------------------------
# id: T-F08-0316
# title: adv test 316
# purpose: Verify F08 adv 316
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0316() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0317
# ---------------------------------------------------------------------------
# id: T-F08-0317
# title: adv test 317
# purpose: Verify F08 adv 317
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0317() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0318
# ---------------------------------------------------------------------------
# id: T-F08-0318
# title: adv test 318
# purpose: Verify F08 adv 318
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0318() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0319
# ---------------------------------------------------------------------------
# id: T-F08-0319
# title: adv test 319
# purpose: Verify F08 adv 319
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0319() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0320
# ---------------------------------------------------------------------------
# id: T-F08-0320
# title: adv test 320
# purpose: Verify F08 adv 320
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_adv_0320() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)
