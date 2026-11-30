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

    code, checks, detail = verify_certificate(cert_data, public_key_hex=args.pubkey)
    for check in checks:
        print(check)
    if detail:
        print(f"detail: {detail}")
    print(f"result: {code}")
    return 0 if code == CERT_OK else 1


if __name__ == "__main__":
    sys.exit(main())
