"""Closed movement outcomes, adversarial fixtures and replayable reports."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import cast

import pytest
from pydantic import ValidationError

from capabilities.k13 import (
    AuthorizationKind,
    CaseFacts,
    DocumentKind,
    FieldKey,
    Guarantee,
    Milestone,
    Movement,
    Reason,
    TimeLimit,
)
from capabilities.k13.golden.test_case import PACK, check_scenario, scenario
from capabilities.k13.golden.test_movement_properties import ARRIVAL, AT, CASE, GUARANTEE
from capabilities.k13.registration import INPUT, register, render_report, report_json
from kernel.hashing import domain_hash


def check_reason(index: int) -> None:
    recorded = {
        1: 1,
        2: 15,
        3: 10,
        4: 5,
        6: 6,
        7: 7,
        8: 2,
        9: 3,
        11: 9,
        12: 8,
        13: 13,
        18: 16,
        19: 11,
    }
    reason = (*Reason, Reason.LABEL)[index - 1]
    if index in recorded:
        _, report, _ = scenario(recorded[index])
    else:
        options: dict[int, dict[str, object]] = {
            5: {"route_points": ("OTHER",)},
            10: {"guarantee": GUARANTEE.model_copy(update={"guarantor": None})},
            14: storage_facts(planned_exit=Movement.NONE),
            15: {"carrier_authorization": "SYN-OTHER"},
            20: {"unverified": (FieldKey.DOCUMENT_SEALS,)},
            21: {"upstream_present": False},
            22: {"synthetic": False},
        }
        facts = options.get(index, {})
        pack = PACK
        if index == 16:
            duplicate = PACK.rules[0].model_copy(update={"rule_id": "SYN-CONFLICT"})
            pack = PACK.model_copy(update={"rules": (*PACK.rules, duplicate)})
        elif index == 22:
            use = PACK.rules[0].model_copy(update={"label": "SECONDARY"})
            pack = PACK.model_copy(update={"rules": (use,)})
            facts = {}
        report, _ = register(CASE.model_copy(update=facts), AT, None if index == 17 else pack)
    if index == 16:
        assert len(report.checks) == 2
    assert reason in report.reasons and report.decision == reason.decision


def storage_facts(**overrides: object) -> dict[str, object]:
    return {
        "movement": Movement.BONDED_STORAGE,
        "warehouse_holder": "SYN Warehouse",
        "warehouse_authorization": "SYN-W-1",
        "planned_exit": Movement.BONDED_EXIT,
        "documents": (CASE.documents[0].model_copy(update={"kind": DocumentKind.WAREHOUSE}),),
        "authorizations": (
            CASE.authorizations[0].model_copy(
                update={
                    "kind": AuthorizationKind.WAREHOUSE,
                    "holder": "SYN Warehouse",
                    "number": "SYN-W-1",
                }
            ),
        ),
        **overrides,
    }


def adversarial(index: int) -> None:
    if index in {1, 2, 8, 9, 10}:
        checks: dict[int, dict[str, object]] = {
            1: {"amount": "-0.01"},
            2: {"valid_until": GUARANTEE.valid_from - timedelta(days=1)},
            8: {"amount": "NaN"},
            9: {"currency": "US"},
            10: {"amount": "0.0000000000001"},
        }
        with pytest.raises(ValidationError):
            Guarantee.model_validate({**GUARANTEE.model_dump(), **checks[index]})
        return
    if index == 11:
        with pytest.raises(ValidationError):
            Milestone.model_validate(
                {"fact_id": "arrival", "day": AT.date(), "instant": "2000-01-07T00:00:00"}
            )
        return
    if index == 12:
        with pytest.raises(ValidationError):
            TimeLimit.model_validate({"amount": -1, "unit": "HOURS"})
        return
    if index == 13:
        data = CASE.model_dump()
        with pytest.raises(ValidationError, match="duplicate movement operand"):
            CaseFacts.model_validate({**data, "operands": data["operands"] + data["operands"]})
        return
    cases: dict[int, tuple[dict[str, object], Reason]] = {
        3: ({"document_seals": ("SYN-SEAL-1",) * 2}, Reason.SEALS),
        4: ({"container_seals": ("SYN-SEAL-1",) * 2}, Reason.SEALS),
        5: ({"document_seals": ("SYN-SEAІ-1",)}, Reason.SEALS),
        6: ({"containers": ("SYN-C1", "SYN-C2")}, Reason.SEALS),
        7: ({"document_seals": (), "container_seals": ()}, Reason.SEALS),
        14: ({"arrival": CASE.departure}, Reason.MET),
        15: ({"guarantee": GUARANTEE.model_copy(update={"scope": None})}, Reason.SCOPE),
        16: ({"operands": (CASE.operands[0],)}, Reason.FACT),
        17: (
            {
                "operands": (
                    CASE.operands[0],
                    CASE.operands[1].model_copy(update={"currency": "EUR"}),
                )
            },
            Reason.CURRENCY,
        ),
        18: ({"carrier_authorization": "SYN-T-і"}, Reason.AUTH),
        19: ({"authorizations": ()}, Reason.FACT),
        20: ({"movement": Movement.NONE, "movement_fact_id": None}, Reason.MOVEMENT),
    }
    updates, expected = cases[index]
    if index == 14:
        before = AT - timedelta(hours=1)
        updates = {"arrival": Milestone(fact_id=ARRIVAL.fact_id, day=before.date(), instant=before)}
        expected = Reason.TIME
    report, _ = register(CASE.model_copy(update=updates), AT, PACK)
    assert report.decision == expected.decision and expected in report.reasons


def replay(index: int) -> None:
    number = (1, 2, 3, 5, 7, 9, 10, 13, 15, 17)[index - 1]
    record, report, proof = scenario(number)
    inputs = dict(cast(dict[str, object], record["inputs"]))
    inputs.pop("evaluation_time")
    restored = INPUT.validate_json(INPUT.dump_json(INPUT.validate_python(inputs)))
    again, reconstruction = register(restored, report.evaluated_at, PACK)
    assert again == report and proof == reconstruction
    assert proof["output_hash"] == domain_hash("ctc/payload/v1", report_json(again))
    if number == 15:
        assert proof["pack_version"] is None and proof["rule_ids"] == []


def interface(index: int) -> None:
    if index <= 9:
        number = (1, 2, 3, 5, 8, 9, 11, 13, 15)[index - 1]
        record, report, _ = scenario(number)
        html = render_report(report)
        assert str(record["outcome"]) in html and "Movement checklist" in html
        assert all(reason.value in html for reason in report.reasons)
        assert all(
            word not in html.casefold()
            for word in ("split movement", "shorten", "adjust guarantee")
        )
        return
    if index == 10:
        _, report, _ = scenario(2)
        assert report.guarantee is not None and report.guarantee.required == Decimal(25)
        assert [operand.subtotal for operand in report.guarantee.steps] == [
            Decimal(10),
            Decimal(20),
            Decimal(25),
        ]
        assert "Guarantee calculation" in render_report(report)
    elif index == 11:
        unsafe = CASE.operands[0].model_copy(update={"fact_id": "<unsafe>"})
        report, _ = register(
            CASE.model_copy(update={"operands": (unsafe, CASE.operands[1])}), AT, PACK
        )
        assert "&lt;unsafe&gt;" in render_report(report) and "<unsafe>" not in render_report(report)
    else:
        facts = CASE.model_copy(update={"movement": Movement.NONE, "synthetic": False})
        first, proof = register(facts, AT, PACK)
        second, no_pack = register(facts, AT, None)
        assert first == second and proof == no_pack
        assert "Guarantee calculation" not in render_report(first)


@pytest.mark.fast
def test_t_k13_0001() -> None:
    """
    id: T-K13-0001
    title: All movement conditions met
    purpose: All movement conditions met
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(1)


