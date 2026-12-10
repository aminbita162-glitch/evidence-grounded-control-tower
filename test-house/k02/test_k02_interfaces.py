"""Credential decisions, malformed inputs, scheduled watch and replay."""

from __future__ import annotations

import asyncio
from datetime import timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from capabilities.k02 import (
    CaseFacts,
    Credential,
    Limit,
    PlannedUse,
    Reason,
    Status,
)
from capabilities.k02.golden.test_case import PACK, check_scenario, scenario
from capabilities.k02.golden.test_credential_properties import AT, CASE, CLEARANCE, GOODS, PERMIT
from capabilities.k02.registration import INPUT, register, render_report, render_watch, report_json
from capabilities.k02.watch import Register, WatchRun, WatchStatus, evaluate_watch, scheduled_watch
from kernel.hashing import domain_hash


def precalculated_reason(number: int) -> None:
    cases = {
        1: (1, Reason.VALID),
        2: (10, Reason.EXPIRING),
        3: (15, Reason.SHARED),
        4: (2, Reason.MISSING),
        5: (3, Reason.EXPIRED),
        6: (5, Reason.SCOPE),
        7: (6, Reason.QUANTITY),
        8: (7, Reason.NOT_ACTIVE),
        9: (8, Reason.HOLDER),
        10: (14, Reason.AUTHORIZATION),
        12: (1, Reason.PACK),
        13: (9, Reason.DATE),
        14: (1, Reason.FACT),
        15: (1, Reason.UPSTREAM),
        16: (1, Reason.LABEL),
    }
    if number == 11:
        newest = PACK.rules[0].model_copy(
            update={
                "rule_id": "SYN-CONFLICT",
                "credential_kind": "SYN-OTHER-PERMIT",
                "exclusive_slot": PERMIT.kind,
            }
        )
        report, _ = register(CASE, AT, PACK.model_copy(update={"rules": (*PACK.rules, newest)}))
        reason = Reason.CONFLICT
    else:
        record, reason = cases[number]
        if number == 12:
            report, _ = register(CASE, AT, None)
        elif number == 14:
            report, _ = register(CASE.model_copy(update={"importer": None}), AT, PACK)
        elif number == 15:
            report, _ = register(CASE.model_copy(update={"upstream_present": False}), AT, PACK)
        elif number == 16:
            report, _ = register(CASE.model_copy(update={"synthetic": False}), AT, PACK)
        else:
            _, report, _ = scenario(record)
    assert reason in report.reasons and report.decision == reason.decision


