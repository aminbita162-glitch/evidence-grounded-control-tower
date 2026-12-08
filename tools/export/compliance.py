"""Automated compliance evidence exporter (P38-T04).

Builds a deterministic, self-contained SYNTHETIC audit package for a
case decision: a manifest naming the case, tenant and decision, the
ordered evidence records, one Merkle inclusion proof per record, and a
package hash binding manifest, records and proofs together.  The package
serializes to canonical JSON and verifies offline — completeness,
tamper detection and proof verification need no network, no storage and
no trust in the exporter.

Every package carries the SYNTHETIC flag; the verifier refuses a package
without it.

Spec: Part 3 §3.5, §3.17; Phase 38 P38-T04.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from kernel.ledger.proofs import InclusionProof, create_inclusion_proof, verify_inclusion
from kernel.ledger.records import LedgerRecord, compute_record_hash
from kernel.ledger.tree import MerkleTree

__all__ = [
    "COMPLIANCE_PACKAGE_VERSION",
    "ComplianceVerification",
    "export_compliance_package",
    "serialize_package",
    "verify_compliance_package",
]

#: Schema version of the compliance package format.
COMPLIANCE_PACKAGE_VERSION = 1

#: Manifest keys a complete package must carry.
REQUIRED_MANIFEST_KEYS: tuple[str, ...] = (
    "package_version",
    "case_id",
    "tenant_id",
    "decision_record_id",
    "created_at",
    "record_count",
    "merkle_root",
    "synthetic",
    "package_hash",
)

#: Domain tag for the package integrity hash.
_PACKAGE_TAG = "ctc/compliance-package/v1"


@dataclass(frozen=True)
class ComplianceVerification:
    """The offline verification result of a compliance package.

    Attributes:
        ok: True when the package is complete, untampered and every
            proof verifies.
        failures: A list naming each failed check.
    """

    ok: bool
    failures: list[str]


def _canonical(obj: Mapping[str, object] | Sequence[object]) -> bytes:
    """Serialize to canonical JSON bytes (sorted keys, no whitespace)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _package_hash(package: Mapping[str, object]) -> str:
    """Compute the integrity hash over manifest, records and proofs."""
    data = _PACKAGE_TAG.encode("utf-8") + _canonical(package)
    return hashlib.sha256(data).hexdigest()


def _proof_to_dict(proof: InclusionProof) -> dict[str, object]:
    """Serialize an inclusion proof to a JSON-safe dict."""
    return {
        "leaf": proof.leaf,
        "path": [[sibling, is_left] for sibling, is_left in proof.path],
        "root": proof.root,
        "index": proof.index,
        "tree_size": proof.tree_size,
    }


def export_compliance_package(
    records: Sequence[LedgerRecord],
    *,
    case_id: str,
    tenant_id: str,
    decision_record_id: str,
    created_at: str,
) -> dict[str, object]:
    """Build a self-contained SYNTHETIC compliance package.

    The package carries the manifest, the record dicts, one inclusion
    proof per record and a package hash over the whole payload.  For a
    given record list and manifest inputs the package is byte-stable.
    """
    record_dicts = [r.to_dict() for r in records]
    record_hashes = [r.record_hash for r in records]
    tree = MerkleTree(record_hashes)
    proofs = [
        _proof_to_dict(create_inclusion_proof(tree, record_hashes, idx))
        for idx in range(len(record_hashes))
    ]
    manifest: dict[str, object] = {
        "package_version": COMPLIANCE_PACKAGE_VERSION,
        "case_id": case_id,
        "tenant_id": tenant_id,
        "decision_record_id": decision_record_id,
        "created_at": created_at,
        "record_count": len(records),
        "merkle_root": tree.root,
        "synthetic": True,
        "package_hash": "",
    }
    package: dict[str, object] = {
        "manifest": manifest,
        "records": record_dicts,
        "proofs": proofs,
    }
    manifest["package_hash"] = _package_hash(package)
    return package