@pytest.mark.fast
def test_t_k13_0002() -> None:
    """
    id: T-K13-0002
    title: Insufficient guarantee
    purpose: Insufficient guarantee
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S02
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(2)


@pytest.mark.fast
def test_t_k13_0003() -> None:
    """
    id: T-K13-0003
    title: Missing validity buffer
    purpose: Missing validity buffer
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S03
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(3)


@pytest.mark.fast
def test_t_k13_0004() -> None:
    """
    id: T-K13-0004
    title: Inclusive validity buffer
    purpose: Inclusive validity buffer
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S04
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(4)


@pytest.mark.fast
def test_t_k13_0005() -> None:
    """
    id: T-K13-0005
    title: Office pair excluded
    purpose: Office pair excluded
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S05
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(5)


@pytest.mark.fast
def test_t_k13_0006() -> None:
    """
    id: T-K13-0006
    title: Prohibited goods range
    purpose: Prohibited goods range
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S06
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(6)


@pytest.mark.fast
def test_t_k13_0007() -> None:
    """
    id: T-K13-0007
    title: Excess transit duration
    purpose: Excess transit duration
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S07
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(7)


@pytest.mark.fast
def test_t_k13_0008() -> None:
    """
    id: T-K13-0008
    title: Seal mismatch
    purpose: Seal mismatch
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S08
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(8)


@pytest.mark.fast
def test_t_k13_0009() -> None:
    """
    id: T-K13-0009
    title: Guarantee currency mismatch
    purpose: Guarantee currency mismatch
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S09
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(9)


