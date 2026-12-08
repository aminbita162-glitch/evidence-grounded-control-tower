"""Tests for the offline-verifiable decision replay engine (P38-T02).

Test IDs: T-LED-0104 to T-LED-0110.
Covers: a valid pack replays clean; a tampered record fails the chain
check; a missing decision record fails; a wrong schema version fails;
a tampered root fails; a tampered inclusion proof fails; an empty
record set fails.

Spec: Part 3 §3.5; Phase 38 P38-T02.
"""

from __future__ import annotations

import dataclasses

import pytest

from kernel.ledger.proofs import InclusionProof
from kernel.ledger.records import Actor, LedgerRecord, compute_payload_hash, compute_record_hash
from kernel.ledger.replay import (
    DECISION_REPLAY_SCHEMA_VERSION,
    DecisionProofPack,
    build_decision_pack,
    replay_decision,
)
from kernel.ledger.tree import ZERO_HASH

_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")


def _record(seq: int, prev_hash: str, record_id: str, record_type: str) -> LedgerRecord:
    """Build one chained SYNTHETIC case record."""
    payload = {"case_id": "case-replay", "seq": seq, "fact": f"SYN-FACT-{seq:04d}"}
    payload_hash = compute_payload_hash(payload)
    record_without_hash = {
        "seq": seq,
        "record_id": record_id,
        "tenant_id": "SYN-TEN-0001",
        "case_id": "case-replay",
        "stage": "Decision" if record_type == "decision" else "Intake",
        "actor_kind": _ACTOR.kind,
        "actor_id": _ACTOR.id,
        "type": record_type,
        "payload_hash": payload_hash,
        "salt_id": None,
        "payload_ref": f"synthetic://case-replay/{seq:04d}",
        "prev_hash": prev_hash,
        "alg": "sha256",
        "schema_version": DECISION_REPLAY_SCHEMA_VERSION,
    }
    return LedgerRecord(
        seq=seq,
        record_id=record_id,
        tenant_id="SYN-TEN-0001",
        case_id="case-replay",
        stage="Decision" if record_type == "decision" else "Intake",
        actor=_ACTOR,
        record_type=record_type,
        payload_hash=payload_hash,
        salt_id=None,
        payload_ref=f"synthetic://case-replay/{seq:04d}",
        prev_hash=prev_hash,
        record_hash=compute_record_hash(record_without_hash, prev_hash),
    )


def _chain_records() -> list[LedgerRecord]:
    """Build a three-record chain whose middle record is the decision."""
    first = _record(1, ZERO_HASH, "SYN-REC-0001", "fact_recorded")
    second = _record(2, first.record_hash, "SYN-REC-0002", "decision")
    third = _record(3, second.record_hash, "SYN-REC-0003", "fact_recorded")
    return [first, second, third]


def _pack() -> DecisionProofPack:
    """Build a valid decision proof pack over the SYNTHETIC chain."""
    return build_decision_pack(_chain_records(), decision_record_id="SYN-REC-0002")


# ---------------------------------------------------------------------------
# T-LED-0104 — valid pack replays clean
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_LED_0104_valid_pack_replays_clean() -> None:
    """T-LED-0104: valid pack replays clean.

    id: T-LED-0104
    title: valid decision pack replays clean
    purpose: Verify the replay engine accepts an untampered decision pack
    level: fast
    requirement: P38-T02, Part 3 §3.5
    input: a decision proof pack over three chained SYNTHETIC records
    expected: ok True with no failures
    risk: a false rejection blocks legitimate historical decisions
    capability: ledger
    """
    result = replay_decision(_pack())
    assert result.ok is True
    assert result.failures == []


# ---------------------------------------------------------------------------
# T-LED-0105 — tampered record fails the chain check
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_LED_0105_tampered_record_fails() -> None:
    """T-LED-0105: tampered record fails.

    id: T-LED-0105
    title: tampered decision record fails the replay
    purpose: Verify the replay engine detects a changed historical record
    level: fast
    requirement: P38-T02, Part 3 §3.5
    input: a pack whose decision record payload hash was altered after the fact
    expected: ok False with a record hash mismatch failure
    risk: an accepted tampered record rewrites history
    capability: ledger
    """
    records = _chain_records()
    tampered = dataclasses.replace(records[1], payload_hash="f" * 64)
    pack = build_decision_pack(
        [records[0], tampered, records[2]], decision_record_id="SYN-REC-0002"
    )
    result = replay_decision(pack)
    assert result.ok is False
    assert any("record hash mismatch" in f for f in result.failures)

    forged_prev = dataclasses.replace(records[2], prev_hash="e" * 64)
    pack_break = build_decision_pack(
        [records[0], records[1], forged_prev], decision_record_id="SYN-REC-0002"
    )
    result_break = replay_decision(pack_break)
    assert result_break.ok is False
    assert any("chain break" in f for f in result_break.failures)