def adversarial(number: int) -> None:
    row = PERMIT.model_dump(mode="json")
    assert PERMIT.limit is not None and GOODS.quantity is not None
    limit = PERMIT.limit
    if number in {1, 9, 10, 11}:
        limit_fields = limit.model_dump(mode="json")
        invalid: dict[int, dict[str, object]] = {
            1: {"expires": (PERMIT.issued - timedelta(days=1)).isoformat()},
            9: {"issuer": ""},
            10: {"limit": {**limit_fields, "used": "-1"}},
            11: {"limit": {**limit_fields, "maximum": "NaN"}},
        }
        with pytest.raises(ValidationError):
            Credential.model_validate({**row, **invalid[number]})
        return
    if number in {3, 18}:
        data = CASE.model_dump()
        collection = "credentials" if number == 3 else "goods"
        data[collection] = data[collection] * 2
        with pytest.raises(ValidationError, match="duplicate"):
            CaseFacts.model_validate(data)
        return

    authorization = Credential.model_validate(
        {
            **row,
            "fact_id": "auth-1",
            "number": "SYN-REP-1",
            "kind": "AUTHORIZATION",
            "representative": "Broker",
            "limit": None,
        }
    )
    status: dict[int, tuple[dict[str, object], Reason]] = {
        2: ({"issued": AT.date() + timedelta(days=1)}, Reason.EXPIRED),
        4: ({"holder": "Mеru"}, Reason.HOLDER),
        7: ({"status": Status.REVOKED}, Reason.NOT_ACTIVE),
        8: ({"scope": PERMIT.scope.model_copy(update={"routes": ("OTHER",)})}, Reason.SCOPE),
        12: ({"limit": limit.model_copy(update={"used": Decimal(100)})}, Reason.QUANTITY),
        13: (
            {"limit": Limit.model_validate({"basis": "VALUE", "maximum": "10", "unit": "USD"})},
            Reason.FACT,
        ),
        19: ({"label": "SECONDARY"}, Reason.FACT),
        20: ({"limit": limit.model_copy(update={"unit": "kg"})}, Reason.FACT),
    }
    pack = PACK
    if number in status:
        changes, reason = status[number]
        facts = CASE.model_copy(update={"credentials": (PERMIT.model_copy(update=changes),)})
    elif number in {5, 6, 14}:
        if number == 5:
            reverse = authorization.model_copy(
                update={
                    "fact_id": "auth-2",
                    "number": "SYN-REP-2",
                    "holder": "Intermediary",
                    "representative": "Meru",
                }
            )
            forward = authorization.model_copy(update={"representative": "Intermediary"})
            facts = CASE.model_copy(
                update={"declarant": "Broker", "credentials": (PERMIT, forward, reverse)}
            )
            reason = Reason.HOLDER
        else:
            auth = authorization.model_copy(update={"verified": number == 14})
            facts = CASE.model_copy(update={"declarant": "Broker", "credentials": (PERMIT, auth)})
            reason = Reason.AUTHORIZATION if number == 6 else Reason.HOLDER
            if number == 14:
                pack = PACK.model_copy(
                    update={"rules": (PACK.rules[0].model_copy(update={"representation": False}),)}
                )
    else:
        need = PlannedUse(
            tenant_id="foreign" if number == 15 else CASE.tenant_id,
            case_id=CASE.case_id if number == 16 else "case-2",
            credential_fact_id=PERMIT.fact_id,
            amount=Decimal(9),
            unit="each",
            open=number != 17,
        )
        facts = CASE.model_copy(update={"other_needs": (need,)})
        reason = Reason.VALID
    report, _ = register(facts, AT, pack)
    assert report.decision == reason.decision and reason in report.reasons
    if reason == Reason.VALID:
        assert Reason.SHARED not in report.reasons


def replay(number: int) -> None:
    record, report, evidence = scenario(number)
    _, restored, proof = scenario(number)
    assert report == restored and evidence == proof
    assert evidence["output_hash"] == domain_hash("ctc/payload/v1", report_json(report))
    assert report.decision.name == record["outcome"]
    if report.checks:
        assert report.checks[0].rule_ids[0] in str(evidence["rule_ids"])


def interface(number: int) -> None:
    if number <= 8:
        record, report, _ = scenario(number)
        html = render_report(report)
        assert f">{record['outcome']}" in html and "Validity dates" in html
        assert all(reason.value in html for reason in report.reasons)
        assert all(
            word not in html.casefold()
            for word in ("backdate", "substitute holder", "split quantit")
        )
        return
    if number == 9:
        deadline = (AT + timedelta(days=30)).date()
        register_rows = tuple(
            PERMIT.model_copy(
                update={
                    "fact_id": str(i),
                    "number": f"SYN-{i}",
                    "expires": deadline + timedelta(days=i),
                }
            )
            for i in (61, 60, 1, 0)
        )
        watch = evaluate_watch(Register(CASE.tenant_id, register_rows), AT)
        assert [entry.status for entry in watch.items] == [
            WatchStatus.DUE_30,
            WatchStatus.DUE_90,
            WatchStatus.DUE_90,
            WatchStatus.CURRENT,
        ]
        assert "Dependent cases" in render_watch(watch)
    elif number == 10:
        scope = Register(CASE.tenant_id, (PERMIT,))
        records: dict[str, WatchRun] = {}

        async def record_once(run: WatchRun) -> WatchRun:
            return records.setdefault(run.run_id, run)

        first = asyncio.run(scheduled_watch(scope, AT, record_once))
        second = asyncio.run(scheduled_watch(scope, AT, record_once))
        later = asyncio.run(scheduled_watch(scope, AT + timedelta(days=1), record_once))
        assert first == second and first.output_hash != later.output_hash and len(records) == 2
        assert register(CASE, AT, PACK) == register(CASE, AT, PACK)
    elif number == 11:
        dangerous = PERMIT.model_copy(update={"number": "<unsafe>"})
        report, _ = register(CASE.model_copy(update={"credentials": (dangerous,)}), AT, PACK)
        view = render_report(report)
        assert "&lt;unsafe&gt;" in view and "<unsafe>" not in view and "<meter " in view
        assert CLEARANCE.isoformat() in view
    else:
        assert INPUT.validate_json(INPUT.dump_json(CASE)) == CASE
        _, report, _ = scenario(13)
        assert report.verified_authorizations == ("SYN-AUTH-1",)
        _, invalid, _ = scenario(14)
        assert not invalid.verified_authorizations