@pytest.mark.fast
def test_t_k13_0010() -> None:
    """
    id: T-K13-0010
    title: Transit document missing
    purpose: Transit document missing
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S10
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(10)


@pytest.mark.fast
def test_t_k13_0011() -> None:
    """
    id: T-K13-0011
    title: Date-only facts with hour limit
    purpose: Date-only facts with hour limit
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S11
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(11)


@pytest.mark.fast
def test_t_k13_0012() -> None:
    """
    id: T-K13-0012
    title: Unverified waiver ignored
    purpose: Unverified waiver ignored
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S12
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(12)


@pytest.mark.fast
def test_t_k13_0013() -> None:
    """
    id: T-K13-0013
    title: Excess bonded storage
    purpose: Excess bonded storage
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(13)


@pytest.mark.fast
def test_t_k13_0014() -> None:
    """
    id: T-K13-0014
    title: Look-alike seal number
    purpose: Look-alike seal number
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S14
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(14)


@pytest.mark.fast
def test_t_k13_0015() -> None:
    """
    id: T-K13-0015
    title: Ordinary clearance
    purpose: Ordinary clearance
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S15
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(15)


@pytest.mark.fast
def test_t_k13_0016() -> None:
    """
    id: T-K13-0016
    title: Unverified movement type
    purpose: Unverified movement type
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S16
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(16)


@pytest.mark.fast
def test_t_k13_0017() -> None:
    """
    id: T-K13-0017
    title: Formula operand currency mismatch
    purpose: Formula operand currency mismatch
    level: fast
    requirement: P17-T07, Part 5 K13, K13-S17
    input: Recorded synthetic case or validated synthetic fixture
    expected: The outcome and required reason agree with the recorded case
    risk: RSK-P-01
    capability: K13
    """
    check_scenario(17)


@pytest.mark.fast
def test_t_k13_0101() -> None:
    """
    id: T-K13-0101
    title: All conditions met
    purpose: All conditions met
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(1)


@pytest.mark.fast
def test_t_k13_0102() -> None:
    """
    id: T-K13-0102
    title: Movement checks do not apply
    purpose: Movement checks do not apply
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(2)


@pytest.mark.fast
def test_t_k13_0103() -> None:
    """
    id: T-K13-0103
    title: Missing document
    purpose: Missing document
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(3)


@pytest.mark.fast
def test_t_k13_0104() -> None:
    """
    id: T-K13-0104
    title: Unpermitted office pair
    purpose: Unpermitted office pair
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(4)


@pytest.mark.fast
def test_t_k13_0105() -> None:
    """
    id: T-K13-0105
    title: Unpermitted route point
    purpose: Unpermitted route point
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(5)


@pytest.mark.fast
def test_t_k13_0106() -> None:
    """
    id: T-K13-0106
    title: Prohibited goods
    purpose: Prohibited goods
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(6)


@pytest.mark.fast
def test_t_k13_0107() -> None:
    """
    id: T-K13-0107
    title: Transit duration exceeded
    purpose: Transit duration exceeded
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(7)


@pytest.mark.fast
def test_t_k13_0108() -> None:
    """
    id: T-K13-0108
    title: Insufficient guarantee
    purpose: Insufficient guarantee
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(8)


@pytest.mark.fast
def test_t_k13_0109() -> None:
    """
    id: T-K13-0109
    title: Invalid guarantee period
    purpose: Invalid guarantee period
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(9)


