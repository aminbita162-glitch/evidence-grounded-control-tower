"""Closed intervals, quantity conservation and shifted-date credential cases."""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import pytest

from capabilities.k02 import (
    Basis,
    CaseFacts,
    Credential,
    Goods,
    Limit,
    Need,
    Reason,
    RequirementPack,
    Scope,
    Status,
    evaluate,
)
from kernel.types.decision import DecisionValue

pytestmark = pytest.mark.fast
AT = datetime(2000, 1, 7, tzinfo=UTC)
CLEARANCE = date(2000, 1, 15)
PACK = RequirementPack.model_validate_json(
    (Path(__file__).resolve().parents[1] / "packs/requirements.json").read_text(encoding="utf-8")
)
GOODS = Goods(
    fact_id="good-1", category="SYN-CONTROLLED", quantity=Need(amount=Decimal(4), unit="each")
)
PERMIT = Credential(
    fact_id="permit-1",
    kind="SYN-PERMIT",
    number="SYN-123",
    issuer="SYN-ISSUER",
    holder="Meru",
    issued=AT.date(),
    expires=date(2000, 4, 1),
    status=Status.ACTIVE,
    scope=Scope(categories=(GOODS.category,)),
    verified=True,
    limit=Limit(basis=Basis.QUANTITY, maximum=Decimal(10), unit="each"),
)
CASE = CaseFacts(
    tenant_id="tenant-1",
    case_id="case-1",
    upstream_present=True,
    importer="Meru LLC",
    declarant="Meru",
    clearance=CLEARANCE,
    route="SYN-QX",
    regime="SYN-ORDINARY",
    goods=(GOODS,),
    credentials=(PERMIT,),
    synthetic=True,
)


@pytest.mark.parametrize(
    ("clearance_offset", "evaluation_offset"),
    [(left, right) for left in (-1, 0, 7, 8) for right in (-1, 0, 7, 8)],
    ids=[f"T-K02-{i:04d}" for i in range(201, 217)],
)
def test_validity_equals_closed_reference_interval(
    clearance_offset: int, evaluation_offset: int
) -> None:
    issued = AT.date()
    expires = issued + timedelta(days=7)
    permit = PERMIT.model_copy(update={"issued": issued, "expires": expires})
    clearance = issued + timedelta(days=clearance_offset)
    at = AT + timedelta(days=evaluation_offset)
    result = evaluate(
        CASE.model_copy(update={"clearance": clearance, "credentials": (permit,)}), PACK, at
    )
    valid_days = {issued + timedelta(days=i) for i in range(8)}
    expected = clearance in valid_days and at.date() in valid_days
    if permit.valid_on(clearance, at.date()) != expected:
        pytest.fail("date interval differs from independently enumerated dates")
    if (result.decision == DecisionValue.ALLOW) != expected:
        pytest.fail("credential outcome missed the validity interval")


@pytest.mark.parametrize(
    ("maximum", "used", "increase"),
    [
        (10, 0, 1),
        (10, 3, 3),
        (10, 6, 1),
        (10, 7, 3),
        (10, 9, 2),
        (10, 10, 10),
        (0, 0, 1),
        (3, 4, 5),
    ],
    ids=[f"T-K02-{i:04d}" for i in range(217, 225)],
)
def test_usage_never_increases_amount_available(maximum: int, used: int, increase: int) -> None:
    before = Limit(basis=Basis.QUANTITY, maximum=Decimal(maximum), used=Decimal(used), unit="each")
    after = before.model_copy(update={"used": Decimal(used + increase)})
    if after.available() > before.available() or after.available() != max(
        0, maximum - used - increase
    ):
        pytest.fail("remaining quantity violated the reference balance")
    old = evaluate(
        CASE.model_copy(update={"credentials": (PERMIT.model_copy(update={"limit": before}),)}),
        PACK,
        AT,
    )
    new = evaluate(
        CASE.model_copy(update={"credentials": (PERMIT.model_copy(update={"limit": after}),)}),
        PACK,
        AT,
    )
    if new.decision < old.decision or (Reason.QUANTITY in new.reasons) != (after.available() < 4):
        pytest.fail("consumption weakened the credential decision")


@pytest.mark.parametrize(
    ("shift", "expires_after"),
    [(-400, 8), (1, 0), (30, 1), (90, -1), (365, 30), (700, 31)],
    ids=[f"T-K02-{i:04d}" for i in range(225, 231)],
)
def test_date_shift_preserves_outcomes_and_observations(shift: int, expires_after: int) -> None:
    delta = timedelta(days=shift)
    permit = PERMIT.model_copy(update={"expires": CLEARANCE + timedelta(days=expires_after)})
    original = evaluate(CASE.model_copy(update={"credentials": (permit,)}), PACK, AT)
    later_permit = permit.model_copy(
        update={"issued": permit.issued + delta, "expires": permit.expires + delta}
    )
    later_case = CASE.model_copy(
        update={"clearance": CLEARANCE + delta, "credentials": (later_permit,)}
    )
    later_pack = PACK.model_copy(
        update={"valid_from": PACK.valid_from + delta, "valid_until": PACK.valid_until + delta}
    )
    shifted = evaluate(later_case, later_pack, AT + delta)
    if (original.decision, original.reasons) != (shifted.decision, shifted.reasons):
        pytest.fail("changing the date origin changed the findings")
