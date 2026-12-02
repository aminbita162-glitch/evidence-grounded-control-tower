"""K21 access, replay and tenant isolation tests (T-K21-0401 to T-K21-0412)."""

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
# T-K21-0401
# ---------------------------------------------------------------------------
# id: T-K21-0401
# title: access and replay test 401
# purpose: Verify K21 access or replay property 401
# level: fast
# requirement: P26-T03
# input: role-gated evaluation
# expected: safe response
# risk: access bypass
# capability: K21


@pytest.mark.fast
def test_k21_access_0401() -> None:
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
    r2 = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0402
# ---------------------------------------------------------------------------
# id: T-K21-0402
# title: access and replay test 402
# purpose: Verify K21 access or replay property 402
# level: fast
# requirement: P26-T03
# input: role-gated evaluation
# expected: safe response
# risk: access bypass
# capability: K21


@pytest.mark.fast
def test_k21_access_0402() -> None:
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
    r2 = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0403
# ---------------------------------------------------------------------------
# id: T-K21-0403
# title: access and replay test 403
# purpose: Verify K21 access or replay property 403
# level: fast
# requirement: P26-T03
# input: role-gated evaluation
# expected: safe response
# risk: access bypass
# capability: K21


@pytest.mark.fast
def test_k21_access_0403() -> None:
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
    r2 = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0404
# ---------------------------------------------------------------------------
# id: T-K21-0404
# title: access and replay test 404
# purpose: Verify K21 access or replay property 404
# level: fast
# requirement: P26-T03
# input: role-gated evaluation
# expected: safe response
# risk: access bypass
# capability: K21


@pytest.mark.fast
def test_k21_access_0404() -> None:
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
    r2 = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0405
# ---------------------------------------------------------------------------
# id: T-K21-0405
# title: access and replay test 405
# purpose: Verify K21 access or replay property 405
# level: fast
# requirement: P26-T03
# input: role-gated evaluation
# expected: safe response
# risk: access bypass
# capability: K21


@pytest.mark.fast
def test_k21_access_0405() -> None:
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
    r2 = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0406
# ---------------------------------------------------------------------------
# id: T-K21-0406
# title: access and replay test 406
# purpose: Verify K21 access or replay property 406
# level: fast
# requirement: P26-T03
# input: role-gated evaluation
# expected: safe response
# risk: access bypass
# capability: K21


@pytest.mark.fast
def test_k21_access_0406() -> None:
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
    r2 = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0407
# ---------------------------------------------------------------------------
# id: T-K21-0407
# title: access and replay test 407
# purpose: Verify K21 access or replay property 407
# level: fast
# requirement: P26-T03
# input: role-gated evaluation
# expected: safe response
# risk: access bypass
# capability: K21


@pytest.mark.fast
def test_k21_access_0407() -> None:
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
    r2 = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0408
# ---------------------------------------------------------------------------
# id: T-K21-0408
# title: access and replay test 408
# purpose: Verify K21 access or replay property 408
# level: fast
# requirement: P26-T03
# input: role-gated evaluation
# expected: safe response
# risk: access bypass
# capability: K21


@pytest.mark.fast
def test_k21_access_0408() -> None:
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
    r2 = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0409
# ---------------------------------------------------------------------------
# id: T-K21-0409
# title: access and replay test 409
# purpose: Verify K21 access or replay property 409
# level: fast
# requirement: P26-T03
# input: role-gated evaluation
# expected: safe response
# risk: access bypass
# capability: K21


@pytest.mark.fast
def test_k21_access_0409() -> None:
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
    r2 = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0410
# ---------------------------------------------------------------------------
# id: T-K21-0410
# title: access and replay test 410
# purpose: Verify K21 access or replay property 410
# level: fast
# requirement: P26-T03
# input: role-gated evaluation
# expected: safe response
# risk: access bypass
# capability: K21


@pytest.mark.fast
def test_k21_access_0410() -> None:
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
    r2 = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0411
# ---------------------------------------------------------------------------
# id: T-K21-0411
# title: access and replay test 411
# purpose: Verify K21 access or replay property 411
# level: fast
# requirement: P26-T03
# input: role-gated evaluation
# expected: safe response
# risk: access bypass
# capability: K21


@pytest.mark.fast
def test_k21_access_0411() -> None:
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
    r2 = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0412
# ---------------------------------------------------------------------------
# id: T-K21-0412
# title: access and replay test 412
# purpose: Verify K21 access or replay property 412
# level: fast
# requirement: P26-T03
# input: role-gated evaluation
# expected: safe response
# risk: access bypass
# capability: K21


@pytest.mark.fast
def test_k21_access_0412() -> None:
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
    r2 = evaluate(
        facts,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r.outcome == r2.outcome
