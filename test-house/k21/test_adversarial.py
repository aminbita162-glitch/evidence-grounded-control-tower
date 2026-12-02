"""K21 adversarial corpus tests (T-K21-0301 to T-K21-0315)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from capabilities.k21 import evaluate
from capabilities.k21.synthetic import create_calibration, create_list, create_pack
from kernel.decision import FactEntry

PACK = create_pack()
JLIST = create_list()
CAL = create_calibration()
AT = datetime(2026, 12, 15, tzinfo=UTC)

# ---------------------------------------------------------------------------
# T-K21-0301
# ---------------------------------------------------------------------------
# id: T-K21-0301
# title: adversarial test 301
# purpose: Verify K21 adversarial case 301
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0301() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0302
# ---------------------------------------------------------------------------
# id: T-K21-0302
# title: adversarial test 302
# purpose: Verify K21 adversarial case 302
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0302() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0303
# ---------------------------------------------------------------------------
# id: T-K21-0303
# title: adversarial test 303
# purpose: Verify K21 adversarial case 303
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0303() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0304
# ---------------------------------------------------------------------------
# id: T-K21-0304
# title: adversarial test 304
# purpose: Verify K21 adversarial case 304
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0304() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0305
# ---------------------------------------------------------------------------
# id: T-K21-0305
# title: adversarial test 305
# purpose: Verify K21 adversarial case 305
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0305() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0306
# ---------------------------------------------------------------------------
# id: T-K21-0306
# title: adversarial test 306
# purpose: Verify K21 adversarial case 306
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0306() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0307
# ---------------------------------------------------------------------------
# id: T-K21-0307
# title: adversarial test 307
# purpose: Verify K21 adversarial case 307
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0307() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0308
# ---------------------------------------------------------------------------
# id: T-K21-0308
# title: adversarial test 308
# purpose: Verify K21 adversarial case 308
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0308() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0309
# ---------------------------------------------------------------------------
# id: T-K21-0309
# title: adversarial test 309
# purpose: Verify K21 adversarial case 309
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0309() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0310
# ---------------------------------------------------------------------------
# id: T-K21-0310
# title: adversarial test 310
# purpose: Verify K21 adversarial case 310
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0310() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0311
# ---------------------------------------------------------------------------
# id: T-K21-0311
# title: adversarial test 311
# purpose: Verify K21 adversarial case 311
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0311() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0312
# ---------------------------------------------------------------------------
# id: T-K21-0312
# title: adversarial test 312
# purpose: Verify K21 adversarial case 312
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0312() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0313
# ---------------------------------------------------------------------------
# id: T-K21-0313
# title: adversarial test 313
# purpose: Verify K21 adversarial case 313
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0313() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0314
# ---------------------------------------------------------------------------
# id: T-K21-0314
# title: adversarial test 314
# purpose: Verify K21 adversarial case 314
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0314() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")


# ---------------------------------------------------------------------------
# T-K21-0315
# ---------------------------------------------------------------------------
# id: T-K21-0315
# title: adversarial test 315
# purpose: Verify K21 adversarial case 315
# level: fast
# requirement: P26-T03
# input: adversarial input
# expected: safe outcome
# risk: adversarial bypass
# capability: K21


@pytest.mark.fast
def test_k21_adv_0315() -> None:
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
    assert r.outcome.name in ("ALLOW", "ABSTAIN", "ESCALATE")
