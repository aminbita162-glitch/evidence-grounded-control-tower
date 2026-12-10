"""Tests for the selective-disclosure decision passport (P37-T02).

Test IDs: T-LED-0099 to T-LED-0103, T-LED-0141 to T-LED-0146.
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
from kernel.ledger.provenance import (
    build_provenance_graph,
    facts_supporting_decision,
    minimal_decision_cut,
    provenance_payload,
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


def _provenance_case() -> tuple[LedgerRecord, dict[str, object], dict[str, object]]:
    """A decision record with its payload and a provenance subgraph."""

    async def _build() -> tuple[LedgerRecord, dict[str, object]]:
        chain = InMemoryCaseChain("tenant-a", "case-disclosure-provenance")
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        await chain.append("Decision", _ACTOR, "decision", dict(_DECISION_PAYLOAD))
        records = list(await chain.list())
        decision = next(r for r in records if r.record_type == "decision")
        return decision, dict(_DECISION_PAYLOAD)

    decision, payload = asyncio.run(_build())

    async def _all() -> list[LedgerRecord]:
        chain = InMemoryCaseChain("tenant-a", "case-disclosure-provenance")
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        await chain.append("Decision", _ACTOR, "decision", dict(_DECISION_PAYLOAD))
        return list(await chain.list())

    records = asyncio.run(_all())
    graph = build_provenance_graph(records)
    citation = facts_supporting_decision(graph, records, 2)
    cut = minimal_decision_cut(graph, records, 2)
    subgraph = provenance_payload(graph, citation, cut)
    return decision, payload, subgraph


# ---------------------------------------------------------------------------
# T-LED-0141
# ---------------------------------------------------------------------------
# id: T-LED-0141
# title: test_T_LED_0141_provenance_level_proof_verifies
# purpose: a passport proof with the requested subgraph verifies offline
# level: fast
# requirement: ELEV-12-I05
# input: a Decision record, a two-field request and a provenance subgraph
# expected: the proof reveals the fields and the subgraph and checks clean
# risk: the requested provenance subgraph is missing from the proof
# capability: ledger
@pytest.mark.fast
def test_T_LED_0141_provenance_level_proof_verifies() -> None:
    """T-LED-0141: a provenance-level proof verifies offline."""
    decision, payload, subgraph = _provenance_case()
    proof = selective_disclose(
        "DEC-0001",
        ["hs_code", "tariff_basis"],
        decision,
        payload,
        salt=b"\x02" * 16,
        provenance=subgraph,
    )
    assert proof.provenance == subgraph
    assert proof.provenance_digest
    assert verify_selective_disclosure(proof, decision, payload)


# ---------------------------------------------------------------------------
# T-LED-0142
# ---------------------------------------------------------------------------
# id: T-LED-0142
# title: test_T_LED_0142_callers_without_provenance_unchanged
# purpose: a request without a subgraph keeps the prior proof shape
# level: fast
# requirement: ELEV-12-I05
# input: a Decision record and a two-field request without a subgraph
# expected: the proof carries no subgraph, an empty digest and checks clean
# risk: the extension changes the behavior for current callers
# capability: ledger
@pytest.mark.fast
def test_T_LED_0142_callers_without_provenance_unchanged() -> None:
    """T-LED-0142: callers without a subgraph keep the prior shape."""
    decision, payload, _subgraph = _provenance_case()
    proof = selective_disclose(
        "DEC-0001",
        ["hs_code"],
        decision,
        payload,
        salt=b"\x03" * 16,
    )
    assert proof.provenance is None
    assert proof.provenance_digest == ""
    assert verify_selective_disclosure(proof, decision, payload)


# ---------------------------------------------------------------------------
# T-LED-0143
# ---------------------------------------------------------------------------
# id: T-LED-0143
# title: test_T_LED_0143_tampered_subgraph_rejected
# purpose: a tampered provenance subgraph fails the offline check
# level: fast
# requirement: ELEV-12-I05
# input: a provenance-level proof whose subgraph was altered after issue
# expected: the offline check rejects the proof
# risk: an altered subgraph passes as the requested one
# capability: ledger
@pytest.mark.fast
def test_T_LED_0143_tampered_subgraph_rejected() -> None:
    """T-LED-0143: a tampered subgraph is rejected."""
    decision, payload, subgraph = _provenance_case()
    proof = selective_disclose(
        "DEC-0001",
        ["hs_code"],
        decision,
        payload,
        salt=b"\x04" * 16,
        provenance=subgraph,
    )
    altered = dict(subgraph)
    altered["ledger_root"] = "e" * 64
    tampered = dataclasses.replace(proof, provenance=altered)
    assert not verify_selective_disclosure(tampered, decision, payload)


# ---------------------------------------------------------------------------
# T-LED-0144
# ---------------------------------------------------------------------------
# id: T-LED-0144
# title: test_T_LED_0144_tampered_provenance_digest_rejected
# purpose: a tampered subgraph digest fails the offline check
# level: fast
# requirement: ELEV-12-I05
# input: a provenance-level proof whose binding digest was altered
# expected: the offline check rejects the proof
# risk: a mismatched subgraph passes with an old digest
# capability: ledger
@pytest.mark.fast
def test_T_LED_0144_tampered_provenance_digest_rejected() -> None:
    """T-LED-0144: a tampered subgraph digest is rejected."""
    decision, payload, subgraph = _provenance_case()
    proof = selective_disclose(
        "DEC-0001",
        ["hs_code"],
        decision,
        payload,
        salt=b"\x05" * 16,
        provenance=subgraph,
    )
    tampered = dataclasses.replace(proof, provenance_digest="0" * 64)
    assert not verify_selective_disclosure(tampered, decision, payload)


# ---------------------------------------------------------------------------
# T-LED-0145
# ---------------------------------------------------------------------------
# id: T-LED-0145
# title: test_T_LED_0145_no_leakage_beyond_request
# purpose: the proof reveals the named fields and the subgraph and nothing more
# level: fast
# requirement: ELEV-12-I05
# input: a provenance-level proof over a payload with undisclosed fields
# expected: no undisclosed fact value appears in the proof
# risk: undisclosed values leak into the provenance-level proof
# capability: ledger
@pytest.mark.fast
def test_T_LED_0145_no_leakage_beyond_request() -> None:
    """T-LED-0145: no leakage beyond the request."""
    decision, payload, subgraph = _provenance_case()
    proof = selective_disclose(
        "DEC-0001",
        ["hs_code"],
        decision,
        payload,
        salt=b"\x06" * 16,
        provenance=subgraph,
    )
    assert set(proof.fields) == {"hs_code"}
    import json

    serialized = json.dumps(proof.fields) + json.dumps(proof.provenance)
    assert "12000" not in serialized  # declared_value stays concealed
    assert "CIF" not in serialized  # tariff_basis stays concealed


# ---------------------------------------------------------------------------
# T-LED-0146
# ---------------------------------------------------------------------------
# id: T-LED-0146
# title: test_T_LED_0146_one_fact_provenance_proof_round_trip
# purpose: the one-fact disclosure proof carries the subgraph fail-closed
# level: fast
# requirement: ELEV-12-I05
# input: a Decision record, one fact and a provenance subgraph
# expected: the proof verifies clean and rejects a tampered subgraph
# risk: the one-fact proof bypasses the subgraph binding
# capability: ledger
@pytest.mark.fast
def test_T_LED_0146_one_fact_provenance_proof_round_trip() -> None:
    """T-LED-0146: the one-fact provenance proof round-trips."""
    from kernel.ledger.disclosure import (
        create_disclosure_proof,
        verify_disclosure_proof,
    )

    decision, payload, subgraph = _provenance_case()
    proof = create_disclosure_proof(
        decision,
        payload,
        "hs_code",
        salt=b"\x07" * 16,
        provenance=subgraph,
    )
    assert proof.provenance == subgraph
    assert verify_disclosure_proof(proof, decision, payload)
    altered = dict(subgraph)
    altered["ledger_root"] = "e" * 64
    tampered = dataclasses.replace(proof, provenance=altered)
    assert not verify_disclosure_proof(tampered, decision, payload)
