"""F08 scenario golden tests (T-F08-0001 to T-F08-0011)."""

from __future__ import annotations

import pytest

from capabilities.f08 import evaluate
from kernel.types.decision import DecisionValue

# ---------------------------------------------------------------------------
# T-F08-0001
# ---------------------------------------------------------------------------
# id: T-F08-0001
# title: F08 scenario 1
# purpose: Verify F08-S01
# level: fast
# requirement: P26-T06
# input: scenario F08-S01
# expected: correct outcome
# risk: scenario mismatch
# capability: F08


@pytest.mark.fast
def test_f08_0001() -> None:
    r = evaluate("DEC-0001", data_origin="SYNTHETIC")
    assert r.outcome == DecisionValue.ALLOW


# ---------------------------------------------------------------------------
# T-F08-0002
# ---------------------------------------------------------------------------
# id: T-F08-0002
# title: F08 scenario 2
# purpose: Verify F08-S02
# level: fast
# requirement: P26-T06
# input: scenario F08-S02
# expected: correct outcome
# risk: scenario mismatch
# capability: F08


@pytest.mark.fast
def test_f08_0002() -> None:
    r = evaluate("DEC-0002", facts=[{"key": "f1", "locator": ""}], data_origin="SYNTHETIC")
    assert r.outcome == DecisionValue.ESCALATE


# ---------------------------------------------------------------------------
# T-F08-0003
# ---------------------------------------------------------------------------
# id: T-F08-0003
# title: F08 scenario 3
# purpose: Verify F08-S03
# level: fast
# requirement: P26-T06
# input: scenario F08-S03
# expected: correct outcome
# risk: scenario mismatch
# capability: F08


@pytest.mark.fast
def test_f08_0003() -> None:
    r = evaluate("DEC-0003", facts=[{"key": "f1", "at_window_edge": True}], data_origin="SYNTHETIC")
    assert r.outcome == DecisionValue.ESCALATE


# ---------------------------------------------------------------------------
# T-F08-0004
# ---------------------------------------------------------------------------
# id: T-F08-0004
# title: F08 scenario 4
# purpose: Verify F08-S04
# level: fast
# requirement: P26-T06
# input: scenario F08-S04
# expected: correct outcome
# risk: scenario mismatch
# capability: F08


@pytest.mark.fast
def test_f08_0004() -> None:
    r = evaluate("DEC-0004", pack_versions={"p1": "v1", "p2": "v2"}, data_origin="SYNTHETIC")
    assert r.outcome == DecisionValue.ESCALATE


# ---------------------------------------------------------------------------
# T-F08-0005
# ---------------------------------------------------------------------------
# id: T-F08-0005
# title: F08 scenario 5
# purpose: Verify F08-S05
# level: fast
# requirement: P26-T06
# input: scenario F08-S05
# expected: correct outcome
# risk: scenario mismatch
# capability: F08


@pytest.mark.fast
def test_f08_0005() -> None:
    r = evaluate(
        "DEC-0005", facts=[{"key": "f1", "perturbation_flip": True}], data_origin="SYNTHETIC"
    )
    assert r.outcome == DecisionValue.ESCALATE


# ---------------------------------------------------------------------------
# T-F08-0006
# ---------------------------------------------------------------------------
# id: T-F08-0006
# title: F08 scenario 6
# purpose: Verify F08-S06
# level: fast
# requirement: P26-T06
# input: scenario F08-S06
# expected: correct outcome
# risk: scenario mismatch
# capability: F08


@pytest.mark.fast
def test_f08_0006() -> None:
    r = evaluate(
        "DEC-0006", cross_outputs={"F03": "stopped", "F07": "later"}, data_origin="SYNTHETIC"
    )
    assert r.outcome == DecisionValue.ESCALATE


# ---------------------------------------------------------------------------
# T-F08-0007
# ---------------------------------------------------------------------------
# id: T-F08-0007
# title: F08 scenario 7
# purpose: Verify F08-S07
# level: fast
# requirement: P26-T06
# input: scenario F08-S07
# expected: correct outcome
# risk: scenario mismatch
# capability: F08


@pytest.mark.fast
def test_f08_0007() -> None:
    r = evaluate(
        "DEC-0007", facts=[{"key": "f1", "label_overstated": True}], data_origin="SYNTHETIC"
    )
    assert r.outcome == DecisionValue.ESCALATE


# ---------------------------------------------------------------------------
# T-F08-0008
# ---------------------------------------------------------------------------
# id: T-F08-0008
# title: F08 scenario 8
# purpose: Verify F08-S08
# level: fast
# requirement: P26-T06
# input: scenario F08-S08
# expected: correct outcome
# risk: scenario mismatch
# capability: F08


@pytest.mark.fast
def test_f08_0008() -> None:
    r = evaluate("DEC-0008", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-F08-0009
# ---------------------------------------------------------------------------
# id: T-F08-0009
# title: F08 scenario 9
# purpose: Verify F08-S09
# level: fast
# requirement: P26-T06
# input: scenario F08-S09
# expected: correct outcome
# risk: scenario mismatch
# capability: F08


@pytest.mark.fast
def test_f08_0009() -> None:
    r = evaluate("DEC-0009", sensitive=True, data_origin="SYNTHETIC")
    assert r.stable is True


# ---------------------------------------------------------------------------
# T-F08-0010
# ---------------------------------------------------------------------------
# id: T-F08-0010
# title: F08 scenario 10
# purpose: Verify F08-S10
# level: fast
# requirement: P26-T06
# input: scenario F08-S10
# expected: correct outcome
# risk: scenario mismatch
# capability: F08


@pytest.mark.fast
def test_f08_0010() -> None:
    r = evaluate("DEC-0010", data_origin="SYNTHETIC")
    assert r.outcome == DecisionValue.ALLOW


# ---------------------------------------------------------------------------
# T-F08-0011
# ---------------------------------------------------------------------------
# id: T-F08-0011
# title: F08 scenario 11
# purpose: Verify F08-S11
# level: fast
# requirement: P26-T06
# input: scenario F08-S11
# expected: correct outcome
# risk: scenario mismatch
# capability: F08


@pytest.mark.fast
def test_f08_0011() -> None:
    r = evaluate("DEC-0011", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)
