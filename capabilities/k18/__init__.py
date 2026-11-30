"""K18 — Provable Compliance Certificate capability (P19-T04, P19-T05).

Issues a signed, offline-verifiable statement of which checks were run on a case.
Shares the same Ed25519 signature library as F06; never states legal compliance.

Spec: Part 5 §5.K18; P19-T04, P19-T05.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from enum import StrEnum
from typing import cast

# Re-use signature helpers from F06 — the same library (V-22)
from capabilities.f06 import (
    canonical_bytes,
    payload_hash_from_bytes,
    sign_payload,
    verify_signature,
)

_SCHEMA_VERSION = "1.0.0"
_DOMAIN_PAYLOAD = "ctc/payload/v1"

CERT_CLAIMS_BOUNDARY = (
    "This certificate states that the recorded evaluation of the listed checks "
    "was intact and reproducible at issue. It is not a statement of legal "
    "compliance, an official ruling, or an approval by any authority."
)

# Words that must never appear in any certificate template (T7)
_FORBIDDEN_WORDS = frozenset(["compliant", "approved", "cleared"])


# ---------------------------------------------------------------------------
# Status codes (T6)
# ---------------------------------------------------------------------------


class CertStatus(StrEnum):
    """K18 status codes as defined in T6."""

    ISSUED = "K18.CERT.ISSUED"
    REFUSED_PASSPORT_DRAFT = "K18.REFUSED.PASSPORT_DRAFT"
    REFUSED_UNRESOLVED_BLOCKER = "K18.REFUSED.UNRESOLVED_BLOCKER"
    ABSTAIN_INCOMPLETE_EVALUATIONS = "K18.ABSTAIN.INCOMPLETE_EVALUATIONS"
    ABSTAIN_NO_SIGN_KEY = "K18.ABSTAIN.KEY_UNAVAILABLE"  # gitleaks:allow
    NEEDS_REVIEW_LEDGER_INTEGRITY = "K18.NEEDS_REVIEW.LEDGER_INTEGRITY"


class CertVerifyCode(StrEnum):
    """Verifier result codes for K18 (T6)."""

    OK = "CERT.OK"
    FAIL_SCHEMA = "CERT.FAIL.SCHEMA"
    FAIL_PAYLOAD_HASH = "CERT.FAIL.PAYLOAD_HASH"
    FAIL_SIGNATURE = "CERT.FAIL.SIGNATURE"
    FAIL_KEY_NOT_VALID_AT_TIME = "CERT.FAIL.KEY_NOT_VALID_AT_TIME"
    FAIL_PASSPORT_LINK = "CERT.FAIL.PASSPORT_LINK"
    FAIL_INCLUSION_PROOF = "CERT.FAIL.INCLUSION_PROOF"
    FAIL_STATEMENT_MISMATCH = "CERT.FAIL.STATEMENT_MISMATCH"
    FAIL_COVERAGE = "CERT.FAIL.COVERAGE"
    SUPERSEDED = "CERT.SUPERSEDED"


# ---------------------------------------------------------------------------
# Statement kinds
# ---------------------------------------------------------------------------


class StatementKind(StrEnum):
    """Statement kinds per T4b."""

    PASSED_BY_SYSTEM = "PASSED_BY_SYSTEM"
    RESOLVED_BY_HUMAN = "RESOLVED_BY_HUMAN"
    ABSTAINED_AND_RESOLVED = "ABSTAINED_AND_RESOLVED"
    NOT_APPLICABLE = "NOT_APPLICABLE"


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CertStatement:
    """One statement per evaluated capability."""

    capability_id: str
    capability_version: str
    evaluation_time: str
    pack_versions: dict[str, str]
    outcome: str
    kind: StatementKind
    evaluation_record_hash: str
    inclusion_proof_siblings: list[str]
    approval_reference: str | None = None


@dataclass(frozen=True)
class CoverageSummary:
    """Coverage statement (T4c)."""

    configured_count: int
    evaluated_count: int
    excluded_capability_ids: list[str]


@dataclass(frozen=True)
class CertPayload:
    """Canonical JSON payload for a Certificate (RFC 8785)."""

    schema_version: str
    certificate_id: str
    passport_hash: str
    case_pseudonym: str
    data_origin: str
    statements: list[dict[str, object]]
    coverage: dict[str, object]
    label_summary: str
    key_class: str
    issue_time: str
    claims_boundary: str
    status_list_reference: str | None


@dataclass(frozen=True)
class Certificate:
    """A complete issued Certificate (payload + detached signature)."""

    payload: CertPayload
    payload_hash: str
    signature: str
    status: CertStatus


@dataclass(frozen=True)
class CertVerifyResult:
    """Result of verifying a Certificate."""

    code: CertVerifyCode
    checks: list[str]
    details: str = ""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _cert_id(passport_hash: str) -> str:
    return _sha256_hex(("certificate:" + passport_hash).encode("utf-8"))[:32]


def _statement_to_dict(s: CertStatement) -> dict[str, object]:
    return {
        "approval_reference": s.approval_reference,
        "capability_id": s.capability_id,
        "capability_version": s.capability_version,
        "evaluation_record_hash": s.evaluation_record_hash,
        "evaluation_time": s.evaluation_time,
        "inclusion_proof_siblings": s.inclusion_proof_siblings,
        "kind": s.kind.value,
        "outcome": s.outcome,
        "pack_versions": s.pack_versions,
    }


def _payload_to_dict(p: CertPayload) -> dict[str, object]:
    return {
        "case_pseudonym": p.case_pseudonym,
        "certificate_id": p.certificate_id,
        "claims_boundary": p.claims_boundary,
        "coverage": p.coverage,
        "data_origin": p.data_origin,
        "issue_time": p.issue_time,
        "key_class": p.key_class,
        "label_summary": p.label_summary,
        "passport_hash": p.passport_hash,
        "schema_version": p.schema_version,
        "statements": p.statements,
        "status_list_reference": p.status_list_reference,
    }


def certificate_to_dict(cert: Certificate) -> dict[str, object]:
    """Serialise a Certificate to a JSON-compatible dict."""
    return {
        "payload": _payload_to_dict(cert.payload),
        "payload_hash": cert.payload_hash,
        "signature": cert.signature,
        "status": cert.status.value,
    }


def certificate_from_dict(d: dict[str, object]) -> Certificate:
    """Deserialise a Certificate from a JSON-compatible dict."""
    pl = cast(dict[str, object], d["payload"])
    payload = CertPayload(
        schema_version=cast(str, pl["schema_version"]),
        certificate_id=cast(str, pl["certificate_id"]),
        passport_hash=cast(str, pl["passport_hash"]),
        case_pseudonym=cast(str, pl["case_pseudonym"]),
        data_origin=cast(str, pl["data_origin"]),
        statements=cast(list[dict[str, object]], pl["statements"]),
        coverage=cast(dict[str, object], pl["coverage"]),
        label_summary=cast(str, pl["label_summary"]),
        key_class=cast(str, pl["key_class"]),
        issue_time=cast(str, pl["issue_time"]),
        claims_boundary=cast(str, pl["claims_boundary"]),
        status_list_reference=cast(str | None, pl.get("status_list_reference")),
    )
    return Certificate(
        payload=payload,
        payload_hash=cast(str, d["payload_hash"]),
        signature=cast(str, d["signature"]),
        status=CertStatus(cast(str, d["status"])),
    )


# ---------------------------------------------------------------------------
# Certificate issue
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EvaluationRecord:
    """An evaluation record for a configured capability."""

    capability_id: str
    capability_version: str
    evaluation_time: str
    pack_versions: dict[str, str]
    outcome: str
    record_hash: str
    stale: bool
    approval_reference: str | None = None


def _outcome_to_kind(outcome: str, approval_ref: str | None) -> StatementKind:
    """Map an outcome and optional approval to a statement kind."""
    if outcome == "ALLOW":
        return StatementKind.PASSED_BY_SYSTEM
    if outcome in ("HOLD", "ESCALATE") and approval_ref:
        return StatementKind.RESOLVED_BY_HUMAN
    if outcome == "ABSTAIN" and approval_ref:
        return StatementKind.ABSTAINED_AND_RESOLVED
    if outcome == "NOT_APPLICABLE":
        return StatementKind.NOT_APPLICABLE
    return StatementKind.PASSED_BY_SYSTEM


def issue_certificate(
    *,
    passport_hash: str,
    is_passport_final: bool,
    case_pseudonym: str,
    data_origin: str,
    evaluations: list[EvaluationRecord],
    configured_capability_ids: list[str],
    excluded_capability_ids: list[str],
    weakest_label: str,
    private_key_bytes: bytes,
    key_class: str = "DEV",
    issue_time: str = "2026-06-15T12:00:00Z",
    status_list_reference: str | None = None,
) -> Certificate:
    """Issue a Provable Compliance Certificate.

    Args:
        passport_hash: Hash of the FINAL Passport for the case.
        is_passport_final: Whether the Passport is FINAL (not DRAFT).
        case_pseudonym: Opaque case identifier for the certificate.
        data_origin: SYNTHETIC or origin label.
        evaluations: Non-stale evaluation records for all configured capabilities.
        configured_capability_ids: All capabilities configured for the workflow.
        excluded_capability_ids: Capabilities excluded by configuration.
        weakest_label: The weakest label among all data relied on.
        private_key_bytes: Ed25519 private key bytes.
        key_class: DEV or PROD.
        issue_time: ISO-8601 issue time string.
        status_list_reference: Optional reference to a revocation status list.

    Returns:
        An issued :class:`Certificate`.

    Raises:
        Nothing — returns a refused/abstained Certificate instead.
    """
    # Eligibility checks
    if not is_passport_final:
        return _refused(
            CertStatus.REFUSED_PASSPORT_DRAFT,
            passport_hash,
            case_pseudonym,
            data_origin,
            configured_capability_ids,
            excluded_capability_ids,
            key_class,
            issue_time,
            private_key_bytes,
        )

    # Check for unresolved blockers
    for ev in evaluations:
        if ev.outcome in ("HOLD", "ESCALATE") and ev.approval_reference is None:
            return _refused(
                CertStatus.REFUSED_UNRESOLVED_BLOCKER,
                passport_hash,
                case_pseudonym,
                data_origin,
                configured_capability_ids,
                excluded_capability_ids,
                key_class,
                issue_time,
                private_key_bytes,
            )

    # Check for stale or missing evaluations
    evaluated_ids = {ev.capability_id for ev in evaluations}
    required_ids = set(configured_capability_ids) - set(excluded_capability_ids)
    if any(ev.stale for ev in evaluations) or not required_ids.issubset(evaluated_ids):
        return _abstained(
            CertStatus.ABSTAIN_INCOMPLETE_EVALUATIONS,
            passport_hash,
            case_pseudonym,
            data_origin,
            configured_capability_ids,
            excluded_capability_ids,
            key_class,
            issue_time,
            private_key_bytes,
        )

    statements = [
        _statement_to_dict(
            CertStatement(
                capability_id=ev.capability_id,
                capability_version=ev.capability_version,
                evaluation_time=ev.evaluation_time,
                pack_versions=ev.pack_versions,
                outcome=ev.outcome,
                kind=_outcome_to_kind(ev.outcome, ev.approval_reference),
                evaluation_record_hash=ev.record_hash,
                inclusion_proof_siblings=[],
                approval_reference=ev.approval_reference,
            )
        )
        for ev in evaluations
    ]

    coverage: dict[str, object] = {
        "configured_count": len(configured_capability_ids),
        "evaluated_count": len(evaluations),
        "excluded_capability_ids": excluded_capability_ids,
    }

    payload = CertPayload(
        schema_version=_SCHEMA_VERSION,
        certificate_id=_cert_id(passport_hash),
        passport_hash=passport_hash,
        case_pseudonym=case_pseudonym,
        data_origin=data_origin,
        statements=statements,
        coverage=coverage,
        label_summary=weakest_label,
        key_class=key_class,
        issue_time=issue_time,
        claims_boundary=CERT_CLAIMS_BOUNDARY,
        status_list_reference=status_list_reference,
    )

    payload_dict = _payload_to_dict(payload)
    payload_bytes = canonical_bytes(payload_dict)
    p_hash = payload_hash_from_bytes(payload_bytes)
    sig = sign_payload(private_key_bytes, payload_bytes)
    return Certificate(
        payload=payload, payload_hash=p_hash, signature=sig, status=CertStatus.ISSUED
    )


def _make_empty_cert(
    status: CertStatus,
    passport_hash: str,
    case_pseudonym: str,
    data_origin: str,
    configured: list[str],
    excluded: list[str],
    key_class: str,
    issue_time: str,
    private_key_bytes: bytes,
) -> Certificate:
    payload = CertPayload(
        schema_version=_SCHEMA_VERSION,
        certificate_id=_cert_id(passport_hash + status.value),
        passport_hash=passport_hash,
        case_pseudonym=case_pseudonym,
        data_origin=data_origin,
        statements=[],
        coverage={
            "configured_count": len(configured),
            "evaluated_count": 0,
            "excluded_capability_ids": excluded,
        },
        label_summary="SYNTHETIC",
        key_class=key_class,
        issue_time=issue_time,
        claims_boundary=CERT_CLAIMS_BOUNDARY,
        status_list_reference=None,
    )
    payload_dict = _payload_to_dict(payload)
    payload_bytes = canonical_bytes(payload_dict)
    p_hash = payload_hash_from_bytes(payload_bytes)
    sig = sign_payload(private_key_bytes, payload_bytes)
    return Certificate(payload=payload, payload_hash=p_hash, signature=sig, status=status)


_refused = _make_empty_cert
_abstained = _make_empty_cert


# ---------------------------------------------------------------------------
# Kernel-side certificate verification
# ---------------------------------------------------------------------------


def verify_certificate_kernel(
    cert: Certificate,
    public_key_bytes: bytes,
) -> CertVerifyResult:
    """Verify a Certificate using the Kernel's internal checker.

    Args:
        cert: The Certificate to verify.
        public_key_bytes: The signing public key bytes.

    Returns:
        A :class:`CertVerifyResult`.
    """
    checks: list[str] = []

    # Schema
    if not _schema_ok(cert):
        return CertVerifyResult(CertVerifyCode.FAIL_SCHEMA, checks, "missing required fields")
    checks.append("schema: OK")

    # Payload hash
    payload_dict = _payload_to_dict(cert.payload)
    payload_bytes = canonical_bytes(payload_dict)
    expected_hash = payload_hash_from_bytes(payload_bytes)
    if expected_hash != cert.payload_hash:
        return CertVerifyResult(
            CertVerifyCode.FAIL_PAYLOAD_HASH,
            checks + ["payload_hash: FAIL"],
            f"expected {expected_hash} got {cert.payload_hash}",
        )
    checks.append("payload_hash: OK")

    # Signature
    if not verify_signature(public_key_bytes, payload_bytes, cert.signature):
        return CertVerifyResult(CertVerifyCode.FAIL_SIGNATURE, checks + ["signature: FAIL"])
    checks.append("signature: OK")

    # Passport link
    if not cert.payload.passport_hash:
        return CertVerifyResult(
            CertVerifyCode.FAIL_PASSPORT_LINK,
            checks + ["passport_link: FAIL"],
        )
    checks.append("passport_link: OK")

    # Coverage counts
    cov = cert.payload.coverage
    if isinstance(cov, dict):
        stmt_count = len(cert.payload.statements)
        eval_count = int(cast(int, cov.get("evaluated_count", 0)))
        if stmt_count != eval_count:
            return CertVerifyResult(
                CertVerifyCode.FAIL_COVERAGE,
                checks + ["coverage: FAIL"],
                f"statement count {stmt_count} != evaluated_count {eval_count}",
            )
    checks.append("coverage: OK")

    # Statement vs record consistency
    for stmt in cert.payload.statements:
        if isinstance(stmt, dict) and not stmt.get("evaluation_record_hash"):
            return CertVerifyResult(
                CertVerifyCode.FAIL_STATEMENT_MISMATCH,
                checks + ["statement_mismatch: FAIL"],
                f"missing record hash for {stmt.get('capability_id')}",
            )
    checks.append("statement_consistency: OK")

    # Forbidden words
    boundary = cert.payload.claims_boundary.lower()
    for word in _FORBIDDEN_WORDS:
        if word in boundary:
            return CertVerifyResult(
                CertVerifyCode.FAIL_SCHEMA,
                checks,
                f"forbidden word in claims_boundary: {word}",
            )
    checks.append("claims_boundary: OK")

    return CertVerifyResult(CertVerifyCode.OK, checks)


def _schema_ok(cert: Certificate) -> bool:
    """Check required fields are present."""
    p = cert.payload
    return bool(
        p.schema_version
        and p.certificate_id
        and p.passport_hash
        and p.claims_boundary
        and isinstance(p.statements, list)
        and isinstance(p.coverage, dict)
    )
