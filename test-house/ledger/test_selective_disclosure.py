"""Tests for the selective-disclosure decision passport (P37-T02).

Test IDs: T-LED-0099 to T-LED-0103.
Covers: the proof discloses the named fields and nothing beyond them;
an unknown field name raises; a tampered value fails the offline check;
a wrong decision id fails the offline check; a malformed proof fails
the offline check.

Spec: Part 3 §3.5, §3.17; Phase 37 P37-T02.
"""

from __future__ import annotations

import asyncio
import dataclasses

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.disclosure import DisclosureProof
from kernel.ledger.passport import (
    PassportProof,
    selective_disclose,
    verify_selective_disclosure,
)
from kernel.ledger.records import Actor, LedgerRecord

_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")

_DECISION_PAYLOAD = {
    "decision_id": "DEC-0001",
    "hs_code": "8471.30",
    "tariff_basis": "CIF",
    "declared_value": "12000",
}


def _decision_record() -> LedgerRecord:
    """Build a chain and return its Decision record."""

    async def _build() -> LedgerRecord:
        chain = InMemoryCaseChain("tenant-a", "case-passport")
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        await chain.append("Decision", _ACTOR, "decision", dict(_DECISION_PAYLOAD))
        records = await chain.list()
        return next(r for r in records if r.record_type == "decision")

    return asyncio.run(_build())


def _other_decision_record() -> LedgerRecord:
    """Build a chain and return a different Decision record."""

    async def _build() -> LedgerRecord:
        chain = InMemoryCaseChain("tenant-b", "case-passport-other")
        await chain.append(
            "Decision",
            _ACTOR,
            "decision",
            {"decision_id": "DEC-0002", "hs_code": "8517.62"},
        )
        records = await chain.list()
        return next(r for r in records if r.record_type == "decision")

    return asyncio.run(_build())


# ---------------------------------------------------------------------------
# T-LED-0099
# ---------------------------------------------------------------------------
# id: T-LED-0099
# title: test_T_LED_0099_discloses_named_fields
# purpose: the proof discloses the named fields and no other field value travels with it
# level: fast
# requirement: P37-T02
# input: a Decision record and a two-field request
# expected: proof fields match the named fields; undisclosed fields are absent; offline check passes
# risk: undisclosed values leak into the proof
# capability: ledger
@pytest.mark.fast
def test_T_LED_0099_discloses_named_fields() -> None:
    """T-LED-0099: the proof discloses the named fields and checks clean."""
    record = _decision_record()
    proof = selective_disclose(
        "DEC-0001",
        ["hs_code", "tariff_basis"],
        record,
        _DECISION_PAYLOAD,
        salt=b"\x02" * 16,
    )
    assert proof.decision_id == "DEC-0001"
    assert proof.fields == {"hs_code": "8471.30", "tariff_basis": "CIF"}
    assert "declared_value" not in proof.fields
    assert "12000" not in proof.fields.values()
    assert verify_selective_disclosure(proof, record, _DECISION_PAYLOAD)


# ---------------------------------------------------------------------------
# T-LED-0100
# ---------------------------------------------------------------------------
# id: T-LED-0100
# title: test_T_LED_0100_extra_field_rejected
# purpose: a request naming a field absent from the payload raises
# level: fast
# requirement: P37-T02
# input: a field list containing an unknown field name
# expected: selective_disclose raises ValueError
# risk: an invented field enters the proof
# capability: ledger
@pytest.mark.fast
def test_T_LED_0100_extra_field_rejected() -> None:
    """T-LED-0100: an unknown field name raises."""
    record = _decision_record()
    with pytest.raises(ValueError, match="unknown field"):
        selective_disclose(
            "DEC-0001",
            ["hs_code", "not_a_field"],
            record,
            _DECISION_PAYLOAD,
        )


# ---------------------------------------------------------------------------
# T-LED-0101
# ---------------------------------------------------------------------------
# id: T-LED-0101
# title: test_T_LED_0101_tampered_value_fails
# purpose: a substituted field value fails the offline check
# level: fast
# requirement: P37-T02
# input: a proof whose disclosed value was swapped after creation
# expected: verify_selective_disclosure returns False
# risk: a tampered proof passes the offline check
# capability: ledger
@pytest.mark.fast
def test_T_LED_0101_tampered_value_fails() -> None:
    """T-LED-0101: a tampered value fails the offline check."""
    record = _decision_record()
    proof = selective_disclose(
        "DEC-0001",
        ["hs_code"],
        record,
        _DECISION_PAYLOAD,
        salt=b"\x03" * 16,
    )
    tampered = dataclasses.replace(proof, fields={"hs_code": "9999.99"})
    assert not verify_selective_disclosure(tampered, record, _DECISION_PAYLOAD)


# ---------------------------------------------------------------------------
# T-LED-0102
# ---------------------------------------------------------------------------
# id: T-LED-0102
# title: test_T_LED_0102_wrong_evidence_id_fails
# purpose: a proof checked against a different Decision record fails
# level: fast
# requirement: P37-T02
# input: the proof of one Decision checked against another Decision record
# expected: verify_selective_disclosure returns False
# risk: a proof is accepted for a record it does not belong to
# capability: ledger
@pytest.mark.fast
def test_T_LED_0102_wrong_evidence_id_fails() -> None:
    """T-LED-0102: a wrong decision id fails the offline check."""
    record = _decision_record()
    other = _other_decision_record()
    proof = selective_disclose(
        "DEC-0001",
        ["hs_code"],
        record,
        _DECISION_PAYLOAD,
        salt=b"\x04" * 16,
    )
    assert not verify_selective_disclosure(
        proof, other, {"decision_id": "DEC-0002", "hs_code": "8517.62"}
    )
    mismatched = dataclasses.replace(proof, decision_id="DEC-0002")
    assert not verify_selective_disclosure(mismatched, record, _DECISION_PAYLOAD)


# ---------------------------------------------------------------------------
# T-LED-0103
# ---------------------------------------------------------------------------
# id: T-LED-0103
# title: test_T_LED_0103_malformed_proof_fails
# purpose: a structurally broken proof and a wrong-type object fail the check
# level: fast
# requirement: P37-T02
# input: a proof with a non-hex salt and a proof of the wrong type
# expected: verify_selective_disclosure returns False for each
# risk: a malformed proof crashes or passes the check
# capability: ledger
@pytest.mark.fast
def test_T_LED_0103_malformed_proof_fails() -> None:
    """T-LED-0103: malformed proofs fail the offline check."""
    record = _decision_record()
    proof = selective_disclose(
        "DEC-0001",
        ["hs_code"],
        record,
        _DECISION_PAYLOAD,
        salt=b"\x05" * 16,
    )
    bad_salt = dataclasses.replace(proof, salt="not-hex")
    assert not verify_selective_disclosure(bad_salt, record, _DECISION_PAYLOAD)
    bad_digest = dataclasses.replace(proof, record_digest="short")
    assert not verify_selective_disclosure(bad_digest, record, _DECISION_PAYLOAD)
    assert not verify_selective_disclosure("not a proof", record, _DECISION_PAYLOAD)
    other_type = DisclosureProof(
        fact_name="hs_code",
        fact_value="8471.30",
        record_digest=proof.record_digest,
        payload_hash=proof.payload_hash,
        concealed_digest=proof.concealed_digest,
        salt=proof.salt,
    )
    assert not verify_selective_disclosure(other_type, record, _DECISION_PAYLOAD)
    assert not isinstance(other_type, PassportProof)
