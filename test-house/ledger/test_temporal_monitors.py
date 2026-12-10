"""Tests for the runtime temporal-logic ledger monitors (ELEV-12 Item 2).

Test IDs: T-LED-0111 to T-LED-0122.
Covers: a clean timeline produces no monitor evidence; ALLOW after an
unresolved HOLD fires a monitor violation and forces ABSTAIN; a Human-Gate
approval resolves the HOLD; sequence gaps, broken hash links and stale
record hashes are detected; cumulative budget exceedance fires; the chain
stays structurally sound with monitor evidence present; a chain without an
attached monitor behaves as before; the pure timeline evaluation reports
every monitor kind.

Spec: ELEV-12 Item 2; Part 3 §3.5.
"""

from __future__ import annotations

import asyncio
import dataclasses

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.monitors import (
    ABSTAIN,
    MONITOR_RECORD_TYPE,
    CaseMonitor,
    attach,
    detach,
)
from kernel.ledger.records import Actor, LedgerRecord, compute_payload_hash
from kernel.ledger.temporal import TimelineEvent, evaluate_timeline
from kernel.ledger.verify import verify_structural

_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")
_REVIEWER = Actor(kind="HUMAN", id="SYN-REVIEWER-001")


def _chain() -> InMemoryCaseChain:
    return InMemoryCaseChain("tenant-a", "case-monitors")


def _records(chain: InMemoryCaseChain) -> list[LedgerRecord]:
    return asyncio.run(chain.list())


def _violation_records(records: list[LedgerRecord]) -> list[LedgerRecord]:
    return [r for r in records if r.record_type == MONITOR_RECORD_TYPE]


# ---------------------------------------------------------------------------
# T-LED-0111
# ---------------------------------------------------------------------------
# id: T-LED-0111
# title: test_T_LED_0111_clean_timeline_no_violations
# purpose: a timeline without violations produces no monitor evidence
# level: fast
# requirement: ELEV-12-I02
# input: a monitored chain with a fact record and an ALLOW decision
# expected: no monitor-violation records exist and no decision is forced
# risk: a clean ledger gains false monitor evidence
# capability: ledger
@pytest.mark.fast
def test_T_LED_0111_clean_timeline_no_violations() -> None:
    """T-LED-0111: a clean timeline produces no monitor evidence."""

    async def _run() -> tuple[InMemoryCaseChain, CaseMonitor]:
        chain = _chain()
        monitor = attach(chain)
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        await chain.append(
            "Decision", _ACTOR, "decision", {"decision": "ALLOW", "reason_codes": []}
        )
        return chain, monitor

    chain, monitor = asyncio.run(_run())
    records = _records(chain)
    assert _violation_records(records) == []
    assert monitor.forced_decision == ""
    assert monitor.findings == []


# ---------------------------------------------------------------------------
# T-LED-0112
# ---------------------------------------------------------------------------
# id: T-LED-0112
# title: test_T_LED_0112_allow_after_unresolved_hold_fires
# purpose: ALLOW after an unresolved HOLD fires a monitor violation
# level: fast
# requirement: ELEV-12-I02
# input: a monitored chain with a HOLD decision followed by an ALLOW decision
# expected: a monitor-violation record is appended and ABSTAIN is forced
# risk: an unresolved HOLD is silently overridden by a later ALLOW
# capability: ledger
@pytest.mark.fast
def test_T_LED_0112_allow_after_unresolved_hold_fires() -> None:
    """T-LED-0112: ALLOW after an unresolved HOLD fires the monitor."""

    async def _run() -> tuple[InMemoryCaseChain, CaseMonitor]:
        chain = _chain()
        monitor = attach(chain)
        await chain.append(
            "Decision", _ACTOR, "decision", {"decision": "HOLD", "reason_codes": ["R1"]}
        )
        await chain.append(
            "Decision", _ACTOR, "decision", {"decision": "ALLOW", "reason_codes": []}
        )
        return chain, monitor

    chain, monitor = asyncio.run(_run())
    records = _records(chain)
    violations = _violation_records(records)
    assert len(violations) == 1
    assert violations[0].stage == "Monitor"
    assert violations[0].actor.kind == "SYSTEM"
    expected_payload = {
        "kind": "allow-after-hold",
        "seq": 2,
        "detail": "ALLOW at seq 2 follows unresolved HOLD at seq 1 without gate evidence",
        "forced_decision": ABSTAIN,
    }
    assert violations[0].payload_hash == compute_payload_hash(expected_payload)
    assert monitor.forced_decision == ABSTAIN
    assert [f.kind for f in monitor.findings] == ["allow-after-hold"]