# ---------------------------------------------------------------------------
# T-LED-0106 — missing decision record fails
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_LED_0106_missing_record_fails() -> None:
    """T-LED-0106: missing record fails.

    id: T-LED-0106
    title: missing decision record fails the replay
    purpose: Verify the replay engine detects an absent decision record
    level: fast
    requirement: P38-T02, Part 3 §3.5
    input: a pack naming a decision record that is not in the record set
    expected: ok False with a decision record missing failure
    risk: a decision is attested without its record being present
    capability: ledger
    """
    pack = build_decision_pack(_chain_records(), decision_record_id="SYN-REC-9999")
    result = replay_decision(pack)
    assert result.ok is False
    assert any("decision record missing" in f for f in result.failures)


# ---------------------------------------------------------------------------
# T-LED-0107 — wrong schema version fails
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_LED_0107_wrong_version_fails() -> None:
    """T-LED-0107: wrong version fails.

    id: T-LED-0107
    title: wrong record schema version fails the replay
    purpose: Verify the replay engine rejects records of an unsupported schema version
    level: fast
    requirement: P38-T02, Part 3 §3.5
    input: a pack whose decision record carries schema version 2
    expected: ok False with an unsupported schema version failure
    risk: a record of an unknown version is verified with the wrong rules
    capability: ledger
    """
    records = _chain_records()
    versioned = dataclasses.replace(records[1], schema_version=2)
    pack = build_decision_pack(
        [records[0], versioned, records[2]], decision_record_id="SYN-REC-0002"
    )
    result = replay_decision(pack)
    assert result.ok is False
    assert any("unsupported record schema version" in f for f in result.failures)


# ---------------------------------------------------------------------------
# T-LED-0108 — tampered root fails
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_LED_0108_tampered_root_fails() -> None:
    """T-LED-0108: tampered root fails.

    id: T-LED-0108
    title: tampered Merkle root fails the replay
    purpose: Verify the replay engine detects a substituted root
    level: fast
    requirement: P38-T02, Part 3 §3.5
    input: a pack whose recorded root does not match the record hashes
    expected: ok False with a root mismatch failure
    risk: a substituted root attests a different record set
    capability: ledger
    """
    pack = dataclasses.replace(_pack(), root="a" * 64)
    result = replay_decision(pack)
    assert result.ok is False
    assert "root mismatch" in result.failures


# ---------------------------------------------------------------------------
# T-LED-0109 — tampered inclusion proof fails
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_LED_0109_tampered_proof_fails() -> None:
    """T-LED-0109: tampered proof fails.

    id: T-LED-0109
    title: tampered inclusion proof fails the replay
    purpose: Verify the replay engine detects a forged inclusion proof
    level: fast
    requirement: P38-T02, Part 3 §3.5
    input: a pack whose decision proof path was replaced with a fake sibling
    expected: ok False with a proof reconstruction failure at the decision index
    risk: a forged proof binds an unrelated record to the decision root
    capability: ledger
    """
    pack = _pack()
    proofs = list(pack.proofs)
    forged = InclusionProof(
        leaf_val=proofs[1].leaf,
        path=[("b" * 64, False)],
        root=proofs[1].root,
        index=proofs[1].index,
        tree_size=proofs[1].tree_size,
    )
    proofs[1] = forged
    result = replay_decision(dataclasses.replace(pack, proofs=tuple(proofs)))
    assert result.ok is False
    assert any("proof does not reconstruct root at index 1" in f for f in result.failures)


# ---------------------------------------------------------------------------
# T-LED-0110 — empty record set fails
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_LED_0110_empty_record_set_fails() -> None:
    """T-LED-0110: empty record set fails.

    id: T-LED-0110
    title: empty record set fails the replay
    purpose: Verify the replay engine fails closed on an empty pack
    level: fast
    requirement: P38-T02, Part 3 §3.5
    input: a pack with no records
    expected: ok False with an empty record set failure
    risk: an empty pack is accepted as evidence of a decision
    capability: ledger
    """
    pack = DecisionProofPack(
        records=(),
        decision_record_id="SYN-REC-0002",
        root=ZERO_HASH,
        proofs=(),
    )
    result = replay_decision(pack)
    assert result.ok is False
    assert result.failures == ["empty record set"]
