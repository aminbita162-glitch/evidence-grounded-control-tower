"""Selective-disclosure decision passport (P37-T02).

Extends the evidence passport with a multi-field selective disclosure
proof.  ``selective_disclose`` produces a proof that reveals the named
fields of a Decision record and nothing beyond them, tied to the
Decision's evidence record through its record hash and payload hash.
``verify_selective_disclosure`` re-derives the digests offline and
deterministically, without network access, and is fail-closed: any
mismatch, unknown structure or corrupted proof rejects the proof.
An optional provenance subgraph may travel with the proof when the
requester asks for it, revealed as plain data and bound to the record
through a dedicated digest (ELEV-12 Item 5).

Spec: Part 3 §3.5, §3.17; P37-T02; ELEV-12 Item 5.
"""

from __future__ import annotations

import hashlib
import secrets
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from kernel.canonical import canonical_bytes
from kernel.ledger.records import LedgerRecord, compute_payload_hash

__all__ = [
    "PASSPORT_TAG",
    "PassportProof",
    "selective_disclose",
    "verify_selective_disclosure",
]

#: Domain tag for selective-disclosure passport digests.
PASSPORT_TAG = "ctc/passport/v1"

#: Record type of a Decision record.
_DECISION_RECORD_TYPE = "decision"

#: Field the payload must carry so the proof names its decision.
_DECISION_ID_FIELD = "decision_id"


def _tagged(*parts: bytes) -> str:
    data = PASSPORT_TAG.encode("utf-8") + b"".join(parts)
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class PassportProof:
    """A selective-disclosure proof for named fields of a Decision.

    Attributes:
        decision_id: The decision the proof belongs to.
        fields: The disclosed field names mapped to their values.
        record_digest: ``H(tag || record_hash)`` tying the proof to the
            Decision's evidence record.
        payload_hash: The Decision record's payload hash.
        concealed_digest: ``H(tag || salt || canonical(other fields))``
            committing the undisclosed fields.
        salt: Hex-encoded per-proof salt for the concealed digest.
        provenance: The requested provenance subgraph payload revealed
            by the proof (None when no subgraph was requested).
        provenance_digest: ``H(tag || record_hash || canonical(subgraph))``
            binding the revealed subgraph to the Decision's evidence
            record (empty when no subgraph was requested).
    """

    decision_id: str
    fields: dict[str, str]
    record_digest: str
    payload_hash: str
    concealed_digest: str
    salt: str
    provenance: dict[str, object] | None = None
    provenance_digest: str = ""


def selective_disclose(
    decision_id: str,
    field_list: Sequence[str],
    record: LedgerRecord,
    payload: Mapping[str, object],
    salt: bytes | None = None,
    provenance: Mapping[str, object] | None = None,
) -> PassportProof:
    """Create a selective-disclosure proof for the named fields.

    Args:
        decision_id: The decision the proof names; must match the
            payload's ``decision_id`` value.
        field_list: The field names to disclose.
        record: The Decision's evidence record.
        payload: The record's payload mapping.
        salt: Per-proof salt bytes; fresh random bytes when omitted.
        provenance: An optional provenance subgraph payload (plain data
            from ``kernel.ledger.provenance``) the proof reveals and
            binds to the record.

    Returns:
        A :class:`PassportProof` carrying the named field values, the
        digests that tie the proof to the record and, when requested,
        the revealed provenance subgraph with its binding digest.

    Raises:
        ValueError: When the record is not a Decision record, the
            decision id does not match the payload, a named field is
            absent from the payload, or a field value is not a string.
    """

    if record.record_type != _DECISION_RECORD_TYPE:
        raise ValueError(f"not a decision record: {record.record_type}")
    payload_decision_id = payload.get(_DECISION_ID_FIELD)
    if not isinstance(payload_decision_id, str) or payload_decision_id != decision_id:
        raise ValueError(f"payload decision id does not match: {decision_id}")
    seen: set[str] = set()
    for name in field_list:
        if name in seen:
            raise ValueError(f"duplicate field: {name}")
        seen.add(name)
        if name not in payload:
            raise ValueError(f"unknown field: {name}")
        value = payload[name]
        if not isinstance(value, str):
            raise ValueError(f"field value is not a string: {name}")
    proof_salt = salt if salt is not None else secrets.token_bytes(16)
    disclosed = {name: str(payload[name]) for name in field_list}
    concealed = {k: v for k, v in payload.items() if k not in seen}
    revealed = dict(provenance) if provenance is not None else None
    provenance_digest = (
        _tagged(
            record.record_hash.encode("utf-8"),
            canonical_bytes(revealed if revealed is not None else {}),
        )
        if provenance is not None
        else ""
    )
    return PassportProof(
        decision_id=decision_id,
        fields=disclosed,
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


def verify_selective_disclosure(
    proof: object,
    record: LedgerRecord,
    payload: Mapping[str, object],
) -> bool:
    """Check a selective-disclosure proof offline and deterministically.

    Re-derives the record digest, the payload hash and the concealed
    digest from the record and the payload, and checks that the
    disclosed field values match the payload.  A proof with unknown
    structure or corrupted values does not pass.

    Args:
        proof: The proof object to check.
        record: The Decision's evidence record.
        payload: The record's payload mapping.

    Returns:
        True when the proof ties to the record, names the same decision
        and discloses matching field values with the undisclosed fields
        committed; False otherwise.
    """

    if not isinstance(proof, PassportProof):
        return False
    if record.record_type != _DECISION_RECORD_TYPE:
        return False
    if not isinstance(proof.decision_id, str) or not isinstance(proof.salt, str):
        return False
    if not isinstance(proof.fields, dict):
        return False
    for name, value in proof.fields.items():
        if not isinstance(name, str) or not isinstance(value, str):
            return False
    if not isinstance(proof.record_digest, str) or not isinstance(proof.payload_hash, str):
        return False
    if not isinstance(proof.concealed_digest, str):
        return False
    if not isinstance(proof.provenance_digest, str):
        return False
    if proof.provenance is not None and not isinstance(proof.provenance, dict):
        return False
    try:
        salt = bytes.fromhex(proof.salt)
    except ValueError:
        return False
    if len(proof.record_digest) != 64 or len(proof.concealed_digest) != 64:
        return False
    payload_decision_id = payload.get(_DECISION_ID_FIELD)
    if not isinstance(payload_decision_id, str) or payload_decision_id != proof.decision_id:
        return False
    for name, value in proof.fields.items():
        if name not in payload or payload[name] != value:
            return False
    if proof.record_digest != _tagged(record.record_hash.encode("utf-8")):
        return False
    if proof.payload_hash != record.payload_hash:
        return False
    if proof.payload_hash != compute_payload_hash(payload):
        return False
    concealed = {k: v for k, v in payload.items() if k not in proof.fields}
    if proof.concealed_digest != _tagged(salt, canonical_bytes(concealed)):
        return False
    if proof.provenance is None:
        return proof.provenance_digest == ""
    expected_provenance_digest = _tagged(
        record.record_hash.encode("utf-8"),
        canonical_bytes(proof.provenance),
    )
    return proof.provenance_digest == expected_provenance_digest
