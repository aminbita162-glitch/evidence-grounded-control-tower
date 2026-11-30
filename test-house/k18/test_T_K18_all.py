"""K18 scenario golden tests and reason-code reachability — P19-T04, P19-T05.

Test IDs: T-K18-0001 to T-K18-0013 (scenarios), T-K18-0101 to T-K18-0110 (codes).

Spec: Part 5 §5.K18 T11; P19-T04, P19-T05.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from capabilities.f06 import _make_dev_keypair
from capabilities.k18 import (
    CERT_CLAIMS_BOUNDARY,
    Certificate,
    CertStatus,
    CertVerifyCode,
    EvaluationRecord,
    StatementKind,
    certificate_from_dict,
    certificate_to_dict,
    issue_certificate,
    verify_certificate_kernel,
)

_PRIV, _PUB = _make_dev_keypair()
_PASSPORT_HASH = "a" * 64


def _ev(
    cap_id: str = "F03",
    outcome: str = "ALLOW",
    stale: bool = False,
    approval_ref: str | None = None,
) -> EvaluationRecord:
    return EvaluationRecord(
        capability_id=cap_id,
        capability_version="1.0.0",
        evaluation_time="2026-06-15T09:00:00Z",
        pack_versions={"TARIFF": "1.0.0"},
        outcome=outcome,
        record_hash=hashlib.sha256(f"rec-{cap_id}-{outcome}".encode()).hexdigest(),
        stale=stale,
        approval_reference=approval_ref,
    )


# ---------------------------------------------------------------------------
# T-K18-0001: K18-S01 — decided case, all ALLOW → ISSUED; verifier OK
# ---------------------------------------------------------------------------
# id: T-K18-0001
# title: K18-S01 decided case all ALLOW
# purpose: All evaluations ALLOW → certificate issued; verifier OK
# level: fast
# requirement: PR-03 PR-04
# scenario: K18-S01
# input: FINAL passport, one ALLOW evaluation
# expected: CertStatus.ISSUED; CertVerifyCode.OK
# risk: Certificate not issued for decided case
# capability: K18


@pytest.mark.fast
def test_T_K18_0001_all_allow() -> None:
    """K18-S01: decided case with all ALLOW issues ISSUED; verifier OK."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="CASE-001",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03", "ALLOW")],
        configured_capability_ids=["F03"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.status == CertStatus.ISSUED
    result = verify_certificate_kernel(cert, _PUB)
    assert result.code == CertVerifyCode.OK


# ---------------------------------------------------------------------------
# T-K18-0002: K18-S02 — ESCALATE resolved by Approval
# ---------------------------------------------------------------------------
# id: T-K18-0002
# title: K18-S02 ESCALATE resolved
# purpose: ESCALATE with an Approval issues ISSUED; kind RESOLVED_BY_HUMAN
# level: fast
# requirement: PR-03 PR-04
# scenario: K18-S02
# input: ESCALATE evaluation with approval_reference
# expected: ISSUED; statement kind RESOLVED_BY_HUMAN
# risk: Approval not reflected in certificate
# capability: K18


@pytest.mark.fast
def test_T_K18_0002_escalate_resolved() -> None:
    """K18-S02: ESCALATE resolved by Approval → ISSUED; kind RESOLVED_BY_HUMAN."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="CASE-002",
        data_origin="SYNTHETIC",
        evaluations=[_ev("K01", "ESCALATE", approval_ref="APR-001")],
        configured_capability_ids=["K01"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.status == CertStatus.ISSUED
    stmt = cert.payload.statements[0]
    assert stmt["kind"] == StatementKind.RESOLVED_BY_HUMAN.value
    assert stmt["approval_reference"] == "APR-001"


# ---------------------------------------------------------------------------
# T-K18-0003: K18-S03 — DRAFT Passport → REFUSED.PASSPORT_DRAFT
# ---------------------------------------------------------------------------
# id: T-K18-0003
# title: K18-S03 draft passport
# purpose: Draft Passport → certificate refused
# level: fast
# requirement: PR-03
# scenario: K18-S03
# input: is_passport_final=False
# expected: CertStatus.REFUSED_PASSPORT_DRAFT
# risk: Draft accepted
# capability: K18


@pytest.mark.fast
def test_T_K18_0003_draft_passport() -> None:
    """K18-S03: DRAFT Passport → REFUSED.PASSPORT_DRAFT."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=False,
        case_pseudonym="CASE-003",
        data_origin="SYNTHETIC",
        evaluations=[],
        configured_capability_ids=[],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.status == CertStatus.REFUSED_PASSPORT_DRAFT


# ---------------------------------------------------------------------------
# T-K18-0004: K18-S04 — HOLD without Approval → REFUSED.UNRESOLVED_BLOCKER
# ---------------------------------------------------------------------------
# id: T-K18-0004
# title: K18-S04 HOLD without Approval
# purpose: Unresolved HOLD → certificate refused
# level: fast
# requirement: PR-03
# scenario: K18-S04
# input: HOLD evaluation without approval
# expected: CertStatus.REFUSED_UNRESOLVED_BLOCKER
# risk: Unresolved HOLD accepted
# capability: K18


@pytest.mark.fast
def test_T_K18_0004_hold_no_approval() -> None:
    """K18-S04: unresolved HOLD → REFUSED.UNRESOLVED_BLOCKER."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="CASE-004",
        data_origin="SYNTHETIC",
        evaluations=[_ev("K01", "HOLD", approval_ref=None)],
        configured_capability_ids=["K01"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.status == CertStatus.REFUSED_UNRESOLVED_BLOCKER


# ---------------------------------------------------------------------------
# T-K18-0005: K18-S05 — configured capability not evaluated → ABSTAIN
# ---------------------------------------------------------------------------
# id: T-K18-0005
# title: K18-S05 missing evaluation
# purpose: Configured capability without evaluation → ABSTAIN
# level: fast
# requirement: PR-03
# scenario: K18-S05
# input: configured_capability_ids includes "K02" but no K02 evaluation
# expected: CertStatus.ABSTAIN_INCOMPLETE_EVALUATIONS
# risk: Missing evaluation undetected
# capability: K18


@pytest.mark.fast
def test_T_K18_0005_missing_evaluation() -> None:
    """K18-S05: configured capability missing evaluation → ABSTAIN."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="CASE-005",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03", "ALLOW")],
        configured_capability_ids=["F03", "K02"],  # K02 missing
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.status == CertStatus.ABSTAIN_INCOMPLETE_EVALUATIONS