# ---------------------------------------------------------------------------
# T-LED-0113
# ---------------------------------------------------------------------------
# id: T-LED-0113
# title: test_T_LED_0113_gate_approval_resolves_hold
# purpose: a Human-Gate approval resolves the HOLD so ALLOW stays clean
# level: fast
# requirement: ELEV-12-I02
# input: a monitored chain with HOLD, APPROVE approval and ALLOW records
# expected: no monitor-violation record is appended
# risk: gate evidence is ignored and a legitimate ALLOW is flagged
# capability: ledger
@pytest.mark.fast
def test_T_LED_0113_gate_approval_resolves_hold() -> None:
    """T-LED-0113: gate evidence resolves the HOLD before ALLOW."""

    async def _run() -> tuple[InMemoryCaseChain, CaseMonitor]:
        chain = _chain()
        monitor = attach(chain)
        await chain.append(
            "Decision", _ACTOR, "decision", {"decision": "HOLD", "reason_codes": ["R1"]}
        )
        await chain.append(
            "HumanGate",
            _REVIEWER,
            "approval",
            {"outcome": "APPROVE", "reviewer_id": "SYN-REVIEWER-001"},
        )
        await chain.append(
            "Decision", _ACTOR, "decision", {"decision": "ALLOW", "reason_codes": []}
        )
        return chain, monitor

    chain, monitor = asyncio.run(_run())
    records = _records(chain)
    assert _violation_records(records) == []
    assert monitor.forced_decision == ""


# ---------------------------------------------------------------------------
# T-LED-0114
# ---------------------------------------------------------------------------
# id: T-LED-0114
# title: test_T_LED_0114_sequence_gap_detected
# purpose: the continuity monitor detects a sequence gap in the timeline
# level: fast
# requirement: ELEV-12-I02
# input: a timeline whose second event carries a jumped seq number
# expected: evaluate_timeline reports a sequence-discontinuity finding
# risk: removed evidence leaves an undetected gap in the chain
# capability: ledger
@pytest.mark.fast
def test_T_LED_0114_sequence_gap_detected() -> None:
    """T-LED-0114: a sequence gap is reported as a discontinuity."""

    async def _run() -> list[LedgerRecord]:
        chain = _chain()
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v2"})
        return await chain.list()

    records = asyncio.run(_run())
    tampered = dataclasses.replace(records[1], seq=records[1].seq + 5)
    events = [
        TimelineEvent(record=records[0], payload={"k": "v1"}),
        TimelineEvent(record=tampered, payload={"k": "v2"}),
    ]
    findings = evaluate_timeline(events)
    details = [f.detail for f in findings]
    assert "sequence gap: expected seq 2" in details
    assert {f.kind for f in findings} == {"sequence-discontinuity"}


# ---------------------------------------------------------------------------
# T-LED-0115
# ---------------------------------------------------------------------------
# id: T-LED-0115
# title: test_T_LED_0115_broken_hash_link_detected
# purpose: the continuity monitor detects a broken prev_hash link
# level: fast
# requirement: ELEV-12-I02
# input: a timeline whose second event carries a wrong prev_hash
# expected: evaluate_timeline reports a sequence-discontinuity finding
# risk: a spliced record goes undetected in the chain
# capability: ledger
@pytest.mark.fast
def test_T_LED_0115_broken_hash_link_detected() -> None:
    """T-LED-0115: a broken prev_hash link is reported."""

    async def _run() -> list[LedgerRecord]:
        chain = _chain()
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v2"})
        return await chain.list()

    records = asyncio.run(_run())
    tampered = dataclasses.replace(records[1], prev_hash="f" * 64)
    events = [
        TimelineEvent(record=records[0], payload={"k": "v1"}),
        TimelineEvent(record=tampered, payload={"k": "v2"}),
    ]
    findings = evaluate_timeline(events)
    details = [f.detail for f in findings]
    assert "prev_hash does not link to the previous record" in details
    assert {f.kind for f in findings} == {"sequence-discontinuity"}


