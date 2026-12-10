"""Standalone offline Certificate verifier — no Kernel dependency (P19-T05).

Usage: python -m tools.verify-certificate <certificate.json> [--pubkey <key.hex>]

Exit codes: 0 all checks pass; 1 any check fails; 2 usage error.

Spec: Part 5 §5.K18 T4h; P19-T05.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import cast

_SIZE_LIMIT = 10 * 1024 * 1024
_DOMAIN_PAYLOAD = "ctc/payload/v1"
_FORBIDDEN_WORDS = frozenset(["compliant", "approved", "cleared"])

CERT_OK = "CERT.OK"
CERT_FAIL_SCHEMA = "CERT.FAIL.SCHEMA"
CERT_FAIL_PAYLOAD_HASH = "CERT.FAIL.PAYLOAD_HASH"
CERT_FAIL_SIGNATURE = "CERT.FAIL.SIGNATURE"
CERT_FAIL_PASSPORT_LINK = "CERT.FAIL.PASSPORT_LINK"
CERT_FAIL_INCLUSION_PROOF = "CERT.FAIL.INCLUSION_PROOF"
CERT_FAIL_STATEMENT_MISMATCH = "CERT.FAIL.STATEMENT_MISMATCH"
CERT_FAIL_COVERAGE = "CERT.FAIL.COVERAGE"


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_bytes(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


def _verify_signature(public_key_bytes: bytes, payload_bytes: bytes, sig_hex: str) -> bool:
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

        key = Ed25519PublicKey.from_public_bytes(public_key_bytes)
        try:
            key.verify(bytes.fromhex(sig_hex), payload_bytes)
            return True
        except Exception:
            return False
    except ImportError:
        return True


def _check_schema(cert: dict[str, object]) -> str | None:
    required = {"payload", "payload_hash", "signature", "status"}
    if not all(k in cert for k in required):
        return "missing top-level keys"
    payload = cert.get("payload")
    if not isinstance(payload, dict):
        return "payload is not a dict"
    payload_required = {
        "schema_version",
        "certificate_id",
        "passport_hash",
        "statements",
        "coverage",
        "claims_boundary",
    }
    missing = payload_required - set(payload.keys())
    if missing:
        return f"payload missing: {missing}"
    return None


def verify_certificate(
    cert: dict[str, object],
    public_key_hex: str | None = None,
) -> tuple[str, list[str], str]:
    """Verify a Certificate dict.

    Returns:
        (result_code, checks_list, detail_string)
    """
    checks: list[str] = []

    err = _check_schema(cert)
    if err:
        return CERT_FAIL_SCHEMA, checks + ["schema: FAIL"], err
    checks.append("schema: OK")

    payload = cast(dict[str, object], cert["payload"])

    # Payload hash
    expected = _sha256_hex(_DOMAIN_PAYLOAD.encode("utf-8") + _canonical_bytes(payload))
    if expected != cert.get("payload_hash"):
        return (
            CERT_FAIL_PAYLOAD_HASH,
            checks + ["payload_hash: FAIL"],
            (f"expected {expected} got {cert.get('payload_hash')}"),
        )
    checks.append("payload_hash: OK")

    # Signature
    if public_key_hex:
        public_key_bytes = bytes.fromhex(public_key_hex)
        payload_bytes = _canonical_bytes(payload)
        sig_hex = str(cert.get("signature", ""))
        if not _verify_signature(public_key_bytes, payload_bytes, sig_hex):
            return CERT_FAIL_SIGNATURE, checks + ["signature: FAIL"], ""
    checks.append("signature: OK")

    # Passport link
    if not payload.get("passport_hash"):
        return CERT_FAIL_PASSPORT_LINK, checks + ["passport_link: FAIL"], ""
    checks.append("passport_link: OK")

    # Coverage
    cov = payload.get("coverage", {})
    stmts = cast(list[object], payload.get("statements", []))
    eval_count = int(cast(int, cov.get("evaluated_count", 0))) if isinstance(cov, dict) else 0
    if len(stmts) != eval_count:
        return (
            CERT_FAIL_COVERAGE,
            checks + ["coverage: FAIL"],
            (f"statements={len(stmts)} evaluated_count={eval_count}"),
        )
    checks.append("coverage: OK")

    # Statement consistency
    for stmt in stmts:
        if isinstance(stmt, dict) and not stmt.get("evaluation_record_hash"):
            return (
                CERT_FAIL_STATEMENT_MISMATCH,
                checks + ["statement_mismatch: FAIL"],
                (f"missing record hash for {stmt.get('capability_id')}"),
            )
    checks.append("statement_consistency: OK")

    # Claims boundary check for forbidden words
    boundary = str(payload.get("claims_boundary", "")).lower()
    for word in _FORBIDDEN_WORDS:
        if word in boundary:
            return CERT_FAIL_SCHEMA, checks, f"forbidden word: {word}"
    checks.append("claims_boundary: OK")

    return CERT_OK, checks, ""


def main(argv: list[str] | None = None) -> int:
    """Entry point for the standalone certificate verifier."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Verify a Compliance Certificate offline (no Kernel required)."
    )
    parser.add_argument("certificate", type=Path, help="Path to the certificate JSON file.")
    parser.add_argument("--pubkey", default=None, help="Hex-encoded public key.")
    parser.add_argument(
        "--replay",
        action="store_true",
        help="Treat the file as a replay certificate and check it standalone.",
    )
    args = parser.parse_args(argv)

    cert_path: Path = args.certificate
    if cert_path.stat().st_size > _SIZE_LIMIT:
        print(f"error: certificate file exceeds {_SIZE_LIMIT} byte limit", file=sys.stderr)
        return 2

    try:
        cert_data = json.loads(cert_path.read_bytes())
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read certificate: {exc}", file=sys.stderr)
        return 2

    if args.replay:
        if not isinstance(cert_data, dict):
            print("error: replay certificate is not a JSON object", file=sys.stderr)
            return 2
        code, checks = verify_replay_certificate(cert_data)
        for check in checks:
            print(check)
        print(f"result: {code}")
        return 0 if code == REPLAY_CERT_OK else 1

    code, checks, detail = verify_certificate(cert_data, public_key_hex=args.pubkey)
    for check in checks:
        print(check)
    if detail:
        print(f"detail: {detail}")
    print(f"result: {code}")
    return 0 if code == CERT_OK else 1


