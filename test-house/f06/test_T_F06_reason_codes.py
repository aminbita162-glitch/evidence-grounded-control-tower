"""F06 reason-code reachability tests (T-F06-0101 to T-F06-0112) — P19-T01, P19-T02.

One test per status/verify code in T6.
Spec: Part 5 §5.F06 T6; P19-T01, P19-T02.
"""

from __future__ import annotations

import hashlib

import pytest

from capabilities.f06 import (
    PassportStatus,
    SignedCheckpoint,
    VerifyCode,
    _make_dev_keypair,
    compute_merkle_root,
    issue_passport,
    verify_passport_kernel,
)

_PRIV, _PUB = _make_dev_keypair()


def _records(n: int = 2) -> list[str]:
    return [hashlib.sha256(f"r{i}".encode()).hexdigest() for i in range(n)]


def _cp(records: list[str]) -> SignedCheckpoint:
    return SignedCheckpoint(
        chain_id="c",
        tree_size=len(records),
        root_hash=compute_merkle_root(records),
        system_chain_position=0,
        recorded_instant="2026-01-01T00:00:00Z",
        key_id="k1",
        signature="s",
    )


# ---------------------------------------------------------------------------
# T-F06-0101: F06.ISSUED.FINAL reachable
# ---------------------------------------------------------------------------
# id: T-F06-0101
# title: status code F06.ISSUED.FINAL reachable
# purpose: Confirm F06.ISSUED.FINAL is reachable by a decided case
# level: fast
# requirement: PR-03
# input: decided case
# expected: PassportStatus.ISSUED_FINAL
# risk: Status code missing
# capability: F06


@pytest.mark.fast
def test_T_F06_0101_status_issued_final() -> None:
    recs = _records(2)
    p = issue_passport(
        case_id="C",
        tenant_pseudonym="T",
        data_origin="SYNTHETIC",
        is_draft=False,
        record_hashes=recs,
        checkpoint=_cp(recs),
        decisions=[],
        approvals=[],
        capability_versions={},
        pack_versions={},
        configuration_hash="h",
        personal_field_commitments={},
        private_key_bytes=_PRIV,
    )
    assert p.status == PassportStatus.ISSUED_FINAL


# ---------------------------------------------------------------------------
# T-F06-0102: F06.ISSUED.DRAFT reachable
# ---------------------------------------------------------------------------
# id: T-F06-0102
# title: status code F06.ISSUED.DRAFT reachable
# purpose: Confirm F06.ISSUED.DRAFT is reachable by an undecided case
# level: fast
# requirement: PR-03
# input: undecided case (is_draft=True)
# expected: PassportStatus.ISSUED_DRAFT
# risk: Draft status missing
# capability: F06


@pytest.mark.fast
def test_T_F06_0102_status_issued_draft() -> None:
    recs = _records(1)
    p = issue_passport(
        case_id="C",
        tenant_pseudonym="T",
        data_origin="SYNTHETIC",
        is_draft=True,
        record_hashes=recs,
        checkpoint=_cp(recs),
        decisions=[],
        approvals=[],
        capability_versions={},
        pack_versions={},
        configuration_hash="h",
        personal_field_commitments={},
        private_key_bytes=_PRIV,
    )
    assert p.status == PassportStatus.ISSUED_DRAFT


# ---------------------------------------------------------------------------
# T-F06-0103: VERIFY.OK reachable
# ---------------------------------------------------------------------------
# id: T-F06-0103
# title: verify code VERIFY.OK reachable
# purpose: Confirm VERIFY.OK is reachable from a valid Passport
# level: fast
# requirement: PR-04
# input: valid Passport
# expected: VerifyCode.OK
# risk: OK code missing
# capability: F06


@pytest.mark.fast
def test_T_F06_0103_verify_ok() -> None:
    recs = _records(2)
    p = issue_passport(
        case_id="C",
        tenant_pseudonym="T",
        data_origin="SYNTHETIC",
        is_draft=False,
        record_hashes=recs,
        checkpoint=_cp(recs),
        decisions=[],
        approvals=[],
        capability_versions={},
        pack_versions={},
        configuration_hash="h",
        personal_field_commitments={},
        private_key_bytes=_PRIV,
    )
    assert verify_passport_kernel(p, _PUB).code == VerifyCode.OK


