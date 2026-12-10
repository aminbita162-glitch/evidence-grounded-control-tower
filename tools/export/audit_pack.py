"""Audit-ready export pack (ELEV-12 Item 11).

The audit pack binds the audit artifacts of a case into one
offline-checkable package: the selective-disclosure proof (with its
optional provenance subgraph), the provenance subgraph payload, the
deterministic replay certificate and the formal summaries.  Every
component travels as plain data; the pack hash commits the whole
package together with the ledger root it is bound to.
:func:`verify_audit_pack` re-derives the pack hash offline — no
running service, no database — and checks the structure of every
component.  Fail-closed: any missing component, malformed summary or
hash mismatch rejects the pack.

Spec: ELEV-12 Item 11; Part 3 §3.5, §3.17.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from kernel.canonical import canonical_bytes

__all__ = [
    "AUDIT_PACK_SCHEMA_VERSION",
    "AUDIT_PACK_TAG",
    "AuditPack",
    "build_audit_pack",
    "audit_pack_payload",
    "verify_audit_pack",
]

#: Schema version of the audit pack.
AUDIT_PACK_SCHEMA_VERSION = 1

#: Domain tag for audit pack digests.
AUDIT_PACK_TAG = "ctc/audit-pack/v1"

#: The keys a pack payload carries besides the hash.
_PACK_KEYS = (
    "selective_disclosure",
    "provenance",
    "replay_certificate",
    "formal_summaries",
)


@dataclass(frozen=True)
class AuditPack:
    """The audit-ready package of one case.

    Attributes:
        schema_version: The pack schema version.
        case_id: The case the pack belongs to.
        ledger_root: The ledger root the pack is bound to.
        selective_disclosure: The serialized selective-disclosure
            proof payload.
        provenance: The serialized provenance subgraph payload.
        replay_certificate: The serialized replay certificate payload.
        formal_summaries: Formal summaries, each a mapping with a
            ``kind`` and a 64-hex ``digest``.
        pack_hash: The domain-tagged digest binding the whole pack.
    """

    schema_version: int
    case_id: str
    ledger_root: str
    selective_disclosure: dict[str, object]
    provenance: dict[str, object]
    replay_certificate: dict[str, object]
    formal_summaries: tuple[dict[str, object], ...]
    pack_hash: str


def _pack_binding(
    schema_version: int,
    case_id: str,
    ledger_root: str,
    selective_disclosure: dict[str, object],
    provenance: dict[str, object],
    replay_certificate: dict[str, object],
    formal_summaries: tuple[dict[str, object], ...],
) -> str:
    """Compute the pack hash over the canonical pack payload."""
    payload = {
        "schema_version": schema_version,
        "case_id": case_id,
        "ledger_root": ledger_root,
        "selective_disclosure": selective_disclosure,
        "provenance": provenance,
        "replay_certificate": replay_certificate,
        "formal_summaries": [dict(summary) for summary in formal_summaries],
    }
    data = AUDIT_PACK_TAG.encode("utf-8") + canonical_bytes(payload)
    return hashlib.sha256(data).hexdigest()


def build_audit_pack(
    *,
    case_id: str,
    ledger_root: str,
    selective_disclosure: dict[str, object],
    provenance: dict[str, object],
    replay_certificate: dict[str, object],
    formal_summaries: tuple[dict[str, object], ...],
) -> AuditPack:
    """Build the audit pack of one case.

    Args:
        case_id: The case the pack belongs to.
        ledger_root: The ledger root the pack is bound to.
        selective_disclosure: The serialized selective-disclosure
            proof payload.
        provenance: The serialized provenance subgraph payload.
        replay_certificate: The serialized replay certificate payload.
        formal_summaries: Formal summaries, each with a ``kind`` and
            a 64-hex ``digest``.

    Returns:
        The :class:`AuditPack` with its binding digest.

    Raises:
        ValueError: When the ledger root is not 64-hex or a formal
            summary is malformed.
    """
    if not isinstance(ledger_root, str) or len(ledger_root) != 64:
        raise ValueError("the ledger root must be 64 hex characters")
    for summary in formal_summaries:
        if not isinstance(summary, dict):
            raise ValueError("a formal summary needs a kind and a 64-hex digest")
        kind = summary.get("kind")
        digest = summary.get("digest")
        if (
            not isinstance(kind, str)
            or not kind
            or not isinstance(digest, str)
            or len(digest) != 64
        ):
            raise ValueError("a formal summary needs a kind and a 64-hex digest")
    pack_hash = _pack_binding(
        AUDIT_PACK_SCHEMA_VERSION,
        case_id,
        ledger_root,
        selective_disclosure,
        provenance,
        replay_certificate,
        formal_summaries,
    )
    return AuditPack(
        schema_version=AUDIT_PACK_SCHEMA_VERSION,
        case_id=case_id,
        ledger_root=ledger_root,
        selective_disclosure=dict(selective_disclosure),
        provenance=dict(provenance),
        replay_certificate=dict(replay_certificate),
        formal_summaries=tuple(dict(summary) for summary in formal_summaries),
        pack_hash=pack_hash,
    )


def audit_pack_payload(pack: AuditPack) -> dict[str, object]:
    """Serialize a pack to plain data for storage or transport."""
    return {
        "schema_version": pack.schema_version,
        "case_id": pack.case_id,
        "ledger_root": pack.ledger_root,
        "selective_disclosure": dict(pack.selective_disclosure),
        "provenance": dict(pack.provenance),
        "replay_certificate": dict(pack.replay_certificate),
        "formal_summaries": [dict(summary) for summary in pack.formal_summaries],
        "pack_hash": pack.pack_hash,
    }


def verify_audit_pack(payload: dict[str, object]) -> bool:
    """Check a serialized audit pack offline and deterministically.

    Checks, in order: the schema version; the presence of the case id,
    the ledger root and all four components; the ledger root is 64-hex;
    every formal summary carries a kind and a 64-hex digest; and the
    pack hash re-derives from the payload.

    Args:
        payload: The serialized pack mapping.

    Returns:
        True when every check passes; False otherwise.
    """
    if payload.get("schema_version") != AUDIT_PACK_SCHEMA_VERSION:
        return False
    if not isinstance(payload.get("case_id"), str) or not payload["case_id"]:
        return False
    ledger_root = payload.get("ledger_root")
    if not isinstance(ledger_root, str) or len(ledger_root) != 64:
        return False
    for key in _PACK_KEYS:
        component = payload.get(key)
        if not isinstance(component, (dict, list)) or not component:
            return False
    summaries = payload.get("formal_summaries")
    if not isinstance(summaries, list):
        return False
    for summary in summaries:
        if not isinstance(summary, dict):
            return False
        kind = summary.get("kind")
        digest = summary.get("digest")
        if not isinstance(kind, str) or not kind:
            return False
        if not isinstance(digest, str) or len(digest) != 64:
            return False
    expected = payload.get("pack_hash")
    if not isinstance(expected, str):
        return False
    binding = dict(payload)
    binding.pop("pack_hash")
    data = AUDIT_PACK_TAG.encode("utf-8") + canonical_bytes(binding)
    return expected == hashlib.sha256(data).hexdigest()
