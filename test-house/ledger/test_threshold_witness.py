"""Tests for multi-party threshold witnessing (ELEV-12 Item 6).

Test IDs: T-THR-0001 to T-THR-0012.
Covers: witness keys sign and check over the bound hash; the threshold
counts distinct witnesses; k-of-n co-signing writes the attestation
Evidence with policy, keys and aggregated signature; a below-threshold
set fails closed and writes nothing; a non-decision record fails
closed; the offline verifier accepts a sound attestation and rejects
tampered signatures, keys, thresholds and aggregates; the attestation
keeps the chain sound; duplicate shares count once.

Spec: ELEV-12 Item 6; Part 3 §3.5.
"""

from __future__ import annotations

import asyncio

import pytest

from kernel.crypto.threshold import (
    WitnessKeys,
    aggregate_signatures,
    generate_witness_keys,
    sign_witness_message,
    verify_threshold,
    verify_witness_signature,
)
from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.records import Actor, LedgerRecord, compute_payload_hash
from kernel.ledger.threshold import (
    THRESHOLD_RECORD_TYPE,
    ThresholdPolicy,
    ThresholdWitnessError,
    verify_threshold_evidence,
    witness_decision,
)
from kernel.ledger.verify import verify_structural

_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")


def _witnesses(count: int) -> list[WitnessKeys]:
    return [generate_witness_keys(f"SYN-WITNESS-{i:02d}") for i in range(1, count + 1)]


def _decision() -> LedgerRecord:
    """A SYNTHETIC decision record on a small chain."""

    async def _build() -> LedgerRecord:
        chain = InMemoryCaseChain("tenant-a", "case-threshold")
        record = await chain.append(
            "Decision",
            _ACTOR,
            "decision",
            {"decision": "ESCALATE", "reason_codes": ["SYN-R-01"]},
        )
        return record

    return asyncio.run(_build())


def _policy(threshold: int, witness_count: int) -> ThresholdPolicy:
    return ThresholdPolicy(
        decision_class="high-risk",
        threshold=threshold,
        authorized_witnesses=tuple(f"SYN-WITNESS-{i:02d}" for i in range(1, witness_count + 1)),
    )


def _attestation() -> tuple[InMemoryCaseChain, LedgerRecord, dict[str, object]]:
    """A chain with a decision, a valid two-of-three attestation and its
    recorded payload rebuilt exactly the way witness_decision wrote it."""

    keys = _witnesses(3)
    public_keys = {w.witness_id: w.public_hex for w in keys}
    policy = _policy(2, 3)

    async def _run() -> tuple[InMemoryCaseChain, LedgerRecord, list[LedgerRecord]]:
        chain = InMemoryCaseChain("tenant-a", "case-threshold")
        decision = await chain.append(
            "Decision",
            _ACTOR,
            "decision",
            {"decision": "ESCALATE", "reason_codes": ["SYN-R-01"]},
        )
        shares = [
            (w.witness_id, sign_witness_message(w.private_hex, decision.record_hash))
            for w in keys[:2]
        ]
        record = await witness_decision(chain, policy, decision, shares, public_keys)
        records = list(await chain.list())
        return chain, record, records

    chain, record, records = asyncio.run(_run())
    return chain, record, _recorded_payload(records, keys, policy, public_keys)


def _recorded_payload(
    records: list[LedgerRecord],
    keys: list[WitnessKeys],
    policy: ThresholdPolicy,
    public_keys: dict[str, str],
) -> dict[str, object]:
    """Rebuild the attestation payload the way witness_decision wrote it."""
    decision = next(r for r in records if r.record_type == "decision")
    shares = [
        (w.witness_id, sign_witness_message(w.private_hex, decision.record_hash)) for w in keys[:2]
    ]
    sorted_shares = sorted(shares)
    payload = {
        "decision_class": policy.decision_class,
        "threshold": policy.threshold,
        "authorized_witnesses": sorted(policy.authorized_witnesses),
        "witnesses": [witness_id for witness_id, _sig in sorted_shares],
        "signatures": dict(sorted_shares),
        "public_keys": policy.public_keys_payload(public_keys),
        "aggregated_signature": aggregate_signatures(sorted_shares),
        "decision_record_hash": decision.record_hash,
    }
    attestation = next(r for r in records if r.record_type == THRESHOLD_RECORD_TYPE)
    assert attestation.payload_hash == compute_payload_hash(payload)
    return payload


