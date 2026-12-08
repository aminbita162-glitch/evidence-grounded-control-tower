"""Tests for selective disclosure proofs (P35-T04).

Test IDs: T-LED-0093 to T-LED-0098.
Covers: a proof for one fact of an existing Decision verifies; the
proof reveals the named fact and no other fact; a tampered record
digest fails verification; a proof checked against a different
Decision fails; an unknown fact name raises; a non-Decision record is
rejected.

Spec: Part 3 §3.5, §3.17; Phase 35 P35-T04.
"""

from __future__ import annotations

import asyncio
import json

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.disclosure import (
    DisclosureProof,
    create_disclosure_proof,
    verify_disclosure_proof,
)
from kernel.ledger.records import Actor, LedgerRecord

_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")

_DECISION_PAYLOAD = {
    "hs_code": "8471.30",
    "tariff_basis": "CIF",
    "declared_value": "12000",
}


def _decision_record() -> LedgerRecord:
    """Build a chain and return its Decision record."""

    async def _build() -> LedgerRecord:
        chain = InMemoryCaseChain("tenant-a", "case-disclosure")
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        await chain.append("Decision", _ACTOR, "decision", dict(_DECISION_PAYLOAD))
        records = await chain.list()
        return next(r for r in records if r.record_type == "decision")

    return asyncio.run(_build())


def _other_decision_record() -> LedgerRecord:
    """Build a chain and return a different Decision record."""

    async def _build() -> LedgerRecord:
        chain = InMemoryCaseChain("tenant-b", "case-disclosure-other")
        await chain.append("Decision", _ACTOR, "decision", {"hs_code": "8517.62"})
        records = await chain.list()
        return next(r for r in records if r.record_type == "decision")

    return asyncio.run(_build())


def _proof() -> tuple[DisclosureProof, LedgerRecord]:
    record = _decision_record()
    proof = create_disclosure_proof(record, _DECISION_PAYLOAD, "hs_code", salt=b"\x01" * 16)
    return proof, record


# ---------------------------------------------------------------------------
# T-LED-0093
# ---------------------------------------------------------------------------
# id: T-LED-0093
# title: Disclosure proof for one Decision fact verifies
# purpose: Verify the proof binds to the Decision record and payload.
# level: fast
# requirement: P35-T04
# input: a Decision record with three facts, disclosing hs_code
# expected: verify_disclosure_proof returns True and the value matches
# risk: a proof that fails on a valid record would block disclosure flows
# capability: evidence-ledger


@pytest.mark.fast
def test_T_LED_0093_disclosure_proof_verifies() -> None:
    proof, record = _proof()
    assert proof.fact_name == "hs_code"
    assert proof.fact_value == "8471.30"
    assert verify_disclosure_proof(proof, record, _DECISION_PAYLOAD) is True


# ---------------------------------------------------------------------------
# T-LED-0094
# ---------------------------------------------------------------------------
# id: T-LED-0094
# title: Proof reveals the named fact and no other
# purpose: Verify no undisclosed fact value travels with the proof.
# level: fast
# requirement: P35-T04
# input: the serialized proof for the hs_code fact
# expected: the other fact values do not appear anywhere in the proof
# risk: a proof leaking other facts would defeat selective disclosure
# capability: evidence-ledger


@pytest.mark.fast
def test_T_LED_0094_proof_reveals_named_fact() -> None:
    proof, _record = _proof()
    serialized = json.dumps(
        {
            "fact_name": proof.fact_name,
            "fact_value": proof.fact_value,
            "record_digest": proof.record_digest,
            "payload_hash": proof.payload_hash,
            "concealed_digest": proof.concealed_digest,
            "salt": proof.salt,
        }
    )
    assert "8471.30" in serialized
    assert "CIF" not in serialized
    assert "12000" not in serialized


# ---------------------------------------------------------------------------
# T-LED-0095
# ---------------------------------------------------------------------------
# id: T-LED-0095
# title: Tampered record digest fails verification
# purpose: Verify the record binding rejects a forged digest.
# level: fast
# requirement: P35-T04
# input: a proof whose record digest is flipped
# expected: verify_disclosure_proof returns False
# risk: a forged binding would let a proof ride on another Decision
# capability: evidence-ledger


@pytest.mark.fast
def test_T_LED_0095_tampered_digest_fails() -> None:
    proof, record = _proof()
    tampered = bytearray(bytes.fromhex(proof.record_digest))
    tampered[0] ^= 0xFF
    forged = DisclosureProof(
        fact_name=proof.fact_name,
        fact_value=proof.fact_value,
        record_digest=tampered.hex(),
        payload_hash=proof.payload_hash,
        concealed_digest=proof.concealed_digest,
        salt=proof.salt,
    )
    assert verify_disclosure_proof(forged, record, _DECISION_PAYLOAD) is False


# ---------------------------------------------------------------------------
# T-LED-0096
# ---------------------------------------------------------------------------
# id: T-LED-0096
# title: Proof checked against a different Decision fails
# purpose: Verify the proof cannot be replayed onto another record.
# level: fast
# requirement: P35-T04
# input: the proof of the first Decision verified against a second Decision
# expected: verify_disclosure_proof returns False
# risk: a replayed proof would disclose a fact of the wrong record
# capability: evidence-ledger


@pytest.mark.fast
def test_T_LED_0096_wrong_record_fails() -> None:
    proof, _record = _proof()
    other = _other_decision_record()
    assert verify_disclosure_proof(proof, other, {"hs_code": "8471.30"}) is False


# ---------------------------------------------------------------------------
# T-LED-0097
# ---------------------------------------------------------------------------
# id: T-LED-0097
# title: Unknown fact name raises ValueError
# purpose: Verify a proof cannot be created for a fact the payload lacks.
# level: fast
# requirement: P35-T04
# input: a fact name absent from the Decision payload
# expected: create_disclosure_proof raises ValueError
# risk: a proof for a missing fact would disclose a fabricated value
# capability: evidence-ledger


@pytest.mark.fast
def test_T_LED_0097_unknown_fact_raises() -> None:
    record = _decision_record()
    with pytest.raises(ValueError, match="unknown fact"):
        create_disclosure_proof(record, _DECISION_PAYLOAD, "origin")


# ---------------------------------------------------------------------------
# T-LED-0098
# ---------------------------------------------------------------------------
# id: T-LED-0098
# title: Non-Decision record is rejected
# purpose: Verify proofs are limited to Decision records.
# level: fast
# requirement: P35-T04
# input: an Intake fact_recorded record
# expected: create_disclosure_proof raises ValueError
# risk: a proof over a non-Decision record would widen the disclosure surface
# capability: evidence-ledger


@pytest.mark.fast
def test_T_LED_0098_non_decision_record_rejected() -> None:
    async def _intake() -> LedgerRecord:
        chain = InMemoryCaseChain("tenant-a", "case-disclosure-intake")
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        records = await chain.list()
        return records[0]

    intake = asyncio.run(_intake())
    assert intake.record_type != "decision"
    with pytest.raises(ValueError, match="not a decision record"):
        create_disclosure_proof(intake, {"k": "v1"}, "k")