# ---------------------------------------------------------------------------
# T-LED-0116
# ---------------------------------------------------------------------------
# id: T-LED-0116
# title: test_T_LED_0116_stale_record_hash_detected
# purpose: the continuity monitor detects a record_hash that no longer re-derives
# level: fast
# requirement: ELEV-12-I02
# input: a timeline whose first event carries a tampered record_hash
# expected: evaluate_timeline reports a sequence-discontinuity finding
# risk: tampered record content stays hidden behind an unchanged hash
# capability: ledger
@pytest.mark.fast
def test_T_LED_0116_stale_record_hash_detected() -> None:
    """T-LED-0116: a stale record_hash is reported."""

    async def _run() -> LedgerRecord:
        chain = _chain()
        return await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})

    record = asyncio.run(_run())
    tampered = dataclasses.replace(record, record_hash="e" * 64)
    events = [TimelineEvent(record=tampered, payload={"k": "v1"})]
    findings = evaluate_timeline(events)
    details = [f.detail for f in findings]
    assert "record_hash does not re-derive from the record content" in details
    assert {f.kind for f in findings} == {"sequence-discontinuity"}


# ---------------------------------------------------------------------------
# T-LED-0117
# ---------------------------------------------------------------------------
# id: T-LED-0117
# title: test_T_LED_0117_budget_exceedance_fires
# purpose: cumulative budget usage past the declared limit fires the monitor
# level: fast
# requirement: ELEV-12-I02
# input: a monitored chain with budget usage records that pass the limit
# expected: a budget-exceedance monitor-violation record is appended
# risk: a case chain spends past its declared budget without evidence
# capability: ledger
@pytest.mark.fast
def test_T_LED_0117_budget_exceedance_fires() -> None:
    """T-LED-0117: budget exceedance fires the monitor and forces ABSTAIN."""

    async def _run() -> tuple[InMemoryCaseChain, CaseMonitor]:
        chain = _chain()
        monitor = attach(chain)
        await chain.append(
            "Budget",
            _ACTOR,
            "budget_usage",
            {"budget_meter": "workflow_steps", "budget_used": 6, "budget_limit": 10},
        )
        await chain.append(
            "Budget",
            _ACTOR,
            "budget_usage",
            {"budget_meter": "workflow_steps", "budget_used": 6, "budget_limit": 10},
        )
        return chain, monitor

    chain, monitor = asyncio.run(_run())
    records = _records(chain)
    violations = _violation_records(records)
    assert len(violations) == 1
    assert monitor.forced_decision == ABSTAIN
    assert [f.kind for f in monitor.findings] == ["budget-exceedance"]
    expected_payload = {
        "kind": "budget-exceedance",
        "seq": 2,
        "detail": "budget meter workflow_steps cumulative usage 12 exceeds limit 10",
        "forced_decision": ABSTAIN,
    }
    assert violations[0].payload_hash == compute_payload_hash(expected_payload)


# ---------------------------------------------------------------------------
# T-LED-0118
# ---------------------------------------------------------------------------
# id: T-LED-0118
# title: test_T_LED_0118_budget_within_limit_stays_clean
# purpose: cumulative budget usage within the declared limit stays clean
# level: fast
# requirement: ELEV-12-I02
# input: a monitored chain with budget usage records inside the limit
# expected: no monitor-violation record is appended
# risk: legitimate budget use is flagged as a violation
# capability: ledger
@pytest.mark.fast
def test_T_LED_0118_budget_within_limit_stays_clean() -> None:
    """T-LED-0118: budget usage within the limit stays clean."""

    async def _run() -> tuple[InMemoryCaseChain, CaseMonitor]:
        chain = _chain()
        monitor = attach(chain)
        await chain.append(
            "Budget",
            _ACTOR,
            "budget_usage",
            {"budget_meter": "workflow_steps", "budget_used": 4, "budget_limit": 10},
        )
        await chain.append(
            "Budget",
            _ACTOR,
            "budget_usage",
            {"budget_meter": "workflow_steps", "budget_used": 6, "budget_limit": 10},
        )
        return chain, monitor

    chain, monitor = asyncio.run(_run())
    records = _records(chain)
    assert _violation_records(records) == []
    assert monitor.forced_decision == ""


# ---------------------------------------------------------------------------
# T-LED-0119
# ---------------------------------------------------------------------------
# id: T-LED-0119
# title: test_T_LED_0119_monitor_evidence_keeps_chain_sound
# purpose: monitor evidence appended on violation keeps the chain sound
# level: fast
# requirement: ELEV-12-I02
# input: a monitored chain that fired an allow-after-hold violation
# expected: the structural check passes over the full record list
# risk: monitor evidence breaks the structural ledger guarantees
# capability: ledger
@pytest.mark.fast
def test_T_LED_0119_monitor_evidence_keeps_chain_sound() -> None:
    """T-LED-0119: monitor evidence keeps the chain structurally sound."""

    async def _run() -> InMemoryCaseChain:
        chain = _chain()
        attach(chain)
        await chain.append("Decision", _ACTOR, "decision", {"decision": "HOLD", "reason_codes": []})
        await chain.append(
            "Decision", _ACTOR, "decision", {"decision": "ALLOW", "reason_codes": []}
        )
        return chain

    chain = asyncio.run(_run())
    records = _records(chain)
    assert _violation_records(records)
    result = verify_structural(records)
    assert result.ok