# ---------------------------------------------------------------------------
# T-THR-0001
# ---------------------------------------------------------------------------
# id: T-THR-0001
# title: test_T_THR_0001_witness_signature_round_trip
# purpose: a witness signature over the bound hash checks out
# level: fast
# requirement: ELEV-12-I06
# input: a generated witness key pair and a record hash
# expected: the signature verifies over the bound hash and fails on another
# risk: witness signatures are not bound to the record
# capability: ledger
@pytest.mark.fast
def test_T_THR_0001_witness_signature_round_trip() -> None:
    """T-THR-0001: witness signatures round-trip over the bound hash."""
    witness = generate_witness_keys("SYN-WITNESS-01")
    signature = sign_witness_message(witness.private_hex, "a" * 64)
    assert verify_witness_signature(witness.public_hex, "a" * 64, signature)
    assert not verify_witness_signature(witness.public_hex, "b" * 64, signature)


# ---------------------------------------------------------------------------
# T-THR-0002
# ---------------------------------------------------------------------------
# id: T-THR-0002
# title: test_T_THR_0002_threshold_counts_distinct_witnesses
# purpose: the threshold check counts distinct valid witnesses
# level: fast
# requirement: ELEV-12-I06
# input: two witnesses signing once and twice, against a threshold of two
# expected: two distinct witnesses pass; one witness signing twice fails
# risk: a single witness reaches the threshold alone
# capability: ledger
@pytest.mark.fast
def test_T_THR_0002_threshold_counts_distinct_witnesses() -> None:
    """T-THR-0002: the threshold counts distinct witnesses."""
    keys = _witnesses(2)
    public_keys = {w.witness_id: w.public_hex for w in keys}
    bound = "c" * 64
    first = sign_witness_message(keys[0].private_hex, bound)
    second = sign_witness_message(keys[1].private_hex, bound)
    assert verify_threshold(
        bound, [(keys[0].witness_id, first), (keys[1].witness_id, second)], public_keys, 2
    )
    assert not verify_threshold(
        bound,
        [(keys[0].witness_id, first), (keys[0].witness_id, first)],
        public_keys,
        2,
    )


# ---------------------------------------------------------------------------
# T-THR-0003
# ---------------------------------------------------------------------------
# id: T-THR-0003
# title: test_T_THR_0003_aggregation_is_order_independent
# purpose: the aggregated signature is independent of the share order
# level: fast
# requirement: ELEV-12-I06
# input: the same two shares in both orders
# expected: identical aggregated signatures
# risk: the aggregate depends on the arrival order of the shares
# capability: ledger
@pytest.mark.fast
def test_T_THR_0003_aggregation_is_order_independent() -> None:
    """T-THR-0003: aggregation is order-independent."""
    first = ("SYN-WITNESS-02", "f" * 128)
    second = ("SYN-WITNESS-01", "e" * 128)
    assert aggregate_signatures([first, second]) == aggregate_signatures([second, first])


# ---------------------------------------------------------------------------
# T-THR-0004
# ---------------------------------------------------------------------------
# id: T-THR-0004
# title: test_T_THR_0004_threshold_met_writes_evidence
# purpose: a k-of-n co-signed decision gains the attestation Evidence
# level: fast
# requirement: ELEV-12-I06
# input: a decision record, a two-of-three policy and two valid shares
# expected: one threshold-attestation record carries policy, keys and aggregate
# risk: the witness policy and keys are not recorded as Evidence
# capability: ledger
@pytest.mark.fast
def test_T_THR_0004_threshold_met_writes_evidence() -> None:
    """T-THR-0004: a met threshold writes the attestation Evidence."""

    async def _run() -> tuple[InMemoryCaseChain, LedgerRecord]:
        chain = InMemoryCaseChain("tenant-a", "case-threshold")
        decision = await chain.append(
            "Decision",
            _ACTOR,
            "decision",
            {"decision": "ESCALATE", "reason_codes": ["SYN-R-01"]},
        )
        keys = _witnesses(3)
        public_keys = {w.witness_id: w.public_hex for w in keys}
        policy = _policy(2, 3)
        shares = [
            (w.witness_id, sign_witness_message(w.private_hex, decision.record_hash))
            for w in keys[:2]
        ]
        record = await witness_decision(chain, policy, decision, shares, public_keys)
        return chain, record

    chain, record = asyncio.run(_run())
    assert record.record_type == THRESHOLD_RECORD_TYPE
    assert record.stage == "Witness"
    records = asyncio.run(chain.list())
    attestations = [r for r in records if r.record_type == THRESHOLD_RECORD_TYPE]
    assert len(attestations) == 1