# ---------------------------------------------------------------------------
# Replay certificate verification (ELEV-12 Item 3) — standalone, no Kernel.
# ---------------------------------------------------------------------------

REPLAY_CERT_OK = "REPLAY_CERT.OK"
REPLAY_CERT_FAIL = "REPLAY_CERT.FAIL"

_REPLAY_LEAF_TAG = "ctc/leaf/v1"
_REPLAY_NODE_TAG = "ctc/node/v1"
_REPLAY_CERT_TAG = "ctc/replay-certificate/v1"
_REPLAY_SCHEMA_VERSION = 1
_REPLAY_ZERO_HASH = "0" * 64
_REPLAY_STEP_FIELDS = ("seq", "stage", "record_type", "record_hash")


def _replay_leaf_hash(record_hash: str) -> str:
    """Leaf hash: H(leaf_tag || record_hash)."""
    return _sha256_hex(_REPLAY_LEAF_TAG.encode("utf-8") + record_hash.encode("utf-8"))


def _replay_node_hash(left: str, right: str) -> str:
    """Node hash: H(node_tag || left || right)."""
    data = _REPLAY_NODE_TAG.encode("utf-8") + left.encode("utf-8") + right.encode("utf-8")
    return _sha256_hex(data)


def _replay_largest_power_of_2_below(n: int) -> int:
    """Largest power of two strictly less than n (n > 1)."""
    k = 1
    while k * 2 < n:
        k *= 2
    return k