@pytest.mark.fast
def test_t_k13_0110() -> None:
    """
    id: T-K13-0110
    title: Missing guarantee scope
    purpose: Missing guarantee scope
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(10)


@pytest.mark.fast
def test_t_k13_0111() -> None:
    """
    id: T-K13-0111
    title: Currency review
    purpose: Currency review
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(11)


@pytest.mark.fast
def test_t_k13_0112() -> None:
    """
    id: T-K13-0112
    title: Seals differ
    purpose: Seals differ
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(12)


@pytest.mark.fast
def test_t_k13_0113() -> None:
    """
    id: T-K13-0113
    title: Bonded storage exceeded
    purpose: Bonded storage exceeded
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(13)


@pytest.mark.fast
def test_t_k13_0114() -> None:
    """
    id: T-K13-0114
    title: Unpermitted bonded exit
    purpose: Unpermitted bonded exit
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(14)


@pytest.mark.fast
def test_t_k13_0115() -> None:
    """
    id: T-K13-0115
    title: Authorization conflict
    purpose: Authorization conflict
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(15)


@pytest.mark.fast
def test_t_k13_0116() -> None:
    """
    id: T-K13-0116
    title: Conflicting movement rules
    purpose: Conflicting movement rules
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(16)


@pytest.mark.fast
def test_t_k13_0117() -> None:
    """
    id: T-K13-0117
    title: Movement rules unavailable
    purpose: Movement rules unavailable
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(17)


@pytest.mark.fast
def test_t_k13_0118() -> None:
    """
    id: T-K13-0118
    title: Movement unknown
    purpose: Movement unknown
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(18)


@pytest.mark.fast
def test_t_k13_0119() -> None:
    """
    id: T-K13-0119
    title: Insufficient time precision
    purpose: Insufficient time precision
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(19)


@pytest.mark.fast
def test_t_k13_0120() -> None:
    """
    id: T-K13-0120
    title: Unverified fact
    purpose: Unverified fact
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(20)


@pytest.mark.fast
def test_t_k13_0121() -> None:
    """
    id: T-K13-0121
    title: Canonical intake unavailable
    purpose: Canonical intake unavailable
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(21)


@pytest.mark.fast
def test_t_k13_0122() -> None:
    """
    id: T-K13-0122
    title: Weak movement rule label
    purpose: Weak movement rule label
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The closed reason maps to its prescribed outcome
    risk: RSK-P-01
    capability: K13
    """
    check_reason(22)


@pytest.mark.fast
def test_t_k13_0301() -> None:
    """
    id: T-K13-0301
    title: Negative guarantee
    purpose: Negative guarantee
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(1)


@pytest.mark.fast
def test_t_k13_0302() -> None:
    """
    id: T-K13-0302
    title: Reversed guarantee interval
    purpose: Reversed guarantee interval
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(2)


@pytest.mark.fast
def test_t_k13_0303() -> None:
    """
    id: T-K13-0303
    title: Duplicate declared seal
    purpose: Duplicate declared seal
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(3)


@pytest.mark.fast
def test_t_k13_0304() -> None:
    """
    id: T-K13-0304
    title: Duplicate recorded seal
    purpose: Duplicate recorded seal
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(4)


@pytest.mark.fast
def test_t_k13_0305() -> None:
    """
    id: T-K13-0305
    title: Look-alike seal
    purpose: Look-alike seal
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(5)


@pytest.mark.fast
def test_t_k13_0306() -> None:
    """
    id: T-K13-0306
    title: Container count mismatch
    purpose: Container count mismatch
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(6)


@pytest.mark.fast
def test_t_k13_0307() -> None:
    """
    id: T-K13-0307
    title: Missing seals
    purpose: Missing seals
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(7)


@pytest.mark.fast
def test_t_k13_0308() -> None:
    """
    id: T-K13-0308
    title: Nonfinite guarantee
    purpose: Nonfinite guarantee
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(8)


@pytest.mark.fast
def test_t_k13_0309() -> None:
    """
    id: T-K13-0309
    title: Malformed currency
    purpose: Malformed currency
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(9)


@pytest.mark.fast
def test_t_k13_0310() -> None:
    """
    id: T-K13-0310
    title: Excess input precision
    purpose: Excess input precision
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(10)


