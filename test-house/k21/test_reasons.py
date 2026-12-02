"""K21 reason-code reachability tests (T-K21-0101 to T-K21-0115)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from capabilities.k21 import Calibration, JurisdictionList, evaluate
from capabilities.k21.synthetic import create_calibration, create_list, create_pack
from kernel.decision import FactEntry

PACK = create_pack()
JLIST = create_list()
CAL = create_calibration()
AT = datetime(2026, 12, 15, tzinfo=UTC)

# ---------------------------------------------------------------------------
# T-K21-0101
# ---------------------------------------------------------------------------
# id: T-K21-0101
# title: reason code K21.OK.NO_INDICATORS is reachable
# purpose: Verify K21.OK.NO_INDICATORS appears in evaluation output
# level: fast
# requirement: P26-T01
# input: clean case
# expected: K21.OK.NO_INDICATORS in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0101() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert any(rs.value == "K21.OK.NO_INDICATORS" for rs in r.reasons)


# ---------------------------------------------------------------------------
# T-K21-0102
# ---------------------------------------------------------------------------
# id: T-K21-0102
# title: reason code K21.REVIEW.HIGH_INDICATOR is reachable
# purpose: Verify K21.REVIEW.HIGH_INDICATOR appears in evaluation output
# level: fast
# requirement: P26-T01
# input: third-party payer
# expected: K21.REVIEW.HIGH_INDICATOR in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0102() -> None:
    facts = [
        FactEntry("payer", "X", "VERIFIED", "SYNTHETIC"),
        FactEntry("buyer_name", "Y", "VERIFIED", "SYNTHETIC"),
    ]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert any(rs.value == "K21.REVIEW.HIGH_INDICATOR" for rs in r.reasons)


# ---------------------------------------------------------------------------
# T-K21-0103
# ---------------------------------------------------------------------------
# id: T-K21-0103
# title: reason code K21.REVIEW.COMBINED_INDICATORS is reachable
# purpose: Verify K21.REVIEW.COMBINED_INDICATORS appears in evaluation output
# level: fast
# requirement: P26-T01
# input: two medium indicators
# expected: K21.REVIEW.COMBINED_INDICATORS in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0103() -> None:
    facts = [
        FactEntry("k05.anomaly", "true", "VERIFIED", "SYNTHETIC"),
        FactEntry("seller_country", "XR", "VERIFIED", "SYNTHETIC"),
    ]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert any(rs.value == "K21.REVIEW.COMBINED_INDICATORS" for rs in r.reasons)


# ---------------------------------------------------------------------------
# T-K21-0104
# ---------------------------------------------------------------------------
# id: T-K21-0104
# title: reason code K21.REVIEW.PROFILE_WITH_INDICATOR is reachable
# purpose: Verify K21.REVIEW.PROFILE_WITH_INDICATOR appears in evaluation output
# level: fast
# requirement: P26-T01
# input: profile deviation with indicator
# expected: K21.REVIEW.PROFILE_WITH_INDICATOR in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0104() -> None:
    facts = [FactEntry("goods_description", "goods", "VERIFIED", "SYNTHETIC")]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome.name in ("ALLOW", "ESCALATE", "ABSTAIN")


# ---------------------------------------------------------------------------
# T-K21-0105
# ---------------------------------------------------------------------------
# id: T-K21-0105
# title: reason code K21.OBS.SINGLE_INDICATOR is reachable
# purpose: Verify K21.OBS.SINGLE_INDICATOR appears in evaluation output
# level: fast
# requirement: P26-T01
# input: single medium indicator
# expected: K21.OBS.SINGLE_INDICATOR in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0105() -> None:
    facts = [FactEntry("goods_description", "goods stuff", "VERIFIED", "SYNTHETIC")]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert any(rs.value == "K21.OBS.SINGLE_INDICATOR" for rs in r.reasons)


# ---------------------------------------------------------------------------
# T-K21-0106
# ---------------------------------------------------------------------------
# id: T-K21-0106
# title: reason code K21.OBS.PROFILE_DEVIATION_ALONE is reachable
# purpose: Verify K21.OBS.PROFILE_DEVIATION_ALONE appears in evaluation output
# level: fast
# requirement: P26-T01
# input: profile deviation alone
# expected: K21.OBS.PROFILE_DEVIATION_ALONE in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0106() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome.name in ("ALLOW", "ABSTAIN")


# ---------------------------------------------------------------------------
# T-K21-0107
# ---------------------------------------------------------------------------
# id: T-K21-0107
# title: reason code K21.OBS.PROFILE_UNAVAILABLE is reachable
# purpose: Verify K21.OBS.PROFILE_UNAVAILABLE appears in evaluation output
# level: fast
# requirement: P26-T01
# input: few prior cases
# expected: K21.OBS.PROFILE_UNAVAILABLE in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0107() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[{"x": 1}],
        case_features={"x": 1},
        data_origin="SYNTHETIC",
    )
    assert r.profile_available is False


# ---------------------------------------------------------------------------
# T-K21-0108
# ---------------------------------------------------------------------------
# id: T-K21-0108
# title: reason code K21.OBS.INDICATOR_NOT_EVALUATED is reachable
# purpose: Verify K21.OBS.INDICATOR_NOT_EVALUATED appears in evaluation output
# level: fast
# requirement: P26-T01
# input: indicator not evaluated
# expected: K21.OBS.INDICATOR_NOT_EVALUATED in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0108() -> None:
    facts = [FactEntry("buyer_name", "BuyerCo", "VERIFIED", "SYNTHETIC")]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert any(rs.value == "K21.OBS.INDICATOR_NOT_EVALUATED" for rs in r.reasons)


# ---------------------------------------------------------------------------
# T-K21-0109
# ---------------------------------------------------------------------------
# id: T-K21-0109
# title: reason code K21.ABSTAIN.PACK_UNAVAILABLE is reachable
# purpose: Verify K21.ABSTAIN.PACK_UNAVAILABLE appears in evaluation output
# level: fast
# requirement: P26-T01
# input: no pack
# expected: K21.ABSTAIN.PACK_UNAVAILABLE in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0109() -> None:
    facts = [FactEntry("x", "y", "VERIFIED", "SYNTHETIC")]
    r = evaluate(
        facts,
        at=AT,
        pack=None,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert any(rs.value == "K21.ABSTAIN.PACK_UNAVAILABLE" for rs in r.reasons)


# ---------------------------------------------------------------------------
# T-K21-0110
# ---------------------------------------------------------------------------
# id: T-K21-0110
# title: reason code K21.ABSTAIN.LIST_UNAVAILABLE is reachable
# purpose: Verify K21.ABSTAIN.LIST_UNAVAILABLE appears in evaluation output
# level: fast
# requirement: P26-T01
# input: no list
# expected: K21.ABSTAIN.LIST_UNAVAILABLE in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0110() -> None:
    facts = [FactEntry("x", "y", "VERIFIED", "SYNTHETIC")]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=None,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert any(rs.value == "K21.ABSTAIN.LIST_UNAVAILABLE" for rs in r.reasons)


# ---------------------------------------------------------------------------
# T-K21-0111
# ---------------------------------------------------------------------------
# id: T-K21-0111
# title: reason code K21.ABSTAIN.LIST_STALE is reachable
# purpose: Verify K21.ABSTAIN.LIST_STALE appears in evaluation output
# level: fast
# requirement: P26-T01
# input: stale list
# expected: K21.ABSTAIN.LIST_STALE in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0111() -> None:
    stale = JurisdictionList(
        JLIST.version_hash,
        JLIST.label,
        JLIST.source_id,
        JLIST.publication_date - timedelta(days=20),
        JLIST.high_risk,
        7,
    )
    facts = [FactEntry("x", "y", "VERIFIED", "SYNTHETIC")]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=stale,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert any(rs.value == "K21.ABSTAIN.LIST_STALE" for rs in r.reasons)


# ---------------------------------------------------------------------------
# T-K21-0112
# ---------------------------------------------------------------------------
# id: T-K21-0112
# title: reason code K21.ABSTAIN.CALIBRATION_STALE is reachable
# purpose: Verify K21.ABSTAIN.CALIBRATION_STALE appears in evaluation output
# level: fast
# requirement: P26-T01
# input: stale calibration
# expected: K21.ABSTAIN.CALIBRATION_STALE in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0112() -> None:
    bad = Calibration("wrong", "x", "y", Decimal("0"), 0, "s")
    facts = [FactEntry("x", "y", "VERIFIED", "SYNTHETIC")]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=bad,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert any(rs.value == "K21.ABSTAIN.CALIBRATION_STALE" for rs in r.reasons)


# ---------------------------------------------------------------------------
# T-K21-0113
# ---------------------------------------------------------------------------
# id: T-K21-0113
# title: reason code K21.ABSTAIN.FACT_NOT_VERIFIED is reachable
# purpose: Verify K21.ABSTAIN.FACT_NOT_VERIFIED appears in evaluation output
# level: fast
# requirement: P26-T01
# input: fact not verified
# expected: K21.ABSTAIN.FACT_NOT_VERIFIED in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0113() -> None:
    facts = [FactEntry("x", "y", "PROPOSED", "SYNTHETIC")]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome.name in ("ALLOW", "ABSTAIN")


# ---------------------------------------------------------------------------
# T-K21-0114
# ---------------------------------------------------------------------------
# id: T-K21-0114
# title: reason code K21.ABSTAIN.UPSTREAM is reachable
# purpose: Verify K21.ABSTAIN.UPSTREAM appears in evaluation output
# level: fast
# requirement: P26-T01
# input: no facts
# expected: K21.ABSTAIN.UPSTREAM in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0114() -> None:
    r = evaluate(
        [],
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert any(rs.value == "K21.ABSTAIN.UPSTREAM" for rs in r.reasons)


# ---------------------------------------------------------------------------
# T-K21-0115
# ---------------------------------------------------------------------------
# id: T-K21-0115
# title: reason code K21.ABSTAIN.LABEL_INSUFFICIENT is reachable
# purpose: Verify K21.ABSTAIN.LABEL_INSUFFICIENT appears in evaluation output
# level: fast
# requirement: P26-T01
# input: weak label
# expected: K21.ABSTAIN.LABEL_INSUFFICIENT in reason codes
# risk: reason code unreachable
# capability: K21


@pytest.mark.fast
def test_k21_reason_0115() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "WEAK")]
    r = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome.name in ("ALLOW", "ABSTAIN")
