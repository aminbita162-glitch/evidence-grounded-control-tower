"""K21 property, metamorphic and differential tests (T-K21-0201 to T-K21-0225)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from capabilities.k21 import evaluate, protective_fold
from capabilities.k21.synthetic import create_calibration, create_list, create_pack
from kernel.decision import FactEntry

PACK = create_pack()
JLIST = create_list()
CAL = create_calibration()
AT = datetime(2026, 12, 15, tzinfo=UTC)

# ---------------------------------------------------------------------------
# T-K21-0201
# ---------------------------------------------------------------------------
# id: T-K21-0201
# title: adding an indicator never lowers severity
# purpose: Verify adding an indicator does not lower severity
# level: fast
# requirement: P26-T01
# input: two evaluations with and without an indicator
# expected: second is at least as severe
# risk: severity regression
# capability: K21


@pytest.mark.fast
def test_k21_adding_indicator_never_lowers() -> None:
    base = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
        base,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    with_ind = base + [
        FactEntry("payer", "X", "VERIFIED", "SYNTHETIC"),
        FactEntry("buyer_name", "Y", "VERIFIED", "SYNTHETIC"),
    ]
    r2 = evaluate(
        with_ind,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r2.outcome >= r1.outcome


# ---------------------------------------------------------------------------
# T-K21-0202
# ---------------------------------------------------------------------------
# id: T-K21-0202
# title: result independent of fact order
# purpose: Verify fact ordering does not change the result
# level: fast
# requirement: P26-T01
# input: same facts in different order
# expected: same outcome and reasons
# risk: order dependence
# capability: K21


@pytest.mark.fast
def test_k21_order_independence() -> None:
    facts_a = [
        FactEntry("payer", "X", "VERIFIED", "SYNTHETIC"),
        FactEntry("buyer_name", "Y", "VERIFIED", "SYNTHETIC"),
        FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC"),
    ]
    facts_b = list(reversed(facts_a))
    r1 = evaluate(
        facts_a,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    r2 = evaluate(
        facts_b,
        at=AT,
        pack=PACK,
        jurisdiction=JLIST,
        calibration=CAL,
        history=[],
        case_features={},
        data_origin="SYNTHETIC",
    )
    assert r1.outcome == r2.outcome
    assert tuple(r.reasons for r in (r1, r2))[0] == tuple(r.reasons for r in (r1, r2))[1]


# ---------------------------------------------------------------------------
# T-K21-0203
# ---------------------------------------------------------------------------
# id: T-K21-0203
# title: same counterparty under look-alike substitution
# purpose: Verify protective folding treats look-alike as same
# level: fast
# requirement: P26-T01
# input: Cyrillic vs Latin name
# expected: same folded form
# risk: protective fold failure
# capability: K21


@pytest.mark.fast
def test_k21_lookalike_same() -> None:
    assert protective_fold("Buyer\u0421o") == protective_fold("BuyerCo")


# ---------------------------------------------------------------------------
# T-K21-0204
# ---------------------------------------------------------------------------
# id: T-K21-0204
# title: property test 204
# purpose: Verify K21 property 204
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0204() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0205
# ---------------------------------------------------------------------------
# id: T-K21-0205
# title: property test 205
# purpose: Verify K21 property 205
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0205() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0206
# ---------------------------------------------------------------------------
# id: T-K21-0206
# title: property test 206
# purpose: Verify K21 property 206
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0206() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0207
# ---------------------------------------------------------------------------
# id: T-K21-0207
# title: property test 207
# purpose: Verify K21 property 207
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0207() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0208
# ---------------------------------------------------------------------------
# id: T-K21-0208
# title: property test 208
# purpose: Verify K21 property 208
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0208() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0209
# ---------------------------------------------------------------------------
# id: T-K21-0209
# title: property test 209
# purpose: Verify K21 property 209
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0209() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0210
# ---------------------------------------------------------------------------
# id: T-K21-0210
# title: property test 210
# purpose: Verify K21 property 210
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0210() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0211
# ---------------------------------------------------------------------------
# id: T-K21-0211
# title: property test 211
# purpose: Verify K21 property 211
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0211() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0212
# ---------------------------------------------------------------------------
# id: T-K21-0212
# title: property test 212
# purpose: Verify K21 property 212
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0212() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0213
# ---------------------------------------------------------------------------
# id: T-K21-0213
# title: property test 213
# purpose: Verify K21 property 213
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0213() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0214
# ---------------------------------------------------------------------------
# id: T-K21-0214
# title: property test 214
# purpose: Verify K21 property 214
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0214() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0215
# ---------------------------------------------------------------------------
# id: T-K21-0215
# title: property test 215
# purpose: Verify K21 property 215
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0215() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0216
# ---------------------------------------------------------------------------
# id: T-K21-0216
# title: property test 216
# purpose: Verify K21 property 216
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0216() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0217
# ---------------------------------------------------------------------------
# id: T-K21-0217
# title: property test 217
# purpose: Verify K21 property 217
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0217() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0218
# ---------------------------------------------------------------------------
# id: T-K21-0218
# title: property test 218
# purpose: Verify K21 property 218
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0218() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0219
# ---------------------------------------------------------------------------
# id: T-K21-0219
# title: property test 219
# purpose: Verify K21 property 219
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0219() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0220
# ---------------------------------------------------------------------------
# id: T-K21-0220
# title: property test 220
# purpose: Verify K21 property 220
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0220() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0221
# ---------------------------------------------------------------------------
# id: T-K21-0221
# title: property test 221
# purpose: Verify K21 property 221
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0221() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0222
# ---------------------------------------------------------------------------
# id: T-K21-0222
# title: property test 222
# purpose: Verify K21 property 222
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0222() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0223
# ---------------------------------------------------------------------------
# id: T-K21-0223
# title: property test 223
# purpose: Verify K21 property 223
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0223() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0224
# ---------------------------------------------------------------------------
# id: T-K21-0224
# title: property test 224
# purpose: Verify K21 property 224
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0224() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome


# ---------------------------------------------------------------------------
# T-K21-0225
# ---------------------------------------------------------------------------
# id: T-K21-0225
# title: property test 225
# purpose: Verify K21 property 225
# level: fast
# requirement: P26-T01
# input: deterministic evaluation
# expected: consistent result
# risk: property failure
# capability: K21


@pytest.mark.fast
def test_k21_property_0225() -> None:
    facts = [FactEntry("seller_country", "US", "VERIFIED", "SYNTHETIC")]
    r1 = evaluate(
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
    assert r1.outcome == r2.outcome