# ---------------------------------------------------------------------------
# T-LED-0120
# ---------------------------------------------------------------------------
# id: T-LED-0120
# title: test_T_LED_0120_no_monitor_attached_preserves_behavior
# purpose: a chain without an attached monitor behaves as before
# level: fast
# requirement: ELEV-12-I02
# input: a plain chain with three appends and no attached monitor
# expected: exactly three records exist and no monitor evidence appears
# risk: the append hook changes the chain behavior for existing callers
# capability: ledger
@pytest.mark.fast
def test_T_LED_0120_no_monitor_attached_preserves_behavior() -> None:
    """T-LED-0120: no attached monitor preserves the prior behavior."""

    async def _run() -> InMemoryCaseChain:
        chain = _chain()
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v2"})
        await chain.append(
            "Decision", _ACTOR, "decision", {"decision": "ALLOW", "reason_codes": []}
        )
        return chain

    chain = asyncio.run(_run())
    records = _records(chain)
    assert chain.length == 3
    assert len(records) == 3
    assert _violation_records(records) == []


# ---------------------------------------------------------------------------
# T-LED-0121
# ---------------------------------------------------------------------------
# id: T-LED-0121
# title: test_T_LED_0121_violation_never_supports_allow
# purpose: a fired monitor forces ABSTAIN and never supports ALLOW
# level: fast
# requirement: ELEV-12-I02
# input: a monitored chain with a budget exceedance violation
# expected: the forced decision is ABSTAIN and detach removes the monitor
# risk: a violated chain still yields an ALLOW outcome
# capability: ledger
@pytest.mark.fast
def test_T_LED_0121_violation_never_supports_allow() -> None:
    """T-LED-0121: a fired monitor forces ABSTAIN, fail-closed."""

    async def _run() -> tuple[InMemoryCaseChain, CaseMonitor]:
        chain = _chain()
        monitor = attach(chain)
        await chain.append(
            "Budget",
            _ACTOR,
            "budget_usage",
            {"budget_meter": "model_calls", "budget_used": 5, "budget_limit": 4},
        )
        return chain, monitor

    chain, monitor = asyncio.run(_run())
    assert monitor.forced_decision == ABSTAIN
    assert monitor.forced_decision != "ALLOW"
    violations = _violation_records(_records(chain))
    assert len(violations) == 1
    detach(chain)
    assert getattr(chain, "ledger_monitor", None) is None


# ---------------------------------------------------------------------------
# T-LED-0122
# ---------------------------------------------------------------------------
# id: T-LED-0122
# title: test_T_LED_0122_evaluate_timeline_reports_all_kinds
# purpose: the pure evaluation reports every monitor kind on a broken timeline
# level: fast
# requirement: ELEV-12-I02
# input: a crafted timeline with a hash break, an unresolved HOLD before
#        ALLOW, and a budget exceedance
# expected: findings of all three monitor kinds are returned
# risk: one monitor kind silently masks another on the same timeline
# capability: ledger
@pytest.mark.fast
def test_T_LED_0122_evaluate_timeline_reports_all_kinds() -> None:
    """T-LED-0122: the pure evaluation reports all three monitor kinds."""

    async def _run() -> list[LedgerRecord]:
        chain = _chain()
        await chain.append("Decision", _ACTOR, "decision", {"decision": "HOLD", "reason_codes": []})
        await chain.append(
            "Decision", _ACTOR, "decision", {"decision": "ALLOW", "reason_codes": []}
        )
        await chain.append(
            "Budget",
            _ACTOR,
            "budget_usage",
            {"budget_meter": "model_calls", "budget_used": 9, "budget_limit": 8},
        )
        return await chain.list()

    records = asyncio.run(_run())
    events = [
        TimelineEvent(
            record=records[0],
            payload={"decision": "HOLD", "reason_codes": []},
        ),
        TimelineEvent(
            record=dataclasses.replace(records[1], prev_hash="a" * 64),
            payload={"decision": "ALLOW", "reason_codes": []},
        ),
        TimelineEvent(
            record=records[2],
            payload={"budget_meter": "model_calls", "budget_used": 9, "budget_limit": 8},
        ),
    ]
    kinds = {f.kind for f in evaluate_timeline(events)}
    assert kinds == {
        "allow-after-hold",
        "sequence-discontinuity",
        "budget-exceedance",
    }