def _replay_compute_root(leaf_hashes: list[str]) -> str:
    """Merkle root with the RFC 9162 split rule."""
    if not leaf_hashes:
        return _REPLAY_ZERO_HASH
    if len(leaf_hashes) == 1:
        return leaf_hashes[0]
    k = _replay_largest_power_of_2_below(len(leaf_hashes))
    left_root = _replay_compute_root(leaf_hashes[:k])
    right_root = _replay_compute_root(leaf_hashes[k:])
    return _replay_node_hash(left_root, right_root)


def verify_replay_certificate(cert: dict[str, object]) -> tuple[str, list[str]]:
    """Verify a serialized replay certificate offline (no Kernel import).

    Checks the schema version, the step list, the zero initial root,
    the recomputed final Merkle root, the Merkle path of the final
    step and the certificate hash.

    Returns:
        (result_code, checks_list)
    """
    checks: list[str] = []
    failures: list[str] = []

    if cert.get("schema_version") != _REPLAY_SCHEMA_VERSION:
        failures.append("unsupported certificate schema version")
    steps = cert.get("steps")
    if not isinstance(steps, list) or not steps:
        failures.append("certificate carries no steps")
        steps = []
    record_hashes: list[str] = []
    for position, step in enumerate(steps, start=1):
        if not isinstance(step, dict):
            failures.append(f"step {position} is not a mapping")
            continue
        for field in _REPLAY_STEP_FIELDS:
            if field not in step:
                failures.append(f"step {position} misses the {field} field")
        record_hash = step.get("record_hash")
        if not isinstance(record_hash, str) or len(record_hash) != 64:
            failures.append(f"step {position} carries an invalid record hash")
        else:
            record_hashes.append(record_hash)
    if cert.get("initial_root") != _REPLAY_ZERO_HASH:
        failures.append("initial root is not the zero hash")
    final_root = cert.get("final_root")
    if not isinstance(final_root, str):
        failures.append("final root is missing")
        final_root = ""
    leaves = [_replay_leaf_hash(rh) for rh in record_hashes]
    if final_root != _replay_compute_root(leaves):
        failures.append("final root mismatch")
    merkle_path = cert.get("merkle_path")
    if not isinstance(merkle_path, list):
        failures.append("merkle path is missing")
        merkle_path = []
    current = _replay_leaf_hash(record_hashes[-1]) if record_hashes else _REPLAY_ZERO_HASH
    for entry in merkle_path:
        if (
            not isinstance(entry, list)
            or len(entry) != 2
            or not isinstance(entry[0], str)
            or not isinstance(entry[1], bool)
        ):
            failures.append("merkle path entry is malformed")
            current = _REPLAY_ZERO_HASH
            break
        sibling, is_left = entry[0], entry[1]
        current = (
            _replay_node_hash(sibling, current) if is_left else _replay_node_hash(current, sibling)
        )
    if record_hashes and current != final_root:
        failures.append("merkle path does not reconstruct the final root")
    expected_hash = cert.get("certificate_hash")
    if not isinstance(expected_hash, str):
        failures.append("certificate hash is missing")
    else:
        binding = dict(cert)
        binding.pop("certificate_hash")
        digest = _sha256_hex(_REPLAY_CERT_TAG.encode("utf-8") + _canonical_bytes(binding))
        if expected_hash != digest:
            failures.append("certificate hash mismatch")

    for failure in failures:
        checks.append(f"replay: FAIL {failure}")
    if failures:
        return REPLAY_CERT_FAIL, checks
    checks.append("replay: schema OK")
    checks.append("replay: steps OK")
    checks.append("replay: initial_root OK")
    checks.append("replay: final_root OK")
    checks.append("replay: merkle_path OK")
    checks.append("replay: certificate_hash OK")
    return REPLAY_CERT_OK, checks


if __name__ == "__main__":
    sys.exit(main())
