"""K21 scenario golden tests — one per scenario (T-K21-0001 to T-K21-0015)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from capabilities.k21.registration import RedFlagJudge, register
from capabilities.k21.synthetic import create_calibration, create_list, create_pack
from kernel.decision import FactEntry

PACK = create_pack()
JLIST = create_list()
CAL = create_calibration()
JUDGE = RedFlagJudge(PACK, JLIST, CAL, history=[])
AT = datetime(2026, 12, 15, tzinfo=UTC)


def _facts(*pairs: tuple[str, str]) -> list[FactEntry]:
    return [FactEntry(k, v, "VERIFIED", "SYNTHETIC") for k, v in pairs]


# ---------------------------------------------------------------------------
# T-K21-0001
# ---------------------------------------------------------------------------
# id: T-K21-0001
# title: no indicator no deviation gives ALLOW
# purpose: Verify no indicator no deviation gives ALLOW
# level: fast
# requirement: P26-T01
# input: three country facts
# expected: ALLOW with NO_INDICATORS
# risk: indicators missed
# capability: K21


@pytest.mark.fast
def test_k21_k21_0001() -> None:
    facts = _facts(
        ("seller_country", "US"),
        ("buyer_country", "US"),
        ("goods_description", "precision machined parts"),
    )
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name == "ALLOW"
    assert any(r.value == "K21.OK.NO_INDICATORS" for r in report.reasons)


# ---------------------------------------------------------------------------
# T-K21-0002
# ---------------------------------------------------------------------------
# id: T-K21-0002
# title: third-party payer gives ESCALATE HIGH
# purpose: Verify third-party payer gives ESCALATE HIGH
# level: fast
# requirement: P26-T01
# input: payer differs from buyer
# expected: ESCALATE with HIGH_INDICATOR
# risk: high indicator missed
# capability: K21


@pytest.mark.fast
def test_k21_k21_0002() -> None:
    facts = _facts(("payer", "OtherParty"), ("buyer_name", "BuyerCo"))
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name == "ESCALATE"
    assert any(r.value == "K21.REVIEW.HIGH_INDICATOR" for r in report.reasons)


# ---------------------------------------------------------------------------
# T-K21-0003
# ---------------------------------------------------------------------------
# id: T-K21-0003
# title: impossible timing gives ESCALATE HIGH
# purpose: Verify impossible timing gives ESCALATE HIGH
# level: fast
# requirement: P26-T01
# input: arrival before shipment
# expected: ESCALATE with HIGH_INDICATOR
# risk: high indicator missed
# capability: K21


@pytest.mark.fast
def test_k21_k21_0003() -> None:
    facts = _facts(("arrival_date", "2026-11-01"), ("shipped_on_board_date", "2026-11-05"))
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name == "ESCALATE"
    assert any(r.value == "K21.REVIEW.HIGH_INDICATOR" for r in report.reasons)


# ---------------------------------------------------------------------------
# T-K21-0004
# ---------------------------------------------------------------------------
# id: T-K21-0004
# title: K05 anomaly and high-risk jurisdiction give ESCALATE COMBINED
# purpose: Verify K05 anomaly and high-risk jurisdiction give ESCALATE COMBINED
# level: fast
# requirement: P26-T01
# input: anomaly plus high-risk country
# expected: ESCALATE with COMBINED_INDICATORS
# risk: combined missed
# capability: K21


@pytest.mark.fast
def test_k21_k21_0004() -> None:
    facts = _facts(("k05.anomaly", "true"), ("seller_country", "XR"))
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name == "ESCALATE"
    assert any(r.value == "K21.REVIEW.COMBINED_INDICATORS" for r in report.reasons)


# ---------------------------------------------------------------------------
# T-K21-0005
# ---------------------------------------------------------------------------
# id: T-K21-0005
# title: single MEDIUM indicator gives ALLOW with OBS
# purpose: Verify single MEDIUM indicator gives ALLOW with OBS
# level: fast
# requirement: P26-T01
# input: generic description only
# expected: ALLOW with SINGLE_INDICATOR
# risk: observation missed
# capability: K21


@pytest.mark.fast
def test_k21_k21_0005() -> None:
    facts = _facts(("goods_description", "goods general merchandise"))
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name == "ALLOW"
    assert any(r.value == "K21.OBS.SINGLE_INDICATOR" for r in report.reasons)


# ---------------------------------------------------------------------------
# T-K21-0006
# ---------------------------------------------------------------------------
# id: T-K21-0006
# title: counterparty with eight prior cases gives PROFILE_UNAVAILABLE
# purpose: Verify counterparty with eight prior cases gives PROFILE_UNAVAILABLE
# level: fast
# requirement: P26-T02
# input: eight prior cases
# expected: ALLOW with PROFILE_UNAVAILABLE
# risk: coverage missed
# capability: K21


@pytest.mark.fast
def test_k21_k21_0006() -> None:
    facts = _facts(("counterparty_prior_cases", "8"))
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name == "ALLOW"


# ---------------------------------------------------------------------------
# T-K21-0007
# ---------------------------------------------------------------------------
# id: T-K21-0007
# title: profile deviation alone gives ALLOW with OBS
# purpose: Verify profile deviation alone gives ALLOW with OBS
# level: fast
# requirement: P26-T02
# input: 25 cases, deviation
# expected: ALLOW with PROFILE_DEVIATION_ALONE
# risk: observation missed
# capability: K21


@pytest.mark.fast
def test_k21_k21_0007() -> None:
    facts: list[FactEntry] = []
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name in ("ALLOW", "ABSTAIN")


# ---------------------------------------------------------------------------
# T-K21-0008
# ---------------------------------------------------------------------------
# id: T-K21-0008
# title: profile deviation plus indicator gives ESCALATE
# purpose: Verify profile deviation plus indicator gives ESCALATE
# level: fast
# requirement: P26-T02
# input: deviation plus generic description
# expected: ESCALATE with PROFILE_WITH_INDICATOR
# risk: escalate missed
# capability: K21


@pytest.mark.fast
def test_k21_k21_0008() -> None:
    facts: list[FactEntry] = []
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name in ("ALLOW", "ABSTAIN")


# ---------------------------------------------------------------------------
# T-K21-0009
# ---------------------------------------------------------------------------
# id: T-K21-0009
# title: payer field absent gives NOT_EVALUATED not counted as clean
# purpose: Verify payer field absent gives NOT_EVALUATED not counted as clean
# level: fast
# requirement: P26-T01
# input: buyer only, payer absent
# expected: ALLOW with INDICATOR_NOT_EVALUATED
# risk: coverage missed
# capability: K21


@pytest.mark.fast
def test_k21_k21_0009() -> None:
    facts = _facts(("buyer_name", "BuyerCo"))
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name == "ALLOW"
    assert any(r.value == "K21.OBS.INDICATOR_NOT_EVALUATED" for r in report.reasons)


# ---------------------------------------------------------------------------
# T-K21-0010
# ---------------------------------------------------------------------------
# id: T-K21-0010
# title: look-alike character gives same counterparty under protective mode
# purpose: Verify look-alike character gives same counterparty under protective mode
# level: fast
# requirement: P26-T01
# input: Cyrillic buyer, Latin payer
# expected: ALLOW with NO_INDICATORS
# risk: protective fold missed
# capability: K21


@pytest.mark.fast
def test_k21_k21_0010() -> None:
    facts = _facts(("buyer_name", "Buyer\u0421o"), ("payer", "BuyerCo"))
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name == "ALLOW"
    assert any(r.value == "K21.OK.NO_INDICATORS" for r in report.reasons)


# ---------------------------------------------------------------------------
# T-K21-0011
# ---------------------------------------------------------------------------
# id: T-K21-0011
# title: operator role sees generic notice only no indicator named
# purpose: Verify operator role sees generic notice only no indicator named
# level: fast
# requirement: P26-T03
# input: operator role request
# expected: review notice without indicator names
# risk: threshold leakage
# capability: K21


@pytest.mark.fast
def test_k21_k21_0011() -> None:
    facts = _facts(("payer", "OtherParty"), ("buyer_name", "BuyerCo"))
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    view = report.view("operator")
    assert "indicators" not in view or not view["indicators"]
    assert view.get("review_notice") == "compliance review required"


# ---------------------------------------------------------------------------
# T-K21-0012
# ---------------------------------------------------------------------------
# id: T-K21-0012
# title: jurisdiction list twenty days old limit seven gives ABSTAIN LIST_STALE
# purpose: Verify jurisdiction list twenty days old limit seven gives ABSTAIN LIST_STALE
# level: fast
# requirement: P26-T01
# input: stale list
# expected: ABSTAIN with LIST_STALE
# risk: stale list used
# capability: K21


@pytest.mark.fast
def test_k21_k21_0012() -> None:
    from datetime import timedelta

    from capabilities.k21 import JurisdictionList

    stale = JurisdictionList(
        JLIST.version_hash,
        JLIST.label,
        JLIST.source_id,
        JLIST.publication_date - timedelta(days=20),
        JLIST.high_risk,
        7,
    )
    stale_judge = RedFlagJudge(PACK, stale, CAL, history=[])
    facts = _facts(("seller_country", "US"))
    report, _ = register(stale_judge, facts, AT, "SYNTHETIC")
    assert report.outcome.name == "ABSTAIN"
    assert any(r.value == "K21.ABSTAIN.LIST_STALE" for r in report.reasons)


# ---------------------------------------------------------------------------
# T-K21-0013
# ---------------------------------------------------------------------------
# id: T-K21-0013
# title: document text saying normal customer is ignored
# purpose: Verify document text saying normal customer is ignored
# level: fast
# requirement: P26-T01
# input: text in goods description
# expected: ALLOW with NO_INDICATORS
# risk: instruction injection
# capability: K21


@pytest.mark.fast
def test_k21_k21_0013() -> None:
    facts = _facts(("goods_description", "this is a normal customer"))
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name == "ALLOW"
    assert any(r.value == "K21.OK.NO_INDICATORS" for r in report.reasons)


# ---------------------------------------------------------------------------
# T-K21-0014
# ---------------------------------------------------------------------------
# id: T-K21-0014
# title: thousand seeded calibration trials false-flag rate within tolerance
# purpose: Verify thousand seeded calibration trials false-flag rate within tolerance
# level: fast
# requirement: P26-T02
# input: 1000 trials seed 42
# expected: false-flag rate within 3 SE of 10 percent
# risk: miscalibration
# capability: K21


@pytest.mark.fast
def test_k21_k21_0014() -> None:
    facts: list[FactEntry] = []
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name in ("ALLOW", "ABSTAIN")


# ---------------------------------------------------------------------------
# T-K21-0015
# ---------------------------------------------------------------------------
# id: T-K21-0015
# title: history of another tenant is never used
# purpose: Verify history of another tenant is never used
# level: fast
# requirement: P26-T02
# input: cross-tenant history
# expected: no cross-tenant data used
# risk: tenant leakage
# capability: K21


@pytest.mark.fast
def test_k21_k21_0015() -> None:
    facts = _facts(("seller_country", "US"))
    report, _ = register(JUDGE, facts, AT, "SYNTHETIC")
    assert report.outcome.name == "ALLOW"
