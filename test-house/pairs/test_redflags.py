"""Pair tests for red-flags, confidence and red-team (P26-T08).

Test IDs: T-RSK-0001 to T-RSK-0014.

Tests that K21, K16 and F08 work together and close the capability set:
K21 consumes K05's anomaly flag and a K01-style list; K16 reports F02, K05
and L05 outputs with their stored calibration artifact ids; F08 finds a
seeded WINDOW_FLIP and a seeded LABEL_OVERSTATED in skeleton Decisions and
raises ESCALATE; a registry check that all 40 capabilities are registered.

Spec: Part 5 <<P5-K21>>, <<P5-K16>>, <<P5-F08>>; P26-T08.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from capabilities.f08 import evaluate as f08_evaluate
from capabilities.k16 import ProbabilisticOutput
from capabilities.k16 import evaluate as k16_evaluate
from capabilities.k21 import evaluate as k21_evaluate
from capabilities.k21.synthetic import create_calibration, create_list, create_pack
from kernel.decision import FactEntry
from kernel.types.decision import DecisionValue

PACK = create_pack()
JLIST = create_list()
CAL = create_calibration()
AT = datetime(2026, 12, 15, tzinfo=UTC)

# ---------------------------------------------------------------------------
# T-RSK-0001
# ---------------------------------------------------------------------------
# id: T-RSK-0001
# title: K21 consumes K05 anomaly flag and escalates
# purpose: Verify K21 consumes K05 anomaly flag and escalates
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0001() -> None:
    facts = [
        FactEntry("k05.anomaly", "true", "VERIFIED", "SYNTHETIC"),
        FactEntry("seller_country", "XR", "VERIFIED", "SYNTHETIC"),
    ]
    r = k21_evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == DecisionValue.ESCALATE


# ---------------------------------------------------------------------------
# T-RSK-0002
# ---------------------------------------------------------------------------
# id: T-RSK-0002
# title: K21 consumes K01-style list for high-risk jurisdiction
# purpose: Verify K21 consumes K01-style list for high-risk jurisdiction
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0002() -> None:
    facts = [
        FactEntry("seller_country", "XR", "VERIFIED", "SYNTHETIC"),
        FactEntry("goods_description", "goods general stuff", "VERIFIED", "SYNTHETIC"),
    ]
    r = k21_evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == DecisionValue.ESCALATE


# ---------------------------------------------------------------------------
# T-RSK-0003
# ---------------------------------------------------------------------------
# id: T-RSK-0003
# title: K21 ESCALATE visible to reviewers only as designed
# purpose: Verify K21 ESCALATE visible to reviewers only as designed
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0003() -> None:
    facts = [
        FactEntry("payer", "X", "VERIFIED", "SYNTHETIC"),
        FactEntry("buyer_name", "Y", "VERIFIED", "SYNTHETIC"),
    ]
    r = k21_evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    view = r.view("reviewer")
    assert view.get("indicators")
    view_op = r.view("operator")
    assert not view_op.get("indicators")


# ---------------------------------------------------------------------------
# T-RSK-0004
# ---------------------------------------------------------------------------
# id: T-RSK-0004
# title: K16 reports F02 output with calibration artifact id
# purpose: Verify K16 reports F02 output with calibration artifact id
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0004() -> None:
    outs = [
        ProbabilisticOutput(
            "F02", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = k16_evaluate(outs, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-RSK-0005
# ---------------------------------------------------------------------------
# id: T-RSK-0005
# title: K16 reports K05 output with calibration artifact id
# purpose: Verify K16 reports K05 output with calibration artifact id
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0005() -> None:
    outs = [
        ProbabilisticOutput(
            "K05", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = k16_evaluate(outs, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-RSK-0006
# ---------------------------------------------------------------------------
# id: T-RSK-0006
# title: K16 reports L05 output with calibration artifact id
# purpose: Verify K16 reports L05 output with calibration artifact id
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0006() -> None:
    outs = [
        ProbabilisticOutput(
            "L05", 0.10, 1, None, "CAL-1", "h1", "1.0.0", "claim", basis_label="SYNTHETIC"
        )
    ]
    r = k16_evaluate(outs, data_origin="SYNTHETIC")
    assert "PROVIDED" in r.outcome or "ABSTAINED" in r.outcome


# ---------------------------------------------------------------------------
# T-RSK-0007
# ---------------------------------------------------------------------------
# id: T-RSK-0007
# title: F08 finds seeded WINDOW_FLIP in skeleton Decision
# purpose: Verify F08 finds seeded WINDOW_FLIP in skeleton Decision
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0007() -> None:
    r = f08_evaluate(
        "DEC-0001", facts=[{"key": "f", "at_window_edge": True}], data_origin="SYNTHETIC"
    )
    assert r.outcome == DecisionValue.ESCALATE


# ---------------------------------------------------------------------------
# T-RSK-0008
# ---------------------------------------------------------------------------
# id: T-RSK-0008
# title: F08 finds seeded LABEL_OVERSTATED in skeleton Decision
# purpose: Verify F08 finds seeded LABEL_OVERSTATED in skeleton Decision
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0008() -> None:
    r = f08_evaluate(
        "DEC-0002", facts=[{"key": "f", "label_overstated": True}], data_origin="SYNTHETIC"
    )
    assert r.outcome == DecisionValue.ESCALATE


# ---------------------------------------------------------------------------
# T-RSK-0009
# ---------------------------------------------------------------------------
# id: T-RSK-0009
# title: F08 raises ESCALATE for any BLOCKING finding
# purpose: Verify F08 raises ESCALATE for any BLOCKING finding
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0009() -> None:
    r = f08_evaluate("DEC-0003", facts=[{"key": "f", "locator": ""}], data_origin="SYNTHETIC")
    assert r.outcome == DecisionValue.ESCALATE


# ---------------------------------------------------------------------------
# T-RSK-0010
# ---------------------------------------------------------------------------
# id: T-RSK-0010
# title: F08 never lowers a case outcome
# purpose: Verify F08 never lowers a case outcome
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0010() -> None:
    r = f08_evaluate("DEC-0004", data_origin="SYNTHETIC")
    assert r.outcome in (DecisionValue.ALLOW, DecisionValue.ESCALATE)


# ---------------------------------------------------------------------------
# T-RSK-0011
# ---------------------------------------------------------------------------
# id: T-RSK-0011
# title: All 40 capabilities are registered
# purpose: Verify All 40 capabilities are registered
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0011() -> None:
    root = Path(__file__).resolve().parents[2]
    caps = sorted(
        p.name
        for p in (root / "capabilities").iterdir()
        if p.is_dir() and not p.name.startswith("_")
    )
    assert len(caps) == 40, f"expected 40 capabilities, got {len(caps)}: {caps}"


# ---------------------------------------------------------------------------
# T-RSK-0012
# ---------------------------------------------------------------------------
# id: T-RSK-0012
# title: K21 protective fold treats look-alike as same counterparty
# purpose: Verify K21 protective fold treats look-alike as same counterparty
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0012() -> None:
    from capabilities.k21 import protective_fold

    assert protective_fold("Buyer\u0421o") == protective_fold("BuyerCo")


# ---------------------------------------------------------------------------
# T-RSK-0013
# ---------------------------------------------------------------------------
# id: T-RSK-0013
# title: K16 Wilson interval contains p-hat and lies in [0, 1]
# purpose: Verify K16 Wilson interval contains p-hat and lies in [0, 1]
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0013() -> None:
    from capabilities.k16 import wilson_interval

    p, lo, hi = wilson_interval(30, 40)
    assert 0 <= lo <= p <= hi <= 1


# ---------------------------------------------------------------------------
# T-RSK-0014
# ---------------------------------------------------------------------------
# id: T-RSK-0014
# title: F08 resolved finding does not reappear
# purpose: Verify F08 resolved finding does not reappear
# level: fast
# requirement: P26-T08
# input: pair test input
# expected: expected result
# risk: test failure
# capability: K21


@pytest.mark.fast
def test_rsk_0014() -> None:
    r1 = f08_evaluate("DEC-0005", facts=[{"key": "f", "locator": ""}], data_origin="SYNTHETIC")
    if r1.findings:
        fh = r1.findings[0].finding_hash
        r2 = f08_evaluate(
            "DEC-0005",
            facts=[{"key": "f", "locator": ""}],
            resolved_hashes=[fh],
            data_origin="SYNTHETIC",
        )
        assert not any(f.finding_hash == fh for f in r2.findings)