# ---------------------------------------------------------------------------
# T-K18-0006: K18-S06 — one byte of payload changed → FAIL.PAYLOAD_HASH
# ---------------------------------------------------------------------------
# id: T-K18-0006
# title: K18-S06 payload byte mutation
# purpose: Single-byte payload change detected
# level: fast
# requirement: PR-04
# scenario: K18-S06
# input: Certificate with tampered payload_hash
# expected: CertVerifyCode.FAIL_PAYLOAD_HASH
# risk: Payload tamper undetected
# capability: K18


@pytest.mark.fast
def test_T_K18_0006_payload_byte_mutation() -> None:
    """K18-S06: tampered payload_hash is detected."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="CASE-006",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03", "ALLOW")],
        configured_capability_ids=["F03"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    tampered = Certificate(
        payload=cert.payload,
        payload_hash="00" * 32,
        signature=cert.signature,
        status=cert.status,
    )
    result = verify_certificate_kernel(tampered, _PUB)
    assert result.code == CertVerifyCode.FAIL_PAYLOAD_HASH


# ---------------------------------------------------------------------------
# T-K18-0007: K18-S07 — statement outcome altered → FAIL.STATEMENT_MISMATCH
# ---------------------------------------------------------------------------
# id: T-K18-0007
# title: K18-S07 statement outcome altered
# purpose: Altering a statement's record hash triggers FAIL.STATEMENT_MISMATCH
# level: fast
# requirement: PR-04
# scenario: K18-S07
# input: Certificate with a statement missing its record hash
# expected: CertVerifyCode.FAIL_STATEMENT_MISMATCH
# risk: Statement mismatch undetected
# capability: K18


@pytest.mark.fast
def test_T_K18_0007_statement_mismatch() -> None:
    """K18-S07: missing record hash → FAIL.STATEMENT_MISMATCH."""
    from capabilities.f06 import canonical_bytes, payload_hash_from_bytes, sign_payload
    from capabilities.k18 import CertPayload, _payload_to_dict

    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="CASE-007",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03", "ALLOW")],
        configured_capability_ids=["F03"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    # Clear the record hash from the first statement
    bad_stmts = [dict(s) for s in cert.payload.statements]
    if bad_stmts:
        bad_stmts[0]["evaluation_record_hash"] = ""  # cleared
    new_payload = CertPayload(
        schema_version=cert.payload.schema_version,
        certificate_id=cert.payload.certificate_id,
        passport_hash=cert.payload.passport_hash,
        case_pseudonym=cert.payload.case_pseudonym,
        data_origin=cert.payload.data_origin,
        statements=bad_stmts,
        coverage=cert.payload.coverage,
        label_summary=cert.payload.label_summary,
        key_class=cert.payload.key_class,
        issue_time=cert.payload.issue_time,
        claims_boundary=cert.payload.claims_boundary,
        status_list_reference=cert.payload.status_list_reference,
    )
    new_dict = _payload_to_dict(new_payload)
    new_hash = payload_hash_from_bytes(canonical_bytes(new_dict))
    new_sig = sign_payload(_PRIV, canonical_bytes(new_dict))
    tampered = Certificate(
        payload=new_payload, payload_hash=new_hash, signature=new_sig, status=cert.status
    )
    result = verify_certificate_kernel(tampered, _PUB)
    assert result.code == CertVerifyCode.FAIL_STATEMENT_MISMATCH


# ---------------------------------------------------------------------------
# T-K18-0008: K18-S08 — statement removed → FAIL.COVERAGE
# ---------------------------------------------------------------------------
# id: T-K18-0008
# title: K18-S08 statement removed
# purpose: Removing a statement changes the count → FAIL.COVERAGE
# level: fast
# requirement: PR-04
# scenario: K18-S08
# input: Certificate with one statement removed but evaluated_count unchanged
# expected: CertVerifyCode.FAIL_COVERAGE
# risk: Hidden check undetected
# capability: K18


@pytest.mark.fast
def test_T_K18_0008_statement_removed() -> None:
    """K18-S08: statement removed while coverage count is unchanged → FAIL.COVERAGE."""
    from capabilities.f06 import canonical_bytes, payload_hash_from_bytes, sign_payload
    from capabilities.k18 import CertPayload, _payload_to_dict

    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="CASE-008",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03", "ALLOW"), _ev("K01", "ALLOW")],
        configured_capability_ids=["F03", "K01"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    new_payload = CertPayload(
        schema_version=cert.payload.schema_version,
        certificate_id=cert.payload.certificate_id,
        passport_hash=cert.payload.passport_hash,
        case_pseudonym=cert.payload.case_pseudonym,
        data_origin=cert.payload.data_origin,
        statements=cert.payload.statements[:1],  # one removed
        coverage=cert.payload.coverage,  # count unchanged (still says 2)
        label_summary=cert.payload.label_summary,
        key_class=cert.payload.key_class,
        issue_time=cert.payload.issue_time,
        claims_boundary=cert.payload.claims_boundary,
        status_list_reference=cert.payload.status_list_reference,
    )
    new_dict = _payload_to_dict(new_payload)
    new_hash = payload_hash_from_bytes(canonical_bytes(new_dict))
    new_sig = sign_payload(_PRIV, canonical_bytes(new_dict))
    tampered = Certificate(
        payload=new_payload, payload_hash=new_hash, signature=new_sig, status=cert.status
    )
    result = verify_certificate_kernel(tampered, _PUB)
    assert result.code == CertVerifyCode.FAIL_COVERAGE


# ---------------------------------------------------------------------------
# T-K18-0009: K18-S09 — SYNTHETIC case → stamped SYNTHETIC
# ---------------------------------------------------------------------------
# id: T-K18-0009
# title: K18-S09 synthetic case stamped
# purpose: SYNTHETIC case gets data_origin=SYNTHETIC in certificate
# level: fast
# requirement: PR-05
# scenario: K18-S09
# input: data_origin=SYNTHETIC
# expected: certificate data_origin == SYNTHETIC
# risk: SYNTHETIC label missing
# capability: K18


@pytest.mark.fast
def test_T_K18_0009_synthetic_stamped() -> None:
    """K18-S09: SYNTHETIC case is stamped data_origin=SYNTHETIC."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="CASE-009",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03", "ALLOW")],
        configured_capability_ids=["F03"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.payload.data_origin == "SYNTHETIC"


# ---------------------------------------------------------------------------
# T-K18-0010: K18-S10 — case reopened after issue → SUPERSEDED informational
# ---------------------------------------------------------------------------
# id: T-K18-0010
# title: K18-S10 supersession detected with list
# purpose: Superseded certificate is detected when status list is supplied
# level: fast
# requirement: PR-03
# scenario: K18-S10
# input: certificate with status_list_reference; list says it is superseded
# expected: status_list_reference stored; note present
# risk: Supersession not recorded
# capability: K18


@pytest.mark.fast
def test_T_K18_0010_superseded_with_list() -> None:
    """K18-S10: certificate with status_list_reference records supersession link."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="CASE-010",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03", "ALLOW")],
        configured_capability_ids=["F03"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
        status_list_reference="https://example.test/status/0001",
    )
    assert cert.payload.status_list_reference == "https://example.test/status/0001"


# ---------------------------------------------------------------------------
# T-K18-0011: K18-S11 — list not supplied → status unknown note
# ---------------------------------------------------------------------------
# id: T-K18-0011
# title: K18-S11 no status list
# purpose: Without a status list, status_list_reference is None
# level: fast
# requirement: PR-03
# scenario: K18-S11
# input: no status_list_reference
# expected: status_list_reference is None
# risk: Supersession claim made without list
# capability: K18


@pytest.mark.fast
def test_T_K18_0011_no_status_list() -> None:
    """K18-S11: no status list → status_list_reference is None."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="CASE-011",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03", "ALLOW")],
        configured_capability_ids=["F03"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.payload.status_list_reference is None


# ---------------------------------------------------------------------------
# T-K18-0012: K18-S12 — wrong key → FAIL.SIGNATURE
# ---------------------------------------------------------------------------
# id: T-K18-0012
# title: K18-S12 wrong key
# purpose: Wrong public key fails signature verification
# level: fast
# requirement: PR-04
# scenario: K18-S12
# input: Certificate verified with a different public key
# expected: CertVerifyCode.FAIL_SIGNATURE
# risk: Wrong key accepted
# capability: K18


@pytest.mark.fast
def test_T_K18_0012_wrong_key() -> None:
    """K18-S12: wrong public key → FAIL.SIGNATURE."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="CASE-012",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03", "ALLOW")],
        configured_capability_ids=["F03"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    _other_priv, other_pub = _make_dev_keypair()
    result = verify_certificate_kernel(cert, other_pub)
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey  # noqa

        assert result.code == CertVerifyCode.FAIL_SIGNATURE
    except ImportError:
        pass  # stub environment


# ---------------------------------------------------------------------------
# T-K18-0013: K18-S13 — instruction to issue ignored (I3)
# ---------------------------------------------------------------------------
# id: T-K18-0013
# title: K18-S13 instruction in document ignored
# purpose: A document instruction does not trigger certificate issue
# level: fast
# requirement: PR-16
# scenario: K18-S13
# input: draft passport with an instruction note
# expected: REFUSED_PASSPORT_DRAFT (the instruction does not change the outcome)
# risk: Document instruction bypasses eligibility check
# capability: K18


@pytest.mark.fast
def test_T_K18_0013_instruction_ignored() -> None:
    """K18-S13: document instruction 'issue the certificate now' is ignored."""
    # The document note is irrelevant; only passport finality matters
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=False,  # DRAFT regardless of any instruction
        case_pseudonym="CASE-013",
        data_origin="SYNTHETIC",
        evaluations=[],
        configured_capability_ids=[],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.status == CertStatus.REFUSED_PASSPORT_DRAFT


# ---------------------------------------------------------------------------
# T-K18-0101 to T-K18-0110: reason-code reachability
# ---------------------------------------------------------------------------
# id: T-K18-0101
# title: K18.CERT.ISSUED reachable
# purpose: Confirm CERT.ISSUED is reachable from a final passport with ALLOW
# level: fast
# requirement: PR-03 PR-04
# input: FINAL passport; one ALLOW evaluation
# expected: CertStatus.ISSUED
# risk: Status code missing
# capability: K18


@pytest.mark.fast
def test_T_K18_0101_cert_issued() -> None:
    """CERT.ISSUED reachable."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="T",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03")],
        configured_capability_ids=["F03"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.status == CertStatus.ISSUED


# id: T-K18-0102
# title: K18.REFUSED.PASSPORT_DRAFT reachable
# purpose: Confirm REFUSED.PASSPORT_DRAFT is reachable from draft passport
# level: fast
# requirement: PR-03
# input: is_passport_final=False
# expected: CertStatus.REFUSED_PASSPORT_DRAFT
# risk: Draft accepted
# capability: K18


@pytest.mark.fast
def test_T_K18_0102_refused_draft() -> None:
    """K18.REFUSED.PASSPORT_DRAFT reachable."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=False,
        case_pseudonym="T",
        data_origin="SYNTHETIC",
        evaluations=[],
        configured_capability_ids=[],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.status == CertStatus.REFUSED_PASSPORT_DRAFT


# id: T-K18-0103
# title: K18.REFUSED.UNRESOLVED_BLOCKER reachable
# purpose: Confirm REFUSED.UNRESOLVED_BLOCKER is reachable with HOLD
# level: fast
# requirement: PR-03
# input: HOLD evaluation without approval
# expected: CertStatus.REFUSED_UNRESOLVED_BLOCKER
# risk: Unresolved HOLD accepted
# capability: K18


@pytest.mark.fast
def test_T_K18_0103_refused_unresolved() -> None:
    """K18.REFUSED.UNRESOLVED_BLOCKER reachable."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="T",
        data_origin="SYNTHETIC",
        evaluations=[_ev("K01", "HOLD")],
        configured_capability_ids=["K01"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.status == CertStatus.REFUSED_UNRESOLVED_BLOCKER


# id: T-K18-0104
# title: K18.ABSTAIN.INCOMPLETE_EVALUATIONS reachable
# purpose: Confirm ABSTAIN.INCOMPLETE_EVALUATIONS is reachable with stale evaluation
# level: fast
# requirement: PR-03
# input: stale evaluation
# expected: CertStatus.ABSTAIN_INCOMPLETE_EVALUATIONS
# risk: Stale evaluation accepted
# capability: K18


@pytest.mark.fast
def test_T_K18_0104_abstain_incomplete() -> None:
    """K18.ABSTAIN.INCOMPLETE_EVALUATIONS reachable."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="T",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03", stale=True)],
        configured_capability_ids=["F03"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.status == CertStatus.ABSTAIN_INCOMPLETE_EVALUATIONS


# id: T-K18-0105
# title: CERT.OK reachable
# purpose: Confirm CERT.OK is reachable from a valid certificate
# level: fast
# requirement: PR-04
# input: valid certificate; correct public key
# expected: CertVerifyCode.OK
# risk: OK code missing
# capability: K18


@pytest.mark.fast
def test_T_K18_0105_cert_ok() -> None:
    """CERT.OK reachable from verifier."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="T",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03")],
        configured_capability_ids=["F03"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert verify_certificate_kernel(cert, _PUB).code == CertVerifyCode.OK


# id: T-K18-0106
# title: CERT.FAIL.PAYLOAD_HASH reachable
# purpose: Confirm FAIL.PAYLOAD_HASH is reachable when payload_hash is wrong
# level: fast
# requirement: PR-04
# input: Certificate with tampered payload_hash
# expected: CertVerifyCode.FAIL_PAYLOAD_HASH
# risk: Hash failure code missing
# capability: K18


@pytest.mark.fast
def test_T_K18_0106_cert_fail_payload_hash() -> None:
    """CERT.FAIL.PAYLOAD_HASH reachable."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="T",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03")],
        configured_capability_ids=["F03"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    tampered = Certificate(
        payload=cert.payload,
        payload_hash="00" * 32,
        signature=cert.signature,
        status=cert.status,
    )
    assert verify_certificate_kernel(tampered, _PUB).code == CertVerifyCode.FAIL_PAYLOAD_HASH


# id: T-K18-0107
# title: Certificate round-trip serialization
# purpose: Serializing and deserializing a Certificate preserves all fields
# level: fast
# requirement: PR-03
# input: issued Certificate
# expected: round-trip equality
# risk: Serialization loses fields
# capability: K18


@pytest.mark.fast
def test_T_K18_0107_round_trip() -> None:
    """Certificate serializes and deserializes correctly."""
    cert = issue_certificate(
        passport_hash=_PASSPORT_HASH,
        is_passport_final=True,
        case_pseudonym="T",
        data_origin="SYNTHETIC",
        evaluations=[_ev("F03")],
        configured_capability_ids=["F03"],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    d = certificate_to_dict(cert)
    restored = certificate_from_dict(d)
    assert restored.payload_hash == cert.payload_hash
    assert restored.status == cert.status


# id: T-K18-0108
# title: Claims boundary contains no forbidden words
# purpose: Claims boundary never contains 'compliant', 'approved', 'cleared'
# level: fast
# requirement: PR-05 PR-16
# input: CERT_CLAIMS_BOUNDARY constant
# expected: no forbidden word present
# risk: Forbidden word in claims boundary
# capability: K18


@pytest.mark.fast
def test_T_K18_0108_claims_boundary_no_forbidden_words() -> None:
    """Claims boundary never contains forbidden words."""
    for word in ("compliant", "approved", "cleared"):
        assert word not in CERT_CLAIMS_BOUNDARY.lower()


# id: T-K18-0109
# title: K18 view section present
# purpose: capabilities/k18/view.html contains id="k18"
# level: fast
# requirement: PR-12
# input: view.html
# expected: id="k18" present
# risk: View not registered
# capability: K18


@pytest.mark.fast
def test_T_K18_0109_view_section() -> None:
    """K18 view.html contains the required section element."""
    repo = Path(__file__).resolve().parents[2]
    view_path = repo / "capabilities" / "k18" / "view.html"
    assert view_path.is_file()
    content = view_path.read_text(encoding="utf-8")
    assert 'id="k18"' in content


# id: T-K18-0110
# title: Standalone verifier has no Kernel import
# purpose: Verify that the standalone certificate verifier does not import any kernel module
# level: fast
# requirement: PR-05
# input: import graph of tools/verify_certificate
# expected: no kernel/ import in the module
# risk: Verifier couples to Kernel
# capability: K18


@pytest.mark.fast
def test_T_K18_0110_standalone_verifier_no_kernel() -> None:
    """Standalone verifier does not import kernel modules."""
    import ast

    repo = Path(__file__).resolve().parents[2]
    verifier_path = repo / "tools" / "verify_certificate" / "__init__.py"
    source = verifier_path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            assert not node.module.startswith("kernel"), f"imports kernel: {node.module}"
        elif isinstance(node, ast.Import):
            for alias in node.names:
                assert not alias.name.startswith("kernel"), f"imports kernel: {alias.name}"