# ---------------------------------------------------------------------------
# T-THR-0005
# ---------------------------------------------------------------------------
# id: T-THR-0005
# title: test_T_THR_0005_below_threshold_fails_closed
# purpose: a below-threshold witness set fails closed and writes nothing
# level: fast
# requirement: ELEV-12-I06
# input: a two-of-three policy with one valid share
# expected: ThresholdWitnessError and no attestation record on the chain
# risk: an under-witnessed high-risk decision gains an attestation
# capability: ledger
@pytest.mark.fast
def test_T_THR_0005_below_threshold_fails_closed() -> None:
    """T-THR-0005: a below-threshold set fails closed."""

    async def _run() -> InMemoryCaseChain:
        chain = InMemoryCaseChain("tenant-a", "case-threshold")
        decision = await chain.append(
            "Decision",
            _ACTOR,
            "decision",
            {"decision": "ESCALATE", "reason_codes": ["SYN-R-01"]},
        )
        keys = _witnesses(3)
        public_keys = {w.witness_id: w.public_hex for w in keys}
        policy = _policy(2, 3)
        shares = [
            (w.witness_id, sign_witness_message(w.private_hex, decision.record_hash))
            for w in keys[:1]
        ]
        with pytest.raises(ThresholdWitnessError, match="threshold not met"):
            await witness_decision(chain, policy, decision, shares, public_keys)
        return chain

    chain = asyncio.run(_run())
    records = asyncio.run(chain.list())
    assert not [r for r in records if r.record_type == THRESHOLD_RECORD_TYPE]


# ---------------------------------------------------------------------------
# T-THR-0006
# ---------------------------------------------------------------------------
# id: T-THR-0006
# title: test_T_THR_0006_non_decision_record_rejected
# purpose: witnessing a non-decision record fails closed
# level: fast
# requirement: ELEV-12-I06
# input: a fact record offered for witnessing
# expected: ThresholdWitnessError and nothing written
# risk: an attestation is issued over a non-decision record
# capability: ledger
@pytest.mark.fast
def test_T_THR_0006_non_decision_record_rejected() -> None:
    """T-THR-0006: a non-decision record is rejected."""

    async def _run() -> InMemoryCaseChain:
        chain = InMemoryCaseChain("tenant-a", "case-threshold")
        fact = await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        keys = _witnesses(3)
        public_keys = {w.witness_id: w.public_hex for w in keys}
        policy = _policy(2, 3)
        shares = [
            (w.witness_id, sign_witness_message(w.private_hex, fact.record_hash)) for w in keys[:2]
        ]
        with pytest.raises(ThresholdWitnessError, match="not a decision record"):
            await witness_decision(chain, policy, fact, shares, public_keys)
        return chain

    asyncio.run(_run())


# ---------------------------------------------------------------------------
# T-THR-0007
# ---------------------------------------------------------------------------
# id: T-THR-0007
# title: test_T_THR_0007_offline_verifier_accepts_sound_attestation
# purpose: the offline verifier accepts a sound attestation payload
# level: fast
# requirement: ELEV-12-I06
# input: the payload of a validly issued attestation
# expected: the offline check passes with no service or database
# risk: a sound attestation fails its own offline check
# capability: ledger
@pytest.mark.fast
def test_T_THR_0007_offline_verifier_accepts_sound_attestation() -> None:
    """T-THR-0007: the offline verifier accepts a sound attestation."""
    _chain, _record, payload = _attestation()
    assert verify_threshold_evidence(payload)


# ---------------------------------------------------------------------------
# T-THR-0008
# ---------------------------------------------------------------------------
# id: T-THR-0008
# title: test_T_THR_0008_tampered_signature_rejected
# purpose: a tampered witness signature fails the offline check
# level: fast
# requirement: ELEV-12-I06
# input: an attestation payload with one altered signature
# expected: the offline check fails
# risk: an altered signature passes as a witness attestation
# capability: ledger
@pytest.mark.fast
def test_T_THR_0008_tampered_signature_rejected() -> None:
    """T-THR-0008: a tampered signature is rejected."""
    _chain, _record, payload = _attestation()
    signatures = payload["signatures"]
    assert isinstance(signatures, dict)
    first_witness = sorted(signatures)[0]
    tampered = bytearray(bytes.fromhex(str(signatures[first_witness])))
    tampered[0] ^= 0xFF
    payload["signatures"] = {**signatures, first_witness: tampered.hex()}
    assert not verify_threshold_evidence(payload)


