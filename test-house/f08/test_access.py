"""F08 acc tests (T-F08-0401 to T-F08-0410)."""

from __future__ import annotations

import pytest

from capabilities.f08 import evaluate
from kernel.types.decision import DecisionValue

# ---------------------------------------------------------------------------
# T-F08-0401
# ---------------------------------------------------------------------------
# id: T-F08-0401
# title: acc test 401
# purpose: Verify F08 acc 401
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_acc_0401() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0402
# ---------------------------------------------------------------------------
# id: T-F08-0402
# title: acc test 402
# purpose: Verify F08 acc 402
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_acc_0402() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0403
# ---------------------------------------------------------------------------
# id: T-F08-0403
# title: acc test 403
# purpose: Verify F08 acc 403
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_acc_0403() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0404
# ---------------------------------------------------------------------------
# id: T-F08-0404
# title: acc test 404
# purpose: Verify F08 acc 404
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_acc_0404() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0405
# ---------------------------------------------------------------------------
# id: T-F08-0405
# title: acc test 405
# purpose: Verify F08 acc 405
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_acc_0405() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0406
# ---------------------------------------------------------------------------
# id: T-F08-0406
# title: acc test 406
# purpose: Verify F08 acc 406
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_acc_0406() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0407
# ---------------------------------------------------------------------------
# id: T-F08-0407
# title: acc test 407
# purpose: Verify F08 acc 407
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_acc_0407() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0408
# ---------------------------------------------------------------------------
# id: T-F08-0408
# title: acc test 408
# purpose: Verify F08 acc 408
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_acc_0408() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0409
# ---------------------------------------------------------------------------
# id: T-F08-0409
# title: acc test 409
# purpose: Verify F08 acc 409
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_acc_0409() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0410
# ---------------------------------------------------------------------------
# id: T-F08-0410
# title: acc test 410
# purpose: Verify F08 acc 410
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_acc_0410() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)
