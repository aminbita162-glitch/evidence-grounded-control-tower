"""F08 iface tests (T-F08-0501 to T-F08-0510)."""

from __future__ import annotations

import pytest

from capabilities.f08 import evaluate
from kernel.types.decision import DecisionValue

# ---------------------------------------------------------------------------
# T-F08-0501
# ---------------------------------------------------------------------------
# id: T-F08-0501
# title: iface test 501
# purpose: Verify F08 iface 501
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_iface_0501() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0502
# ---------------------------------------------------------------------------
# id: T-F08-0502
# title: iface test 502
# purpose: Verify F08 iface 502
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_iface_0502() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0503
# ---------------------------------------------------------------------------
# id: T-F08-0503
# title: iface test 503
# purpose: Verify F08 iface 503
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_iface_0503() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0504
# ---------------------------------------------------------------------------
# id: T-F08-0504
# title: iface test 504
# purpose: Verify F08 iface 504
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_iface_0504() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0505
# ---------------------------------------------------------------------------
# id: T-F08-0505
# title: iface test 505
# purpose: Verify F08 iface 505
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_iface_0505() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0506
# ---------------------------------------------------------------------------
# id: T-F08-0506
# title: iface test 506
# purpose: Verify F08 iface 506
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_iface_0506() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0507
# ---------------------------------------------------------------------------
# id: T-F08-0507
# title: iface test 507
# purpose: Verify F08 iface 507
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_iface_0507() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0508
# ---------------------------------------------------------------------------
# id: T-F08-0508
# title: iface test 508
# purpose: Verify F08 iface 508
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_iface_0508() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0509
# ---------------------------------------------------------------------------
# id: T-F08-0509
# title: iface test 509
# purpose: Verify F08 iface 509
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_iface_0509() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0510
# ---------------------------------------------------------------------------
# id: T-F08-0510
# title: iface test 510
# purpose: Verify F08 iface 510
# level: fast
# requirement: P26-T07
# input: evaluation
# expected: correct result
# risk: test failure
# capability: F08


@pytest.mark.fast
def test_f08_iface_0510() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)