# ---------------------------------------------------------------------------
# T-F06-0104: VERIFY.FAIL.PAYLOAD_HASH reachable
# ---------------------------------------------------------------------------
# id: T-F06-0104
# title: verify code VERIFY.FAIL.PAYLOAD_HASH reachable
# purpose: Confirm FAIL.PAYLOAD_HASH is reachable when payload_hash is wrong
# level: fast
# requirement: PR-04
# input: Passport with tampered payload_hash
# expected: VerifyCode.FAIL_PAYLOAD_HASH
# risk: Hash failure code missing
# capability: F06


@pytest.mark.fast
def test_T_F06_0104_verify_fail_payload_hash() -> None:
    from capabilities.f06 import Passport

    recs = _records(2)
    p = issue_passport(
        case_id="C",
        tenant_pseudonym="T",
        data_origin="SYNTHETIC",
        is_draft=False,
        record_hashes=recs,
        checkpoint=_cp(recs),
        decisions=[],
        approvals=[],
        capability_versions={},
        pack_versions={},
        configuration_hash="h",
        personal_field_commitments={},
        private_key_bytes=_PRIV,
    )
    tampered = Passport(
        payload=p.payload, payload_hash="00" * 32, signature=p.signature, status=p.status
    )
    assert verify_passport_kernel(tampered, _PUB).code == VerifyCode.FAIL_PAYLOAD_HASH


# ---------------------------------------------------------------------------
# T-F06-0105: VERIFY.FAIL.INCLUSION_PROOF reachable
# ---------------------------------------------------------------------------
# id: T-F06-0105
# title: verify code VERIFY.FAIL.INCLUSION_PROOF reachable
# purpose: Confirm FAIL.INCLUSION_PROOF is reachable with corrupt proof
# level: fast
# requirement: PR-04
# input: Passport with a proof root that does not match
# expected: VerifyCode.FAIL_INCLUSION_PROOF
# risk: Inclusion proof failure code missing
# capability: F06


@pytest.mark.fast
def test_T_F06_0105_verify_fail_inclusion_proof() -> None:
    from capabilities.f06 import (
        Passport,
        PassportPayload,
        _payload_to_dict,
        canonical_bytes,
        payload_hash_from_bytes,
    )

    recs = _records(2)
    p = issue_passport(
        case_id="C",
        tenant_pseudonym="T",
        data_origin="SYNTHETIC",
        is_draft=False,
        record_hashes=recs,
        checkpoint=_cp(recs),
        decisions=[],
        approvals=[],
        capability_versions={},
        pack_versions={},
        configuration_hash="h",
        personal_field_commitments={},
        private_key_bytes=_PRIV,
    )
    proofs = list(p.payload.inclusion_proofs)
    if proofs:
        bad_proof = dict(proofs[0])
        bad_proof["root"] = "00" * 32
        new_proofs = [bad_proof] + proofs[1:]
    else:
        pytest.skip("no proofs")

    new_pl = PassportPayload(
        schema_version=p.payload.schema_version,
        passport_id=p.payload.passport_id,
        tenant_pseudonym=p.payload.tenant_pseudonym,
        case_id=p.payload.case_id,
        data_origin=p.payload.data_origin,
        is_draft=p.payload.is_draft,
        advisory_statement=p.payload.advisory_statement,
        record_hashes=recs,
        inclusion_proofs=new_proofs,
        checkpoint=p.payload.checkpoint,
        decisions=p.payload.decisions,
        approvals=p.payload.approvals,
        capability_versions=p.payload.capability_versions,
        pack_versions=p.payload.pack_versions,
        configuration_hash=p.payload.configuration_hash,
        personal_field_commitments=p.payload.personal_field_commitments,
        key_class=p.payload.key_class,
        replay_bundle_hash=None,
        previous_passport_hash=None,
        claims_boundary=p.payload.claims_boundary,
    )
    from capabilities.f06 import sign_payload

    new_dict = _payload_to_dict(new_pl)
    new_bytes = canonical_bytes(new_dict)
    new_hash = payload_hash_from_bytes(new_bytes)
    new_sig = sign_payload(_PRIV, new_bytes)
    tampered = Passport(payload=new_pl, payload_hash=new_hash, signature=new_sig, status=p.status)
    result = verify_passport_kernel(tampered, _PUB)
    assert result.code == VerifyCode.FAIL_INCLUSION_PROOF