@pytest.mark.fast
def test_t_k02_0001() -> None:
    """
    id: T-K02-0001
    title: Valid permit
    purpose: Valid permit
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(1)


@pytest.mark.fast
def test_t_k02_0002() -> None:
    """
    id: T-K02-0002
    title: Required permit missing
    purpose: Required permit missing
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(2)


@pytest.mark.fast
def test_t_k02_0003() -> None:
    """
    id: T-K02-0003
    title: Permit expires before clearance
    purpose: Permit expires before clearance
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S03
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(3)


@pytest.mark.fast
def test_t_k02_0004() -> None:
    """
    id: T-K02-0004
    title: Inclusive expiry date
    purpose: Inclusive expiry date
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S04
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(4)


@pytest.mark.fast
def test_t_k02_0005() -> None:
    """
    id: T-K02-0005
    title: Goods outside scope
    purpose: Goods outside scope
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S05
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(5)


@pytest.mark.fast
def test_t_k02_0006() -> None:
    """
    id: T-K02-0006
    title: Insufficient remaining quantity
    purpose: Insufficient remaining quantity
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S06
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(6)


@pytest.mark.fast
def test_t_k02_0007() -> None:
    """
    id: T-K02-0007
    title: Suspended permit
    purpose: Suspended permit
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S07
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(7)


@pytest.mark.fast
def test_t_k02_0008() -> None:
    """
    id: T-K02-0008
    title: Mismatched holder
    purpose: Mismatched holder
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S08
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(8)


@pytest.mark.fast
def test_t_k02_0009() -> None:
    """
    id: T-K02-0009
    title: Unknown clearance date
    purpose: Unknown clearance date
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S09
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(9)


@pytest.mark.fast
def test_t_k02_0010() -> None:
    """
    id: T-K02-0010
    title: Expiry warning
    purpose: Expiry warning
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S10
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(10)


@pytest.mark.fast
def test_t_k02_0011() -> None:
    """
    id: T-K02-0011
    title: Unverified renewal ignored
    purpose: Unverified renewal ignored
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S11
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(11)


@pytest.mark.fast
def test_t_k02_0012() -> None:
    """
    id: T-K02-0012
    title: Register of 200 credentials
    purpose: Register of 200 credentials
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S12
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(12)


@pytest.mark.fast
def test_t_k02_0013() -> None:
    """
    id: T-K02-0013
    title: Verified direct representation
    purpose: Verified direct representation
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(13)


@pytest.mark.fast
def test_t_k02_0014() -> None:
    """
    id: T-K02-0014
    title: Expired authorization
    purpose: Expired authorization
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S14
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(14)


@pytest.mark.fast
def test_t_k02_0015() -> None:
    """
    id: T-K02-0015
    title: Shared quantity observation
    purpose: Shared quantity observation
    level: fast
    requirement: P17-T05, Part 5 K02, K02-S15
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and reason agree with the recorded case
    risk: RSK-P-17
    capability: K02
    """
    check_scenario(15)


@pytest.mark.fast
def test_t_k02_0101() -> None:
    """
    id: T-K02-0101
    title: All requirements satisfied
    purpose: All requirements satisfied
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(1)


@pytest.mark.fast
def test_t_k02_0102() -> None:
    """
    id: T-K02-0102
    title: Expiring soon observation
    purpose: Expiring soon observation
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(2)


@pytest.mark.fast
def test_t_k02_0103() -> None:
    """
    id: T-K02-0103
    title: Shared quantity observation
    purpose: Shared quantity observation
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(3)


@pytest.mark.fast
def test_t_k02_0104() -> None:
    """
    id: T-K02-0104
    title: Missing credential
    purpose: Missing credential
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(4)


@pytest.mark.fast
def test_t_k02_0105() -> None:
    """
    id: T-K02-0105
    title: Invalid dates
    purpose: Invalid dates
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(5)


@pytest.mark.fast
def test_t_k02_0106() -> None:
    """
    id: T-K02-0106
    title: Outside permitted scope
    purpose: Outside permitted scope
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(6)


