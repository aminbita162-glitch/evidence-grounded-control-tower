"""Deterministic cryptographic replay certificate (ELEV-12 Item 3).

A :class:`ReplayCertificate` is the compact, tamper-evident summary of a
successful full replay: the root the chain started from, the ordered
step (record) hashes, the final Merkle root over the steps, and the
Merkle inclusion path of the final step.  The certificate is
deterministic — the same replayed records produce the same certificate
— and it is verifiable offline with no dependency on a running service
or database.

Spec: ELEV-12 Item 3; Part 3 §3.5.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from kernel.canonical import canonical_bytes
from kernel.ledger.proofs import create_inclusion_proof, verify_inclusion
from kernel.ledger.records import LedgerRecord
from kernel.ledger.tree import ZERO_HASH, MerkleTree

__all__ = [
    "REPLAY_CERTIFICATE_SCHEMA_VERSION",
    "REPLAY_CERTIFICATE_TAG",
    "ReplayCertificate",
    "CertificateVerification",
    "build_replay_certificate",
    "certificate_payload",
    "certificate_hash",
    "verify_replay_certificate",
]

#: Schema version of the replay certificate.
REPLAY_CERTIFICATE_SCHEMA_VERSION = 1

#: Domain tag for replay-certificate digests.
REPLAY_CERTIFICATE_TAG = "ctc/replay-certificate/v1"

#: The step field names a serialized certificate carries.
_STEP_FIELDS = ("seq", "stage", "record_type", "record_hash")


@dataclass(frozen=True)
class ReplayCertificate:
    """The compact certificate of a successful full replay.

    Attributes:
        schema_version: The certificate schema version.
        initial_root: The root the chain started from (the zero hash
            for a fresh case chain; equals the first record's
            ``prev_hash``).
        steps: The ordered step entries — one per replayed record.
        final_root: The Merkle root over the step record hashes.
        merkle_path: The inclusion path of the final step, as
            ``(sibling, is_left)`` pairs in leaf-to-root order.
        certificate_hash: The domain-tagged digest binding the whole
            certificate.
    """

    schema_version: int
    initial_root: str
    steps: tuple[dict[str, object], ...]
    final_root: str
    merkle_path: tuple[tuple[str, bool], ...]
    certificate_hash: str


@dataclass(frozen=True)
class CertificateVerification:
    """The result of an offline certificate check.

    Attributes:
        ok: True when every check passed.
        failures: A list naming each failed check.
    """

    ok: bool
    failures: list[str]


def _steps_of(records: list[LedgerRecord]) -> tuple[dict[str, object], ...]:
    """Return one compact step entry per record, in record order."""
    return tuple(
        {
            "seq": record.seq,
            "stage": record.stage,
            "record_type": record.record_type,
            "record_hash": record.record_hash,
        }
        for record in records
    )


def build_replay_certificate(records: list[LedgerRecord]) -> ReplayCertificate:
    """Build the replay certificate for *records*.

    Pure and deterministic: no storage write, no network, no clock.

    Args:
        records: The replayed records in chain order.

    Returns:
        The certificate carrying the initial root, the step hashes,
        the final Merkle root, the Merkle path of the final step and
        the certificate hash.

    Raises:
        ValueError: When *records* is empty.
    """
    if not records:
        raise ValueError("a replay certificate needs at least one record")
    record_hashes = [r.record_hash for r in records]
    tree = MerkleTree(record_hashes)
    proof = create_inclusion_proof(tree, record_hashes, len(record_hashes) - 1)
    cert = ReplayCertificate(
        schema_version=REPLAY_CERTIFICATE_SCHEMA_VERSION,
        initial_root=records[0].prev_hash,
        steps=_steps_of(records),
        final_root=tree.root,
        merkle_path=tuple((sibling, is_left) for sibling, is_left in proof.path),
        certificate_hash="",
    )
    return ReplayCertificate(
        schema_version=cert.schema_version,
        initial_root=cert.initial_root,
        steps=cert.steps,
        final_root=cert.final_root,
        merkle_path=cert.merkle_path,
        certificate_hash=certificate_hash(cert),
    )


def certificate_payload(cert: ReplayCertificate) -> dict[str, object]:
    """Serialize a certificate to plain data for storage or transport."""
    return {
        "schema_version": cert.schema_version,
        "initial_root": cert.initial_root,
        "steps": [dict(step) for step in cert.steps],
        "final_root": cert.final_root,
        "merkle_path": [[sibling, is_left] for sibling, is_left in cert.merkle_path],
        "certificate_hash": cert.certificate_hash,
    }


def certificate_hash(cert: ReplayCertificate) -> str:
    """Compute the domain-tagged digest binding the certificate.

    ``H(tag || canonical(payload without certificate_hash))``
    """
    payload = certificate_payload(cert)
    payload.pop("certificate_hash")
    data = REPLAY_CERTIFICATE_TAG.encode("utf-8") + canonical_bytes(payload)
    return hashlib.sha256(data).hexdigest()


def verify_replay_certificate(payload: dict[str, object]) -> CertificateVerification:
    """Check a serialized replay certificate offline.

    Checks, in order: the certificate carries a supported schema
    version; the step list is non-empty and each step carries the four
    step fields with a 64-hex record hash; the initial root is the zero
    hash; the final root equals the Merkle root recomputed from the
    step record hashes; the recorded Merkle path reconstructs the
    final root from the final step's leaf hash; and the certificate
    hash re-derives from the payload.

    Args:
        payload: The serialized certificate mapping.

    Returns:
        A :class:`CertificateVerification` naming each failed check.
    """
    failures: list[str] = []
    if payload.get("schema_version") != REPLAY_CERTIFICATE_SCHEMA_VERSION:
        failures.append("unsupported certificate schema version")
    steps = payload.get("steps")
    if not isinstance(steps, list) or not steps:
        failures.append("certificate carries no steps")
        steps = []
    record_hashes: list[str] = []
    for position, step in enumerate(steps, start=1):
        if not isinstance(step, dict):
            failures.append(f"step {position} is not a mapping")
            continue
        for field in _STEP_FIELDS:
            if field not in step:
                failures.append(f"step {position} misses the {field} field")
        record_hash = step.get("record_hash")
        if not isinstance(record_hash, str) or len(record_hash) != 64:
            failures.append(f"step {position} carries an invalid record hash")
        else:
            record_hashes.append(record_hash)
    if payload.get("initial_root") != ZERO_HASH:
        failures.append("initial root is not the zero hash")
    final_root = payload.get("final_root")
    if not isinstance(final_root, str):
        failures.append("final root is missing")
        final_root = ""
    recomputed = MerkleTree(record_hashes).root if record_hashes else ZERO_HASH
    if final_root != recomputed:
        failures.append("final root mismatch")
    merkle_path = payload.get("merkle_path")
    if not isinstance(merkle_path, list):
        failures.append("merkle path is missing")
        merkle_path = []
    path: list[tuple[str, bool]] = []
    for entry in merkle_path:
        if (
            not isinstance(entry, list)
            or len(entry) != 2
            or not isinstance(entry[0], str)
            or not isinstance(entry[1], bool)
        ):
            failures.append("merkle path entry is malformed")
            path = []
            break
        path.append((entry[0], entry[1]))
    if record_hashes and not verify_inclusion(
        record_hashes[-1], len(record_hashes) - 1, len(record_hashes), path, final_root
    ):
        failures.append("merkle path does not reconstruct the final root")
    expected_hash = payload.get("certificate_hash")
    if not isinstance(expected_hash, str):
        failures.append("certificate hash is missing")
    else:
        binding = dict(payload)
        binding.pop("certificate_hash")
        expected_digest = REPLAY_CERTIFICATE_TAG.encode("utf-8") + canonical_bytes(binding)
        if expected_hash != hashlib.sha256(expected_digest).hexdigest():
            failures.append("certificate hash mismatch")
    return CertificateVerification(ok=not failures, failures=failures)
