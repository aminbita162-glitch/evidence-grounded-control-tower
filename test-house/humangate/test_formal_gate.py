"""Tests for the formal Human Gate state machine (ELEV-11 Item 11).

Test IDs: T-HGT-0001 to T-HGT-0009.
Covers: a fresh gate awaits review with the three actions; each action
moves the gate to its terminal state; a decided gate accepts no further
action; an unknown action fails closed; a missing reviewer identity
fails closed; each applied transition is written as Evidence; the
transition evidence keeps the chain sound.

Spec: ELEV-12 Item 11; Part 3 §3.5, §3.9.
"""

from __future__ import annotations

import asyncio

import pytest

from kernel.humangate.formal import (
    AWAITING_REVIEW,
    GATE_ACTIONS,
    GATE_RECORD_TYPE,
    FormalGate,
    GateStateError,
    write_gate_transition_evidence,
)
from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.records import LedgerRecord, compute_payload_hash
from kernel.ledger.verify import verify_structural

_PROPOSAL = "a" * 64


def _gate() -> FormalGate:
    return FormalGate("case-formal-gate")


def _chain() -> InMemoryCaseChain:
    return InMemoryCaseChain("tenant-a", "case-formal-gate")


# ---------------------------------------------------------------------------
# T-HGT-0001
# ---------------------------------------------------------------------------
# id: T-HGT-0001
# title: test_T_HGT_0001_fresh_gate_awaits_review
# purpose: a fresh gate waits in AWAITING_REVIEW with three actions
# level: fast
# requirement: ELEV-12-I11
# input: a newly constructed formal gate
# expected: the state is AWAITING_REVIEW and the actions are the closed set
# risk: the gate starts in an undefined state
# capability: humangate
@pytest.mark.fast
def test_T_HGT_0001_fresh_gate_awaits_review() -> None:
    """T-HGT-0001: a fresh gate awaits review."""
    gate = _gate()
    assert gate.state == AWAITING_REVIEW
    assert gate.allowed_actions() == GATE_ACTIONS
    assert gate.allowed_actions() == ("APPROVE", "REJECT", "OVERRIDE")
    assert gate.transitions == []


# ---------------------------------------------------------------------------
# T-HGT-0002
# ---------------------------------------------------------------------------
# id: T-HGT-0002
# title: test_T_HGT_0002_approve_moves_to_approved
# purpose: APPROVE moves the gate to the APPROVED terminal state
# level: fast
# requirement: ELEV-12-I11
# input: an APPROVE action on a fresh gate
# expected: the state is APPROVED with the transition recorded
# risk: an approval leaves the gate in a non-terminal state
# capability: humangate
@pytest.mark.fast
def test_T_HGT_0002_approve_moves_to_approved() -> None:
    """T-HGT-0002: APPROVE moves the gate to APPROVED."""
    gate = _gate()
    transition = gate.apply("APPROVE", "SYN-REVIEWER-001", "reviewer", _PROPOSAL)
    assert gate.state == "APPROVED"
    assert transition.from_state == AWAITING_REVIEW
    assert transition.to_state == "APPROVED"
    assert transition.reviewer_id == "SYN-REVIEWER-001"
    assert gate.transitions == [transition]


# ---------------------------------------------------------------------------
# T-HGT-0003
# ---------------------------------------------------------------------------
# id: T-HGT-0003
# title: test_T_HGT_0003_reject_moves_to_rejected
# purpose: REJECT moves the gate to the REJECTED terminal state
# level: fast
# requirement: ELEV-12-I11
# input: a REJECT action on a fresh gate
# expected: the state is REJECTED
# risk: a rejection leaves the gate awaiting review
# capability: humangate
@pytest.mark.fast
def test_T_HGT_0003_reject_moves_to_rejected() -> None:
    """T-HGT-0003: REJECT moves the gate to REJECTED."""
    gate = _gate()
    gate.apply("REJECT", "SYN-REVIEWER-001", "reviewer", _PROPOSAL)
    assert gate.state == "REJECTED"


# ---------------------------------------------------------------------------
# T-HGT-0004
# ---------------------------------------------------------------------------
# id: T-HGT-0004
# title: test_T_HGT_0004_override_moves_to_overridden
# purpose: OVERRIDE moves the gate to the OVERRIDDEN terminal state
# level: fast
# requirement: ELEV-12-I11
# input: an OVERRIDE action on a fresh gate
# expected: the state is OVERRIDDEN
# risk: an override leaves the gate awaiting review
# capability: humangate
@pytest.mark.fast
def test_T_HGT_0004_override_moves_to_overridden() -> None:
    """T-HGT-0004: OVERRIDE moves the gate to OVERRIDDEN."""
    gate = _gate()
    gate.apply("OVERRIDE", "SYN-REVIEWER-001", "reviewer", _PROPOSAL)
    assert gate.state == "OVERRIDDEN"