@pytest.mark.fast
def test_t_k02_0107() -> None:
    """
    id: T-K02-0107
    title: Capacity exceeded
    purpose: Capacity exceeded
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(7)


@pytest.mark.fast
def test_t_k02_0108() -> None:
    """
    id: T-K02-0108
    title: Inactive credential
    purpose: Inactive credential
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(8)


@pytest.mark.fast
def test_t_k02_0109() -> None:
    """
    id: T-K02-0109
    title: Wrong holder
    purpose: Wrong holder
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(9)


@pytest.mark.fast
def test_t_k02_0110() -> None:
    """
    id: T-K02-0110
    title: Invalid direct authorization
    purpose: Invalid direct authorization
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(10)


@pytest.mark.fast
def test_t_k02_0111() -> None:
    """
    id: T-K02-0111
    title: Conflicting requirements
    purpose: Conflicting requirements
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(11)


@pytest.mark.fast
def test_t_k02_0112() -> None:
    """
    id: T-K02-0112
    title: Rule pack unavailable
    purpose: Rule pack unavailable
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(12)


@pytest.mark.fast
def test_t_k02_0113() -> None:
    """
    id: T-K02-0113
    title: Clearance unknown
    purpose: Clearance unknown
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(13)


@pytest.mark.fast
def test_t_k02_0114() -> None:
    """
    id: T-K02-0114
    title: Missing verified input
    purpose: Missing verified input
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(14)


@pytest.mark.fast
def test_t_k02_0115() -> None:
    """
    id: T-K02-0115
    title: Intake unavailable
    purpose: Intake unavailable
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(15)


@pytest.mark.fast
def test_t_k02_0116() -> None:
    """
    id: T-K02-0116
    title: Insufficient rule label
    purpose: Insufficient rule label
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its declared outcome
    risk: RSK-P-17
    capability: K02
    """
    precalculated_reason(16)


@pytest.mark.fast
def test_t_k02_0301() -> None:
    """
    id: T-K02-0301
    title: Expiry precedes issue
    purpose: Expiry precedes issue
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(1)


@pytest.mark.fast
def test_t_k02_0302() -> None:
    """
    id: T-K02-0302
    title: Issue date in the future
    purpose: Issue date in the future
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(2)


@pytest.mark.fast
def test_t_k02_0303() -> None:
    """
    id: T-K02-0303
    title: Duplicate credential
    purpose: Duplicate credential
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(3)


@pytest.mark.fast
def test_t_k02_0304() -> None:
    """
    id: T-K02-0304
    title: Look-alike holder
    purpose: Look-alike holder
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(4)


@pytest.mark.fast
def test_t_k02_0305() -> None:
    """
    id: T-K02-0305
    title: Authorization loop
    purpose: Authorization loop
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(5)


@pytest.mark.fast
def test_t_k02_0306() -> None:
    """
    id: T-K02-0306
    title: Unverified direct authorization
    purpose: Unverified direct authorization
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(6)


@pytest.mark.fast
def test_t_k02_0307() -> None:
    """
    id: T-K02-0307
    title: Revoked credential
    purpose: Revoked credential
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(7)


@pytest.mark.fast
def test_t_k02_0308() -> None:
    """
    id: T-K02-0308
    title: Wrong route
    purpose: Wrong route
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(8)


@pytest.mark.fast
def test_t_k02_0309() -> None:
    """
    id: T-K02-0309
    title: Missing issuer
    purpose: Missing issuer
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(9)


@pytest.mark.fast
def test_t_k02_0310() -> None:
    """
    id: T-K02-0310
    title: Negative usage
    purpose: Negative usage
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(10)


@pytest.mark.fast
def test_t_k02_0311() -> None:
    """
    id: T-K02-0311
    title: Nonfinite capacity
    purpose: Nonfinite capacity
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(11)


@pytest.mark.fast
def test_t_k02_0312() -> None:
    """
    id: T-K02-0312
    title: Consumption exceeds capacity
    purpose: Consumption exceeds capacity
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(12)


@pytest.mark.fast
def test_t_k02_0313() -> None:
    """
    id: T-K02-0313
    title: Value basis unavailable
    purpose: Value basis unavailable
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(13)