def serialize_package(package: Mapping[str, object]) -> str:
    """Serialize a package to canonical, byte-stable JSON text."""
    return json.dumps(package, sort_keys=True, separators=(",", ":")) + "\n"


def _verify_records(records: Sequence[object]) -> tuple[list[str], list[str]]:
    """Recompute the chain over serialized record dicts.

    Returns the recomputed record hashes and the failures.
    """
    failures: list[str] = []
    hashes: list[str] = []
    prev = "0" * 64
    for position, item in enumerate(records, start=1):
        if not isinstance(item, dict):
            failures.append(f"record at position {position} is not an object")
            hashes.append("")
            continue
        record = item
        if record.get("prev_hash") != prev:
            failures.append(f"chain break at record {position}")
        without_hash = {k: v for k, v in record.items() if k != "record_hash"}
        recomputed = compute_record_hash(without_hash, str(record.get("prev_hash", "")))
        if record.get("record_hash") != recomputed:
            failures.append(f"record hash mismatch at record {position}")
        hashes.append(str(record.get("record_hash", "")))
        prev = str(record.get("record_hash", ""))
    return failures, hashes


def verify_compliance_package(text: str) -> ComplianceVerification:
    """Verify a serialized compliance package offline.

    Checks, in order: the text parses as a package object; the manifest
    is complete; the SYNTHETIC flag is set; the package hash matches
    the payload; every record hash recomputes over the chain (tamper
    detection); the recorded Merkle root matches the recomputed root;
    and each inclusion proof reconstructs the root.
    """
    failures: list[str] = []
    try:
        package = json.loads(text)
    except ValueError:
        return ComplianceVerification(ok=False, failures=["package is not valid json"])
    if not isinstance(package, dict):
        return ComplianceVerification(ok=False, failures=["package is not an object"])

    manifest = package.get("manifest")
    if not isinstance(manifest, dict):
        return ComplianceVerification(ok=False, failures=["manifest missing"])
    for key in REQUIRED_MANIFEST_KEYS:
        if key not in manifest or manifest[key] == "":
            failures.append(f"manifest key missing: {key}")
    if manifest.get("synthetic") is not True:
        failures.append("synthetic flag not set")

    recorded_hash = manifest.get("package_hash", "")
    if isinstance(recorded_hash, str) and recorded_hash:
        without_hash = {**manifest, "package_hash": ""}
        candidate = {**package, "manifest": without_hash}
        if recorded_hash != _package_hash(candidate):
            failures.append("package hash mismatch")

    records = package.get("records")
    if not isinstance(records, list) or not records:
        return ComplianceVerification(ok=False, failures=[*failures, "records missing or empty"])
    if manifest.get("record_count") != len(records):
        failures.append("record count mismatch")

    record_failures, hashes = _verify_records(records)
    failures.extend(record_failures)

    recomputed_root = MerkleTree(hashes).root
    if manifest.get("merkle_root") != recomputed_root:
        failures.append("merkle root mismatch")

    proofs = package.get("proofs")
    if not isinstance(proofs, list) or len(proofs) != len(records):
        failures.append("proof count mismatch")
    else:
        for proof_dict in proofs:
            if not isinstance(proof_dict, dict):
                failures.append("proof is not an object")
                continue
            index = proof_dict.get("index")
            if not isinstance(index, int) or not 0 <= index < len(records):
                failures.append(f"proof index out of range: {index}")
                continue
            path_value = proof_dict.get("path")
            if not isinstance(path_value, list):
                failures.append("proof path missing")
                continue
            path: list[tuple[str, bool]] = []
            for step in path_value:
                if not isinstance(step, list) or len(step) != 2:
                    failures.append("proof path step malformed")
                    path = []
                    break
                sibling, is_left = step
                if not isinstance(sibling, str) or not isinstance(is_left, bool):
                    failures.append("proof path step malformed")
                    path = []
                    break
                path.append((sibling, is_left))
            if not verify_inclusion(hashes[index], index, len(records), path, recomputed_root):
                failures.append(f"proof does not reconstruct root at index {index}")

    return ComplianceVerification(ok=not failures, failures=failures)