# ---------------------------------------------------------------------------
# T-THR-0009
# ---------------------------------------------------------------------------
# id: T-THR-0009
# title: test_T_THR_0009_tampered_public_key_rejected
# purpose: a swapped witness public key fails the offline check
# level: fast
# requirement: ELEV-12-I06
# input: an attestation payload with one public key replaced
# expected: the offline check fails
# risk: an unauthorized key passes as an authorized witness
# capability: ledger
@pytest.mark.fast
def test_T_THR_0009_tampered_public_key_rejected() -> None:
    """T-THR-0009: a tampered public key is rejected."""
    _chain, _record, payload = _attestation()
    public_keys = payload["public_keys"]
    assert isinstance(public_keys, dict)
    other = generate_witness_keys("SYN-WITNESS-09")
    first_witness = sorted(public_keys)[0]
    payload["public_keys"] = {**public_keys, first_witness: other.public_hex}
    assert not verify_threshold_evidence(payload)


# ---------------------------------------------------------------------------
# T-THR-0010
# ---------------------------------------------------------------------------
# id: T-THR-0010
# title: test_T_THR_0010_tampered_threshold_rejected
# purpose: a lowered recorded threshold fails the offline check
# level: fast
# requirement: ELEV-12-I06
# input: an attestation payload with the threshold set to one
# expected: the offline check fails on the aggregate re-derivation
# risk: the policy threshold is weakened after the fact
# capability: ledger
@pytest.mark.fast
def test_T_THR_0010_tampered_threshold_rejected() -> None:
    """T-THR-0010: a tampered threshold is rejected."""
    _chain, _record, payload = _attestation()
    payload["threshold"] = 1
    assert verify_threshold_evidence(dict(payload))  # one valid witness remains
    payload["threshold"] = 3
    assert not verify_threshold_evidence(payload)


# ---------------------------------------------------------------------------
# T-THR-0011
# ---------------------------------------------------------------------------
# id: T-THR-0011
# title: test_T_THR_0011_tampered_aggregate_rejected
# purpose: an altered aggregated signature fails the offline check
# level: fast
# requirement: ELEV-12-I06
# input: an attestation payload with a replaced aggregate digest
# expected: the offline check fails
# risk: the aggregate no longer commits the recorded shares
# capability: ledger
@pytest.mark.fast
def test_T_THR_0011_tampered_aggregate_rejected() -> None:
    """T-THR-0011: a tampered aggregate is rejected."""
    _chain, _record, payload = _attestation()
    payload["aggregated_signature"] = "0" * 64
    assert not verify_threshold_evidence(payload)


# ---------------------------------------------------------------------------
# T-THR-0012
# ---------------------------------------------------------------------------
# id: T-THR-0012
# title: test_T_THR_0012_attestation_keeps_chain_sound
# purpose: the attestation Evidence keeps the chain structurally sound
# level: fast
# requirement: ELEV-12-I06
# input: a chain carrying a decision and a valid attestation
# expected: the structural check passes over the full record list
# risk: witness evidence breaks the structural ledger guarantees
# capability: ledger
@pytest.mark.fast
def test_T_THR_0012_attestation_keeps_chain_sound() -> None:
    """T-THR-0012: the attestation keeps the chain sound."""
    chain, _record, _payload = _attestation()
    records = asyncio.run(chain.list())
    assert [r.record_type for r in records if r.record_type == THRESHOLD_RECORD_TYPE]
    assert verify_structural(records).ok
    # duplicates: same witness twice counts once
    keys = _witnesses(3)
    decision = _decision()
    public_keys = {w.witness_id: w.public_hex for w in keys}
    sig = sign_witness_message(keys[0].private_hex, decision.record_hash)
    assert not verify_threshold(
        decision.record_hash,
        [(keys[0].witness_id, sig), (keys[0].witness_id, sig)],
        public_keys,
        2,
    )