@pytest.mark.fast
def test_t_k13_0311() -> None:
    """
    id: T-K13-0311
    title: Unqualified arrival time
    purpose: Unqualified arrival time
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(11)


@pytest.mark.fast
def test_t_k13_0312() -> None:
    """
    id: T-K13-0312
    title: Negative time limit
    purpose: Negative time limit
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(12)


@pytest.mark.fast
def test_t_k13_0313() -> None:
    """
    id: T-K13-0313
    title: Repeated formula operand
    purpose: Repeated formula operand
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(13)


@pytest.mark.fast
def test_t_k13_0314() -> None:
    """
    id: T-K13-0314
    title: Reversed movement chronology
    purpose: Reversed movement chronology
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(14)


@pytest.mark.fast
def test_t_k13_0315() -> None:
    """
    id: T-K13-0315
    title: Missing guarantee scope
    purpose: Missing guarantee scope
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(15)


@pytest.mark.fast
def test_t_k13_0316() -> None:
    """
    id: T-K13-0316
    title: Missing formula operand
    purpose: Missing formula operand
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(16)


@pytest.mark.fast
def test_t_k13_0317() -> None:
    """
    id: T-K13-0317
    title: Second operand currency mismatch
    purpose: Second operand currency mismatch
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(17)


@pytest.mark.fast
def test_t_k13_0318() -> None:
    """
    id: T-K13-0318
    title: Look-alike authorization number
    purpose: Look-alike authorization number
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(18)


