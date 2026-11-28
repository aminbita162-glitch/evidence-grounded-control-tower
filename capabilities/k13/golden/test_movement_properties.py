"""Reference comparisons for transit duration and exact guarantee arithmetic."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import pytest

from capabilities.k13 import (
    Authorization,
    AuthorizationKind,
    CaseFacts,
    Document,
    DocumentKind,
    Guarantee,
    Milestone,
    MoneyFact,
    Movement,
    MovementPack,
    Reason,
    TimeLimit,
    TimeUnit,
    evaluate,
)

pytestmark = pytest.mark.fast
AT = datetime(2000, 1, 7, tzinfo=UTC)
DEPARTURE = Milestone(fact_id="dep-1", day=AT.date(), instant=AT)
ARRIVAL = Milestone(
    fact_id="arr-1", day=AT.date() + timedelta(days=1), instant=AT + timedelta(days=1)
)
PACK = MovementPack.model_validate_json(
    (Path(__file__).resolve().parents[1] / "packs/movements.json").read_text(encoding="utf-8")
)
GUARANTEE = Guarantee(
    fact_id="guarantee-1",
    number="SYN-G-1",
    amount=Decimal(25),
    currency="USD",
    valid_from=DEPARTURE.day,
    valid_until=ARRIVAL.day + timedelta(days=1),
    guarantor="SYN Guarantor",
    scope="SYN Transit",
)
AUTH = Authorization(
    kind=AuthorizationKind.CARRIER,
    fact_id="credential-1",
    number="SYN-T-1",
    holder="SYN Carrier",
    verified=True,
)
CASE = CaseFacts(
    upstream_present=True,
    movement=Movement.TRANSIT,
    movement_verified=True,
    movement_fact_id="movement-1",
    documents=(
        Document(fact_id="doc-transit-1", kind=DocumentKind.TRANSIT, verified=True),
        Document(fact_id="doc-guarantee-1", kind=DocumentKind.GUARANTEE, verified=True),
    ),
    origin="SYN-ORIGIN",
    destination="SYN-DESTINATION",
    route_points=("SYN-POINT",),
    carrier=AUTH.holder,
    carrier_authorization=AUTH.number,
    departure=DEPARTURE,
    arrival=ARRIVAL,
    document_seals=("SYN-SEAL-1",),
    container_seals=("SYN-SEAL-1",),
    containers=("SYN-CONTAINER-1",),
    goods_codes=("101010",),
    guarantee=GUARANTEE,
    authorizations=(AUTH,),
    operands=(
        MoneyFact(
            key="declared_value",
            fact_id="value-1",
            amount=Decimal(100),
            currency="USD",
            verified=True,
            label="DERIVED",
        ),
        MoneyFact(
            key="duty",
            fact_id="duty-1",
            amount=Decimal(5),
            currency="USD",
            verified=True,
            label="DERIVED",
        ),
    ),
    synthetic=True,
)


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ("0", "0.00001"),
        ("0", "24.999"),
        ("0", "25"),
        ("1", "30"),
        ("24.99", "25"),
        ("25", "25"),
        ("25", "25.001"),
        ("26", "30"),
        ("0.001", "100"),
        ("100", "1000"),
    ],
    ids=[f"T-K13-{n:04d}" for n in range(201, 211)],
)
def test_guarantee_amount_is_monotonic(first: str, second: str) -> None:
    old, new = (
        evaluate(
            CASE.model_copy(
                update={"guarantee": GUARANTEE.model_copy(update={"amount": Decimal(amount)})}
            ),
            PACK,
            AT,
        )
        for amount in (first, second)
    )
    if new.decision > old.decision or (Reason.AMOUNT in new.reasons) != (
        Decimal(second) < Decimal(25)
    ):
        pytest.fail("increasing the guarantee worsened the decision")


@pytest.mark.parametrize(
    ("hours", "days"),
    [(0, 0), (1, 0), (23, 1), (24, 1), (25, 1), (47, 2), (48, 2), (49, 2)],
    ids=[f"T-K13-{n:04d}" for n in range(211, 219)],
)
def test_limit_units_and_relaxation(hours: int, days: int) -> None:
    arrival_time = DEPARTURE.instant + timedelta(hours=hours) if DEPARTURE.instant else AT
    case = CASE.model_copy(
        update={
            "arrival": Milestone(
                fact_id=ARRIVAL.fact_id, day=arrival_time.date(), instant=arrival_time
            ),
            "guarantee": GUARANTEE.model_copy(
                update={"valid_until": arrival_time.date() + timedelta(days=1)}
            ),
        }
    )
    reports = []
    for quantity, unit in (
        (days * 24, TimeUnit.HOURS),
        (days, TimeUnit.DAYS),
        (days + 1, TimeUnit.DAYS),
    ):
        rule = PACK.rules[0].model_copy(
            update={"time_limit": TimeLimit(amount=quantity, unit=unit)}
        )
        reports.append(evaluate(case, PACK.model_copy(update={"rules": (rule,)}), AT))
    if reports[0].reasons != reports[1].reasons or reports[2].decision > reports[1].decision:
        pytest.fail("limit conversion or relaxation changed its meaning")
    if (Reason.TIME in reports[0].reasons) != (hours > days * 24):
        pytest.fail("time limit disagrees with elapsed-hour reference")


@pytest.mark.parametrize(
    ("start_delta", "end_delta", "shift"),
    [
        (-1, 0, -30),
        (0, 0, 0),
        (0, 1, 7),
        (0, -1, 1),
        (1, 0, -1),
        (-1, -1, 365),
        (1, 1, 30),
        (-1, 1, 700),
    ],
    ids=[f"T-K13-{n:04d}" for n in range(219, 227)],
)
def test_guarantee_interval_matches_reference(start_delta: int, end_delta: int, shift: int) -> None:
    offset = timedelta(days=shift)
    at = AT + offset
    departure = DEPARTURE.model_copy(update={"day": DEPARTURE.day + offset, "instant": at})
    arrival = ARRIVAL.model_copy(
        update={"day": ARRIVAL.day + offset, "instant": at + timedelta(days=1)}
    )
    guarantee = GUARANTEE.model_copy(
        update={
            "valid_from": departure.day + timedelta(days=start_delta),
            "valid_until": arrival.day + timedelta(days=1 + end_delta),
        }
    )
    case = CASE.model_copy(
        update={"departure": departure, "arrival": arrival, "guarantee": guarantee}
    )
    pack = PACK.model_copy(
        update={"valid_from": PACK.valid_from + offset, "valid_until": PACK.valid_until + offset}
    )
    report = evaluate(case, pack, at)
    required_days = {departure.day + timedelta(days=i) for i in range(3)}
    coverage = {
        guarantee.valid_from + timedelta(days=n)
        for n in range((guarantee.valid_until - guarantee.valid_from).days + 1)
    }
    if (Reason.PERIOD not in report.reasons) != (required_days <= coverage):
        pytest.fail("guarantee validity disagrees with independently enumerated days")


@pytest.mark.parametrize(
    ("value", "duty"),
    [
        ("0", "0"),
        ("0.000000000001", "5.05"),
        ("999999999999", "0.000001"),
        ("1.111111111111", "7.256789"),
    ],
    ids=[f"T-K13-{n:04d}" for n in range(227, 231)],
)
def test_formula_matches_fraction_reference(value: str, duty: str) -> None:
    operands = tuple(
        row.model_copy(update={"amount": Decimal(amount)})
        for row, amount in zip(CASE.operands, (value, duty), strict=True)
    )
    report = evaluate(CASE.model_copy(update={"operands": tuple(reversed(operands))}), PACK, AT)
    if report.guarantee is None:
        pytest.fail("guarantee computation missing")
    expected = Fraction(10) + Fraction(value) / 10 + Fraction(duty)
    if Fraction(report.guarantee.required) != expected or len(report.guarantee.steps) != 3:
        pytest.fail("calculated guarantee disagrees with the reference formula")