@pytest.mark.fast
def test_t_k02_0314() -> None:
    """
    id: T-K02-0314
    title: Representation disallowed
    purpose: Representation disallowed
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(14)


@pytest.mark.fast
def test_t_k02_0315() -> None:
    """
    id: T-K02-0315
    title: Foreign tenant need
    purpose: Foreign tenant need
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(15)


@pytest.mark.fast
def test_t_k02_0316() -> None:
    """
    id: T-K02-0316
    title: Current case need counted once
    purpose: Current case need counted once
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(16)


@pytest.mark.fast
def test_t_k02_0317() -> None:
    """
    id: T-K02-0317
    title: Closed case ignored
    purpose: Closed case ignored
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(17)


@pytest.mark.fast
def test_t_k02_0318() -> None:
    """
    id: T-K02-0318
    title: Duplicate goods facts
    purpose: Duplicate goods facts
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(18)


@pytest.mark.fast
def test_t_k02_0319() -> None:
    """
    id: T-K02-0319
    title: Weak credential label
    purpose: Weak credential label
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(19)


@pytest.mark.fast
def test_t_k02_0320() -> None:
    """
    id: T-K02-0320
    title: Mismatched quantity unit
    purpose: Mismatched quantity unit
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Malformed or out-of-scope data cannot grant clearance
    risk: RSK-P-17
    capability: K02
    """
    adversarial(20)


@pytest.mark.fast
def test_t_k02_0401() -> None:
    """
    id: T-K02-0401
    title: Credential commitment for scenario 01
    purpose: Credential commitment for scenario 01
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Report and evidence agree on replay
    risk: RSK-P-17
    capability: K02
    """
    replay(1)


@pytest.mark.fast
def test_t_k02_0402() -> None:
    """
    id: T-K02-0402
    title: Credential commitment for scenario 02
    purpose: Credential commitment for scenario 02
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Report and evidence agree on replay
    risk: RSK-P-17
    capability: K02
    """
    replay(2)


@pytest.mark.fast
def test_t_k02_0403() -> None:
    """
    id: T-K02-0403
    title: Credential commitment for scenario 03
    purpose: Credential commitment for scenario 03
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Report and evidence agree on replay
    risk: RSK-P-17
    capability: K02
    """
    replay(3)


@pytest.mark.fast
def test_t_k02_0404() -> None:
    """
    id: T-K02-0404
    title: Credential commitment for scenario 04
    purpose: Credential commitment for scenario 04
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Report and evidence agree on replay
    risk: RSK-P-17
    capability: K02
    """
    replay(4)


@pytest.mark.fast
def test_t_k02_0405() -> None:
    """
    id: T-K02-0405
    title: Credential commitment for scenario 05
    purpose: Credential commitment for scenario 05
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Report and evidence agree on replay
    risk: RSK-P-17
    capability: K02
    """
    replay(5)


@pytest.mark.fast
def test_t_k02_0406() -> None:
    """
    id: T-K02-0406
    title: Credential commitment for scenario 06
    purpose: Credential commitment for scenario 06
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Report and evidence agree on replay
    risk: RSK-P-17
    capability: K02
    """
    replay(6)


@pytest.mark.fast
def test_t_k02_0407() -> None:
    """
    id: T-K02-0407
    title: Credential commitment for scenario 07
    purpose: Credential commitment for scenario 07
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Report and evidence agree on replay
    risk: RSK-P-17
    capability: K02
    """
    replay(7)


@pytest.mark.fast
def test_t_k02_0408() -> None:
    """
    id: T-K02-0408
    title: Credential commitment for scenario 08
    purpose: Credential commitment for scenario 08
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Report and evidence agree on replay
    risk: RSK-P-17
    capability: K02
    """
    replay(8)


@pytest.mark.fast
def test_t_k02_0409() -> None:
    """
    id: T-K02-0409
    title: Credential commitment for scenario 09
    purpose: Credential commitment for scenario 09
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Report and evidence agree on replay
    risk: RSK-P-17
    capability: K02
    """
    replay(9)


@pytest.mark.fast
def test_t_k02_0410() -> None:
    """
    id: T-K02-0410
    title: Credential commitment for scenario 10
    purpose: Credential commitment for scenario 10
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Report and evidence agree on replay
    risk: RSK-P-17
    capability: K02
    """
    replay(10)