# ---------------------------------------------------------------------------
# T-HGT-0005
# ---------------------------------------------------------------------------
# id: T-HGT-0005
# title: test_T_HGT_0005_decided_gate_accepts_nothing
# purpose: a decided gate accepts no further transition
# level: fast
# requirement: ELEV-12-I11
# input: an APPROVE action after a REJECT action
# expected: GateStateError and the state stays REJECTED
# risk: a decided case is decided a second time
# capability: humangate
@pytest.mark.fast
def test_T_HGT_0005_decided_gate_accepts_nothing() -> None:
    """T-HGT-0005: a decided gate accepts nothing."""
    gate = _gate()
    gate.apply("REJECT", "SYN-REVIEWER-001", "reviewer", _PROPOSAL)
    with pytest.raises(GateStateError, match="the action APPROVE is not accepted"):
        gate.apply("APPROVE", "SYN-REVIEWER-001", "reviewer", _PROPOSAL)
    assert gate.state == "REJECTED"
    assert gate.allowed_actions() == ()


# ---------------------------------------------------------------------------
# T-HGT-0006
# ---------------------------------------------------------------------------
# id: T-HGT-0006
# title: test_T_HGT_0006_unknown_action_fails_closed
# purpose: an action outside the closed vocabulary fails closed
# level: fast
# requirement: ELEV-12-I11
# input: an ACKNOWLEDGE action on a fresh gate
# expected: GateStateError naming the unknown action
# risk: an ad-hoc action enters the gate machine
# capability: humangate
@pytest.mark.fast
def test_T_HGT_0006_unknown_action_fails_closed() -> None:
    """T-HGT-0006: an unknown action fails closed."""
    gate = _gate()
    with pytest.raises(GateStateError, match="unknown gate action"):
        gate.apply("ACKNOWLEDGE", "SYN-REVIEWER-001", "reviewer", _PROPOSAL)
    assert gate.state == AWAITING_REVIEW


# ---------------------------------------------------------------------------
# T-HGT-0007
# ---------------------------------------------------------------------------
# id: T-HGT-0007
# title: test_T_HGT_0007_missing_identity_fails_closed
# purpose: a transition without reviewer identity or proposal fails
# level: fast
# requirement: ELEV-12-I11
# input: an APPROVE action without a reviewer id and one without a proposal
# expected: GateStateError for both
# risk: an anonymous or unbound gate action is accepted
# capability: humangate
@pytest.mark.fast
def test_T_HGT_0007_missing_identity_fails_closed() -> None:
    """T-HGT-0007: a missing identity fails closed."""
    gate = _gate()
    with pytest.raises(GateStateError, match="reviewer identity and role required"):
        gate.apply("APPROVE", "", "reviewer", _PROPOSAL)
    with pytest.raises(GateStateError, match="proposal hash required"):
        gate.apply("APPROVE", "SYN-REVIEWER-001", "reviewer", "")
    assert gate.state == AWAITING_REVIEW


# ---------------------------------------------------------------------------
# T-HGT-0008
# ---------------------------------------------------------------------------
# id: T-HGT-0008
# title: test_T_HGT_0008_transition_written_as_evidence
# purpose: an applied transition is written to the ledger as Evidence
# level: fast
# requirement: ELEV-12-I11
# input: an applied APPROVE transition and a case chain
# expected: one gate-transition record carries the transition payload
# risk: the formal gate decision is not recorded as Evidence
# capability: humangate
@pytest.mark.fast
def test_T_HGT_0008_transition_written_as_evidence() -> None:
    """T-HGT-0008: a transition is written as Evidence."""

    async def _run() -> LedgerRecord:
        chain = _chain()
        gate = _gate()
        transition = gate.apply("APPROVE", "SYN-REVIEWER-001", "reviewer", _PROPOSAL)
        record = await write_gate_transition_evidence(chain, transition)
        return record

    record = asyncio.run(_run())
    assert record.record_type == GATE_RECORD_TYPE
    assert record.actor.kind == "HUMAN"
    assert record.payload_hash == compute_payload_hash(
        {
            "case_id": "case-formal-gate",
            "from_state": "AWAITING_REVIEW",
            "action": "APPROVE",
            "to_state": "APPROVED",
            "reviewer_id": "SYN-REVIEWER-001",
            "reviewer_role": "reviewer",
            "proposal_hash": _PROPOSAL,
        }
    )


# ---------------------------------------------------------------------------
# T-HGT-0009
# ---------------------------------------------------------------------------
# id: T-HGT-0009
# title: test_T_HGT_0009_gate_evidence_keeps_chain_sound
# purpose: gate transition evidence keeps the chain structurally sound
# level: fast
# requirement: ELEV-12-I11
# input: a chain carrying a fact record and a gate-transition record
# expected: the structural check passes over the full record list
# risk: gate evidence breaks the structural ledger guarantees
# capability: humangate
@pytest.mark.fast
def test_T_HGT_0009_gate_evidence_keeps_chain_sound() -> None:
    """T-HGT-0009: gate evidence keeps the chain sound."""

    async def _run() -> InMemoryCaseChain:
        from kernel.ledger.records import Actor

        chain = _chain()
        await chain.append(
            "Intake", Actor(kind="ROLE", id="ROLE-MANAGER"), "fact_recorded", {"k": "v1"}
        )
        gate = _gate()
        transition = gate.apply("REJECT", "SYN-REVIEWER-001", "reviewer", _PROPOSAL)
        await write_gate_transition_evidence(chain, transition)
        return chain

    chain = asyncio.run(_run())
    records = asyncio.run(chain.list())
    assert [r.record_type for r in records if r.record_type == GATE_RECORD_TYPE]
    assert verify_structural(records).ok