@pytest.mark.fast
def test_t_k13_0319() -> None:
    """
    id: T-K13-0319
    title: Missing held authorization
    purpose: Missing held authorization
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(19)


@pytest.mark.fast
def test_t_k13_0320() -> None:
    """
    id: T-K13-0320
    title: Ordinary movement lacks citation
    purpose: Ordinary movement lacks citation
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Invalid or incomplete facts cannot support clearance
    risk: RSK-P-01
    capability: K13
    """
    adversarial(20)


@pytest.mark.fast
def test_t_k13_0401() -> None:
    """
    id: T-K13-0401
    title: Movement replay sample 01
    purpose: Movement replay sample 01
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The restored inputs produce the same evidence commitment
    risk: RSK-P-01
    capability: K13
    """
    replay(1)


@pytest.mark.fast
def test_t_k13_0402() -> None:
    """
    id: T-K13-0402
    title: Movement replay sample 02
    purpose: Movement replay sample 02
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The restored inputs produce the same evidence commitment
    risk: RSK-P-01
    capability: K13
    """
    replay(2)


@pytest.mark.fast
def test_t_k13_0403() -> None:
    """
    id: T-K13-0403
    title: Movement replay sample 03
    purpose: Movement replay sample 03
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The restored inputs produce the same evidence commitment
    risk: RSK-P-01
    capability: K13
    """
    replay(3)


@pytest.mark.fast
def test_t_k13_0404() -> None:
    """
    id: T-K13-0404
    title: Movement replay sample 04
    purpose: Movement replay sample 04
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The restored inputs produce the same evidence commitment
    risk: RSK-P-01
    capability: K13
    """
    replay(4)


@pytest.mark.fast
def test_t_k13_0405() -> None:
    """
    id: T-K13-0405
    title: Movement replay sample 05
    purpose: Movement replay sample 05
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The restored inputs produce the same evidence commitment
    risk: RSK-P-01
    capability: K13
    """
    replay(5)


@pytest.mark.fast
def test_t_k13_0406() -> None:
    """
    id: T-K13-0406
    title: Movement replay sample 06
    purpose: Movement replay sample 06
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The restored inputs produce the same evidence commitment
    risk: RSK-P-01
    capability: K13
    """
    replay(6)


@pytest.mark.fast
def test_t_k13_0407() -> None:
    """
    id: T-K13-0407
    title: Movement replay sample 07
    purpose: Movement replay sample 07
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The restored inputs produce the same evidence commitment
    risk: RSK-P-01
    capability: K13
    """
    replay(7)


@pytest.mark.fast
def test_t_k13_0408() -> None:
    """
    id: T-K13-0408
    title: Movement replay sample 08
    purpose: Movement replay sample 08
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The restored inputs produce the same evidence commitment
    risk: RSK-P-01
    capability: K13
    """
    replay(8)


@pytest.mark.fast
def test_t_k13_0409() -> None:
    """
    id: T-K13-0409
    title: Movement replay sample 09
    purpose: Movement replay sample 09
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The restored inputs produce the same evidence commitment
    risk: RSK-P-01
    capability: K13
    """
    replay(9)


@pytest.mark.fast
def test_t_k13_0410() -> None:
    """
    id: T-K13-0410
    title: Movement replay sample 10
    purpose: Movement replay sample 10
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The restored inputs produce the same evidence commitment
    risk: RSK-P-01
    capability: K13
    """
    replay(10)


@pytest.mark.fast
def test_t_k13_0501() -> None:
    """
    id: T-K13-0501
    title: Checklist view sample 01
    purpose: Checklist view sample 01
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view presents the recorded decision and applicable evidence
    risk: RSK-P-01
    capability: K13
    """
    interface(1)


@pytest.mark.fast
def test_t_k13_0502() -> None:
    """
    id: T-K13-0502
    title: Checklist view sample 02
    purpose: Checklist view sample 02
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view presents the recorded decision and applicable evidence
    risk: RSK-P-01
    capability: K13
    """
    interface(2)


@pytest.mark.fast
def test_t_k13_0503() -> None:
    """
    id: T-K13-0503
    title: Checklist view sample 03
    purpose: Checklist view sample 03
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view presents the recorded decision and applicable evidence
    risk: RSK-P-01
    capability: K13
    """
    interface(3)


@pytest.mark.fast
def test_t_k13_0504() -> None:
    """
    id: T-K13-0504
    title: Checklist view sample 04
    purpose: Checklist view sample 04
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view presents the recorded decision and applicable evidence
    risk: RSK-P-01
    capability: K13
    """
    interface(4)


@pytest.mark.fast
def test_t_k13_0505() -> None:
    """
    id: T-K13-0505
    title: Checklist view sample 05
    purpose: Checklist view sample 05
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view presents the recorded decision and applicable evidence
    risk: RSK-P-01
    capability: K13
    """
    interface(5)


@pytest.mark.fast
def test_t_k13_0506() -> None:
    """
    id: T-K13-0506
    title: Checklist view sample 06
    purpose: Checklist view sample 06
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view presents the recorded decision and applicable evidence
    risk: RSK-P-01
    capability: K13
    """
    interface(6)


@pytest.mark.fast
def test_t_k13_0507() -> None:
    """
    id: T-K13-0507
    title: Checklist view sample 07
    purpose: Checklist view sample 07
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view presents the recorded decision and applicable evidence
    risk: RSK-P-01
    capability: K13
    """
    interface(7)


@pytest.mark.fast
def test_t_k13_0508() -> None:
    """
    id: T-K13-0508
    title: Checklist view sample 08
    purpose: Checklist view sample 08
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view presents the recorded decision and applicable evidence
    risk: RSK-P-01
    capability: K13
    """
    interface(8)


@pytest.mark.fast
def test_t_k13_0509() -> None:
    """
    id: T-K13-0509
    title: Checklist view sample 09
    purpose: Checklist view sample 09
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view presents the recorded decision and applicable evidence
    risk: RSK-P-01
    capability: K13
    """
    interface(9)


@pytest.mark.fast
def test_t_k13_0510() -> None:
    """
    id: T-K13-0510
    title: Step-by-step guarantee
    purpose: Step-by-step guarantee
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view presents the recorded decision and applicable evidence
    risk: RSK-P-01
    capability: K13
    """
    interface(10)


@pytest.mark.fast
def test_t_k13_0511() -> None:
    """
    id: T-K13-0511
    title: Escaped evidence references
    purpose: Escaped evidence references
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view presents the recorded decision and applicable evidence
    risk: RSK-P-01
    capability: K13
    """
    interface(11)


@pytest.mark.fast
def test_t_k13_0512() -> None:
    """
    id: T-K13-0512
    title: Ordinary clearance consumes no rules
    purpose: Ordinary clearance consumes no rules
    level: fast
    requirement: P17-T07, Part 5 K13
    input: Recorded synthetic case or validated synthetic fixture
    expected: The view presents the recorded decision and applicable evidence
    risk: RSK-P-01
    capability: K13
    """
    interface(12)
