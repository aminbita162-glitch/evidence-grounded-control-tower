"""Selective disclosure proof — one fact of a Decision (P35-T04).

The stub produces a selective-disclosure proof for a single fact of an
existing Decision record.  The proof carries the named fact value plus
three digests and a salt: a record binding digest over the Decision
record hash, the record payload hash, and a concealed digest over the
remaining facts so no other fact value travels with the proof.  A
verifier with the record and the payload re-derives the three digests;
the proof itself exposes the named fact and nothing else.  An optional
provenance subgraph may travel with the proof when the requester asks
for it, revealed as plain data and bound to the record through a
dedicated digest (ELEV-12 Item 5).

Spec: Part 3 §3.5, §3.17; P35-T04; ELEV-12 Item 5.
"""

from __future__ import annotations

import hashlib
import secrets
from collections.abc import Mapping
from dataclasses import dataclass

from kernel.canonical import canonical_bytes
from kernel.ledger.records import LedgerRecord, compute_payload_hash

__all__ = [
    "DISCLOSURE_TAG",
    "DisclosureProof",
    "create_disclosure_proof",
    "verify_disclosure_proof",
]

#: Domain tag for selective disclosure digests.
DISCLOSURE_TAG = "ctc/disclose/v1"

#: Record type of a Decision record.
_DECISION_RECORD_TYPE = "decision"


def _tagged(*parts: bytes) -> str:
    data = DISCLOSURE_TAG.encode("utf-8") + b"".join(parts)
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class DisclosureProof:
    """A selective disclosure proof for one fact of a Decision.

    Attributes:
        fact_name: The name of the disclosed fact.
        fact_value: The disclosed fact value.
        record_digest: ``H(tag || record_hash)`` binding the proof to
            the Decision record.
        payload_hash: The Decision record's payload hash.
        concealed_digest: ``H(tag || salt || canonical(other facts))``
            committing the undisclosed facts.
        salt: Hex-encoded per-proof salt for the concealed digest.
        provenance: The requested provenance subgraph payload revealed
            by the proof (None when no subgraph was requested).
        provenance_digest: ``H(tag || record_hash || canonical(subgraph))``
            binding the revealed subgraph to the Decision record
            (empty when no subgraph was requested).
    """

    fact_name: str
    fact_value: str
    record_digest: str
    payload_hash: str
    concealed_digest: str
    salt: str
    provenance: dict[str, object] | None = None
    provenance_digest: str = ""


def create_disclosure_proof(
    record: LedgerRecord,
    payload: Mapping[str, object],
    fact_name: str,
    salt: bytes | None = None,
    provenance: Mapping[str, object] | None = None,
) -> DisclosureProof:
    """Create a selective disclosure proof for *fact_name*.

    Args:
        record: The existing Decision record the fact belongs to.
        payload: The record's payload mapping.
        fact_name: The name of the fact to disclose.
        salt: Per-proof salt bytes; fresh random bytes when omitted.
        provenance: An optional provenance subgraph payload (plain data
            from ``kernel.ledger.provenance``) the proof reveals and
            binds to the record.

    Returns:
        A :class:`DisclosureProof` carrying the named fact, the three
        digests and, when requested, the revealed provenance subgraph
        with its binding digest.

    Raises:
        ValueError: When the record is not a Decision record, the fact
            name is not in the payload, or the fact value is not a
            string.
    """
    if record.record_type != _DECISION_RECORD_TYPE:
        raise ValueError(f"not a decision record: {record.record_type}")
    if fact_name not in payload:
        raise ValueError(f"unknown fact: {fact_name}")
    value = payload[fact_name]
    if not isinstance(value, str):
        raise ValueError(f"fact value is not a string: {fact_name}")
    proof_salt = salt if salt is not None else secrets.token_bytes(16)
    concealed = {k: v for k, v in payload.items() if k != fact_name}
    revealed = dict(provenance) if provenance is not None else None
    provenance_digest = (
        _tagged(
            record.record_hash.encode("utf-8"),
            canonical_bytes(revealed if revealed is not None else {}),
        )
        if provenance is not None
        else ""
    )
    return DisclosureProof(
        fact_name=fact_name,
        fact_value=value,
        record_digest=_tagged(record.record_hash.encode("utf-8")),
        payload_hash=record.payload_hash,
        concealed_digest=_tagged(
            proof_salt,
            canonical_bytes(concealed),
        ),
        salt=proof_salt.hex(),
        provenance=revealed,
        provenance_digest=provenance_digest,
    )


def verify_disclosure_proof(
    proof: DisclosureProof,
    record: LedgerRecord,
    payload: Mapping[str, object],
) -> bool:
    """Verify a disclosure proof against its Decision record.

    Checks the record binding digest, the payload hash binding and the
    concealed digest over the undisclosed facts, that the revealed
    value matches the payload's named fact, and — for a proof carrying
    a provenance subgraph — that the subgraph digest re-derives from
    the record it is bound to.  The verifier is fail-closed offline: a
    proof without a subgraph must carry an empty subgraph digest.

    Args:
        proof: The disclosure proof to verify.
        record: The Decision record the proof claims to belong to.
        payload: The record's payload mapping.

    Returns:
        True when the proof binds to the record, reveals the named
        fact with the undisclosed facts committed, and the revealed
        subgraph (when present) matches its binding digest; False
        otherwise.
    """
    if proof.record_digest != _tagged(record.record_hash.encode("utf-8")):
        return False
    if proof.payload_hash != record.payload_hash:
        return False
    if proof.payload_hash != compute_payload_hash(payload):
        return False
    if payload.get(proof.fact_name) != proof.fact_value:
        return False
    if not isinstance(proof.provenance_digest, str):
        return False
    if proof.provenance is not None and not isinstance(proof.provenance, dict):
        return False
    salt = bytes.fromhex(proof.salt)
    concealed = {k: v for k, v in payload.items() if k != proof.fact_name}
    if proof.concealed_digest != _tagged(salt, canonical_bytes(concealed)):
        return False
    if proof.provenance is None:
        return proof.provenance_digest == ""
    expected_provenance_digest = _tagged(
        record.record_hash.encode("utf-8"),
        canonical_bytes(proof.provenance),
    )
    return proof.provenance_digest == expected_provenance_digest