# ---------------------------------------------------------------------------
# T-F06-0106: VERIFY.FAIL.CHAIN_GAP reachable
# ---------------------------------------------------------------------------
# id: T-F06-0106
# title: verify code VERIFY.FAIL.CHAIN_GAP reachable
# purpose: Confirm FAIL.CHAIN_GAP is reachable with duplicate record hashes
# level: fast
# requirement: PR-04
# input: Passport with duplicate record hashes
# expected: VerifyCode.FAIL_CHAIN_GAP
# risk: Chain gap code missing
# capability: F06


@pytest.mark.fast
def test_T_F06_0106_verify_fail_chain_gap() -> None:
    recs = _records(2)
    dup = [recs[0], recs[0]]
    p = issue_passport(
        case_id="C",
        tenant_pseudonym="T",
        data_origin="SYNTHETIC",
        is_draft=False,
        record_hashes=dup,
        checkpoint=_cp(dup),
        decisions=[],
        approvals=[],
        capability_versions={},
        pack_versions={},
        configuration_hash="h",
        personal_field_commitments={},
        private_key_bytes=_PRIV,
    )
    assert verify_passport_kernel(p, _PUB).code == VerifyCode.FAIL_CHAIN_GAP


# ---------------------------------------------------------------------------
# T-F06-0107: VERIFY.FAIL.BUNDLE_HASH reachable
# ---------------------------------------------------------------------------
# id: T-F06-0107
# title: verify code VERIFY.FAIL.BUNDLE_HASH reachable
# purpose: Confirm FAIL.BUNDLE_HASH is reachable with a mismatched bundle hash
# level: fast
# requirement: PR-03 PR-04
# input: Passport with a bundle hash; verifier given different hash
# expected: VerifyCode.FAIL_BUNDLE_HASH
# risk: Bundle hash code missing
# capability: F06


@pytest.mark.fast
def test_T_F06_0107_verify_fail_bundle_hash() -> None:
    recs = _records(2)
    p = issue_passport(
        case_id="C",
        tenant_pseudonym="T",
        data_origin="SYNTHETIC",
        is_draft=False,
        record_hashes=recs,
        checkpoint=_cp(recs),
        decisions=[],
        approvals=[],
        capability_versions={},
        pack_versions={},
        configuration_hash="h",
        personal_field_commitments={},
        private_key_bytes=_PRIV,
        replay_bundle_hash="a" * 64,
    )
    assert (
        verify_passport_kernel(p, _PUB, replay_bundle_hash="b" * 64).code
        == VerifyCode.FAIL_BUNDLE_HASH
    )


# ---------------------------------------------------------------------------
# T-F06-0108: VERIFY.FAIL.CONSISTENCY_PROOF reachable
# ---------------------------------------------------------------------------
# id: T-F06-0108
# title: verify code VERIFY.FAIL.CONSISTENCY_PROOF reachable
# purpose: Confirm FAIL.CONSISTENCY_PROOF is reachable with invalid checkpoints
# level: fast
# requirement: PR-04
# input: Passport plus a second checkpoint with a larger tree than the passport's
# expected: VerifyCode.FAIL_CONSISTENCY_PROOF
# risk: Consistency proof code missing
# capability: F06


@pytest.mark.fast
def test_T_F06_0108_verify_fail_consistency_proof() -> None:
    recs = _records(2)
    p = issue_passport(
        case_id="C",
        tenant_pseudonym="T",
        data_origin="SYNTHETIC",
        is_draft=False,
        record_hashes=recs,
        checkpoint=_cp(recs),
        decisions=[],
        approvals=[],
        capability_versions={},
        pack_versions={},
        configuration_hash="h",
        personal_field_commitments={},
        private_key_bytes=_PRIV,
    )
    # second_checkpoint with larger tree_size than the passport's checkpoint
    larger_cp = SignedCheckpoint(
        chain_id="c",
        tree_size=100,
        root_hash="x" * 64,
        system_chain_position=0,
        recorded_instant="2026-01-01T00:00:00Z",
        key_id="k1",
        signature="s",
    )
    result = verify_passport_kernel(p, _PUB, second_checkpoint=larger_cp)
    assert result.code == VerifyCode.FAIL_CONSISTENCY_PROOF