@pytest.mark.fast
def test_t_k02_0501() -> None:
    """
    id: T-K02-0501
    title: Credential view for scenario 01
    purpose: Credential view for scenario 01
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view or schedule follows the registered report contract
    risk: RSK-P-17
    capability: K02
    """
    interface(1)


@pytest.mark.fast
def test_t_k02_0502() -> None:
    """
    id: T-K02-0502
    title: Credential view for scenario 02
    purpose: Credential view for scenario 02
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view or schedule follows the registered report contract
    risk: RSK-P-17
    capability: K02
    """
    interface(2)


@pytest.mark.fast
def test_t_k02_0503() -> None:
    """
    id: T-K02-0503
    title: Credential view for scenario 03
    purpose: Credential view for scenario 03
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view or schedule follows the registered report contract
    risk: RSK-P-17
    capability: K02
    """
    interface(3)


@pytest.mark.fast
def test_t_k02_0504() -> None:
    """
    id: T-K02-0504
    title: Credential view for scenario 04
    purpose: Credential view for scenario 04
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view or schedule follows the registered report contract
    risk: RSK-P-17
    capability: K02
    """
    interface(4)


@pytest.mark.fast
def test_t_k02_0505() -> None:
    """
    id: T-K02-0505
    title: Credential view for scenario 05
    purpose: Credential view for scenario 05
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view or schedule follows the registered report contract
    risk: RSK-P-17
    capability: K02
    """
    interface(5)


@pytest.mark.fast
def test_t_k02_0506() -> None:
    """
    id: T-K02-0506
    title: Credential view for scenario 06
    purpose: Credential view for scenario 06
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view or schedule follows the registered report contract
    risk: RSK-P-17
    capability: K02
    """
    interface(6)


@pytest.mark.fast
def test_t_k02_0507() -> None:
    """
    id: T-K02-0507
    title: Credential view for scenario 07
    purpose: Credential view for scenario 07
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view or schedule follows the registered report contract
    risk: RSK-P-17
    capability: K02
    """
    interface(7)


@pytest.mark.fast
def test_t_k02_0508() -> None:
    """
    id: T-K02-0508
    title: Credential view for scenario 08
    purpose: Credential view for scenario 08
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view or schedule follows the registered report contract
    risk: RSK-P-17
    capability: K02
    """
    interface(8)


@pytest.mark.fast
def test_t_k02_0509() -> None:
    """
    id: T-K02-0509
    title: Both watch horizons
    purpose: Both watch horizons
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view or schedule follows the registered report contract
    risk: RSK-P-17
    capability: K02
    """
    interface(9)


@pytest.mark.fast
def test_t_k02_0510() -> None:
    """
    id: T-K02-0510
    title: Scheduled watch idempotency
    purpose: Scheduled watch idempotency
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view or schedule follows the registered report contract
    risk: RSK-P-17
    capability: K02
    """
    interface(10)


@pytest.mark.fast
def test_t_k02_0511() -> None:
    """
    id: T-K02-0511
    title: Escaped validity bar
    purpose: Escaped validity bar
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view or schedule follows the registered report contract
    risk: RSK-P-17
    capability: K02
    """
    interface(11)


@pytest.mark.fast
def test_t_k02_0512() -> None:
    """
    id: T-K02-0512
    title: Typed input and authorization evidence
    purpose: Typed input and authorization evidence
    level: fast
    requirement: P17-T05, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view or schedule follows the registered report contract
    risk: RSK-P-17
    capability: K02
    """
    interface(12)


@pytest.mark.fast
def test_t_k02_0513() -> None:
    """
    id: T-K02-0513
    title: Golden replay determinism
    purpose: Golden replay determinism
    level: fast
    requirement: ELEV-12-I10, Part 5 K02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Re-running a golden scenario yields the same report and evidence hash
    risk: RSK-P-17
    capability: K02
    """
    _record, first, first_evidence = scenario(2)
    _again, second, second_evidence = scenario(2)
    if first.decision != second.decision:
        pytest.fail("golden scenario replay changed the decision")
    if set(first.reasons) != set(second.reasons):
        pytest.fail("golden scenario replay changed the reasons")
    if first_evidence["output_hash"] != second_evidence["output_hash"]:
        pytest.fail("golden scenario replay changed the evidence output hash")
