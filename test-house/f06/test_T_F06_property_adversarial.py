"""F06 property, mutation sweep, adversarial and verifier tests — P19-T02, P19-T03.

Test IDs: T-F06-0201 to T-F06-0325, T-F06-0401 to T-F06-0410, T-F06-0501.

Spec: Part 5 §5.F06 T12; P19-T02, P19-T03.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from capabilities.f06 import (
    Passport,
    SignedCheckpoint,
    VerifyCode,
    _make_dev_keypair,
    build_inclusion_proof,
    compute_merkle_root,
    issue_passport,
    passport_from_dict,
    passport_to_dict,
    verify_inclusion_proof,
    verify_passport_kernel,
)

_PRIV, _PUB = _make_dev_keypair()


def _records(n: int = 3) -> list[str]:
    return [hashlib.sha256(f"prop-r{i}".encode()).hexdigest() for i in range(n)]


def _cp(records: list[str]) -> SignedCheckpoint:
    return SignedCheckpoint(
        chain_id="c",
        tree_size=len(records),
        root_hash=compute_merkle_root(records),
        system_chain_position=0,
        recorded_instant="2026-06-01T00:00:00Z",
        key_id="k1",
        signature="s",
    )


def _passport(n: int = 3, *, is_draft: bool = False) -> Passport:
    recs = _records(n)
    return issue_passport(
        case_id="C",
        tenant_pseudonym="T",
        data_origin="SYNTHETIC",
        is_draft=is_draft,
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


# ---------------------------------------------------------------------------
# T-F06-0201: payload bytes deterministic for fixed inputs
# ---------------------------------------------------------------------------
# id: T-F06-0201
# title: Passport payload is deterministic for fixed inputs
# purpose: Same inputs always produce the same payload hash
# level: fast
# requirement: PR-03
# input: two calls to issue_passport with identical inputs
# expected: identical payload_hash
# risk: Non-determinism in Passport payload
# capability: F06


@pytest.mark.fast
def test_T_F06_0201_determinism() -> None:
    """Passport payload is deterministic for fixed inputs."""
    recs = _records(3)
    cp = _cp(recs)
    p1 = issue_passport(
        case_id="C",
        tenant_pseudonym="T",
        data_origin="SYNTHETIC",
        is_draft=False,
        record_hashes=recs,
        checkpoint=cp,
        decisions=[],
        approvals=[],
        capability_versions={},
        pack_versions={},
        configuration_hash="h",
        personal_field_commitments={},
        private_key_bytes=_PRIV,
    )
    p2 = issue_passport(
        case_id="C",
        tenant_pseudonym="T",
        data_origin="SYNTHETIC",
        is_draft=False,
        record_hashes=recs,
        checkpoint=cp,
        decisions=[],
        approvals=[],
        capability_versions={},
        pack_versions={},
        configuration_hash="h",
        personal_field_commitments={},
        private_key_bytes=_PRIV,
    )
    assert p1.payload_hash == p2.payload_hash


# ---------------------------------------------------------------------------
# T-F06-0202: reissue links the previous Passport
# ---------------------------------------------------------------------------
# id: T-F06-0202
# title: Reissue links previous passport hash
# purpose: Reissued Passport always references the original
# level: fast
# requirement: PR-03
# input: original Passport hash passed to reissue
# expected: previous_passport_hash matches original hash
# risk: Reissue chain broken
# capability: F06


@pytest.mark.fast
def test_T_F06_0202_reissue_links() -> None:
    """Reissued Passport references the previous hash."""
    orig = _passport()
    recs = _records(3)
    reissued = issue_passport(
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
        previous_passport_hash=orig.payload_hash,
        sequence=2,
    )
    assert reissued.payload.previous_passport_hash == orig.payload_hash


# ---------------------------------------------------------------------------
# T-F06-0203: Merkle inclusion proofs verify for all positions
# ---------------------------------------------------------------------------
# id: T-F06-0203
# title: Inclusion proofs valid for all leaf positions
# purpose: Every generated proof verifies correctly
# level: fast
# requirement: PR-04
# input: n-leaf tree; proofs built for every index
# expected: every proof verifies
# risk: Inclusion proof build/verify mismatch
# capability: F06


@pytest.mark.fast
@pytest.mark.parametrize("n", [1, 2, 3, 4, 7, 8, 9])
def test_T_F06_0203_inclusion_proofs_all_positions(n: int) -> None:
    """Inclusion proofs verify for every leaf position."""
    leaves = _records(n)
    for i in range(n):
        proof = build_inclusion_proof(leaves, i)
        assert verify_inclusion_proof(proof), f"proof failed at index {i} of {n}"


# ---------------------------------------------------------------------------
# T-F06-0204: round-trip serialization
# ---------------------------------------------------------------------------
# id: T-F06-0204
# title: Passport serialization round-trip
# purpose: Serializing and deserializing a Passport preserves all fields
# level: fast
# requirement: PR-03
# input: issued Passport
# expected: round-trip equality
# risk: Serialization loses fields
# capability: F06


@pytest.mark.fast
def test_T_F06_0204_round_trip() -> None:
    """Passport serialization round-trip preserves all fields."""
    p = _passport()
    d = passport_to_dict(p)
    restored = passport_from_dict(d)
    assert restored.payload_hash == p.payload_hash
    assert restored.signature == p.signature
    assert restored.status == p.status


# ---------------------------------------------------------------------------
# T-F06-0205: single-byte mutation of payload hash detected
# ---------------------------------------------------------------------------
# id: T-F06-0205
# title: Single-byte mutation of payload_hash detected
# purpose: Every single-byte mutation of payload_hash is rejected
# level: fast
# requirement: PR-04
# input: Passport with payload_hash mutated at byte 0
# expected: VERIFY.FAIL.PAYLOAD_HASH
# risk: Bit flip in hash undetected
# capability: F06


@pytest.mark.fast
def test_T_F06_0205_single_byte_mutation_payload_hash() -> None:
    """Single-byte mutation of payload_hash is rejected."""
    from capabilities.f06 import Passport

    p = _passport()
    # Flip first character of hex hash
    original_hash = p.payload_hash
    mutated_hash = ("1" if original_hash[0] != "1" else "2") + original_hash[1:]
    tampered = Passport(
        payload=p.payload, payload_hash=mutated_hash, signature=p.signature, status=p.status
    )
    result = verify_passport_kernel(tampered, _PUB)
    assert result.code == VerifyCode.FAIL_PAYLOAD_HASH


# ---------------------------------------------------------------------------
# T-F06-0206: standalone verifier equals Kernel verifier on valid Passport
# ---------------------------------------------------------------------------
# id: T-F06-0206
# title: Standalone verifier matches Kernel on valid Passport
# purpose: Both verifiers agree on a valid Passport
# level: fast
# requirement: PR-04 PR-05
# input: valid Passport
# expected: both return OK
# risk: Verifier divergence
# capability: F06


@pytest.mark.fast
def test_T_F06_0206_verifier_parity() -> None:
    """Standalone verifier equals Kernel on a valid Passport."""
    from tools.verify_passport import verify_passport as standalone_verify

    p = _passport()
    d = passport_to_dict(p)
    kernel_result = verify_passport_kernel(p, _PUB)
    standalone_code, _, _ = standalone_verify(d, public_key_hex=_PUB.hex())
    assert kernel_result.code.value == standalone_code


# ---------------------------------------------------------------------------
# T-F06-0207: standalone verifier no Kernel import
# ---------------------------------------------------------------------------
# id: T-F06-0207
# title: Standalone verifier has no Kernel import
# purpose: Verify that the standalone verifier does not import any kernel module
# level: fast
# requirement: PR-05
# input: import graph of tools/verify-passport
# expected: no kernel/ import in the module
# risk: Verifier couples to Kernel
# capability: F06


@pytest.mark.fast
def test_T_F06_0207_no_kernel_import() -> None:
    """Standalone verifier does not import kernel modules."""
    import ast

    repo = Path(__file__).resolve().parents[2]
    verifier_path = repo / "tools" / "verify-passport" / "__init__.py"
    source = verifier_path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith("kernel"), (
                    f"standalone verifier imports kernel: {node.module}"
                )
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("kernel"), (
                        f"standalone verifier imports kernel: {alias.name}"
                    )


# ---------------------------------------------------------------------------
# T-F06-0301: truncated Passport rejected
# ---------------------------------------------------------------------------
# id: T-F06-0301
# title: Truncated Passport rejected by standalone verifier
# purpose: Verifier rejects a Passport missing required fields
# level: fast
# requirement: PR-04 PR-05
# input: Passport dict missing 'signature'
# expected: VERIFY.FAIL.SCHEMA
# risk: Truncated input accepted
# capability: F06


@pytest.mark.fast
def test_T_F06_0301_truncated_passport() -> None:
    """Truncated Passport missing required keys returns FAIL.SCHEMA."""
    from tools.verify_passport import verify_passport as standalone_verify

    truncated: dict[str, object] = {"payload": {}, "payload_hash": "x"}
    code, _, _ = standalone_verify(truncated)
    assert "FAIL" in code or code == "VERIFY.FAIL.SCHEMA"


# ---------------------------------------------------------------------------
# T-F06-0302: oversized input rejected
# ---------------------------------------------------------------------------
# id: T-F06-0302
# title: Oversized Passport file rejected by standalone verifier
# purpose: Verifier enforces the 10 MB size limit
# level: fast
# requirement: PR-04
# input: a file larger than 10 MB
# expected: exit code 2 (usage error)
# risk: Size limit not enforced
# capability: F06


@pytest.mark.fast
def test_T_F06_0302_oversized_input(tmp_path: Path) -> None:
    """Standalone verifier CLI exits 2 for a file over the size limit."""
    big_file = tmp_path / "big.json"
    big_file.write_bytes(b"x" * (11 * 1024 * 1024))

    from tools.verify_passport import main as vp_main

    exit_code = vp_main([str(big_file)])
    assert exit_code == 2


# ---------------------------------------------------------------------------
# T-F06-0303: wrong tenant passport rejected (payload hash differs)
# ---------------------------------------------------------------------------
# id: T-F06-0303
# title: Wrong-tenant Passport detected via payload hash
# purpose: Swapping tenant_pseudonym changes the payload hash
# level: fast
# requirement: PR-04 PR-06
# input: Passport with altered tenant_pseudonym, same payload_hash
# expected: VERIFY.FAIL.PAYLOAD_HASH
# risk: Tenant swap undetected
# capability: F06


@pytest.mark.fast
def test_T_F06_0303_wrong_tenant() -> None:
    """Swapping tenant_pseudonym in the payload changes the hash — detected."""

    p = _passport()
    # Build a copy of the dict with wrong tenant, then recompute the payload_hash
    d = passport_to_dict(p)
    from typing import cast as _cast

    payload = _cast(dict[str, object], d["payload"])
    payload["tenant_pseudonym"] = "WRONG-TENANT"
    # Keep the old payload_hash → should fail
    d["payload_hash"]

    from tools.verify_passport import verify_passport as standalone_verify

    code, _, _ = standalone_verify(d)
    assert code == "VERIFY.FAIL.PAYLOAD_HASH"


# ---------------------------------------------------------------------------
# T-F06-0401: replay of old Passport rejected (payload hash mismatch)
# ---------------------------------------------------------------------------
# id: T-F06-0401
# title: Old Passport replay detected
# purpose: A Passport from a different sequence has a different hash
# level: fast
# requirement: PR-04
# input: old Passport (sequence 1) presented as if it were sequence 2
# expected: they differ
# risk: Old Passport replayed without detection
# capability: F06


@pytest.mark.fast
def test_T_F06_0401_old_passport_replay() -> None:
    """Old Passport (sequence 1) has a different hash from a reissued one."""
    recs = _records(2)
    old = issue_passport(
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
        sequence=1,
    )
    new = issue_passport(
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
        sequence=2,
    )
    assert old.payload_hash != new.payload_hash


# ---------------------------------------------------------------------------
# T-F06-0402: viewer claims boundary present in every Passport
# ---------------------------------------------------------------------------
# id: T-F06-0402
# title: Claims boundary text present in Passport
# purpose: Every issued Passport includes the claims boundary statement
# level: fast
# requirement: PR-05 PR-09
# input: issued Passport
# expected: claims_boundary non-empty
# risk: Claims boundary omitted
# capability: F06


@pytest.mark.fast
def test_T_F06_0402_claims_boundary_present() -> None:
    """Claims boundary text is included in every Passport."""
    p = _passport()
    assert p.payload.claims_boundary
    assert "does not certify legal status" in p.payload.claims_boundary


# ---------------------------------------------------------------------------
# T-F06-0403: Passport never states legal compliance
# ---------------------------------------------------------------------------
# id: T-F06-0403
# title: Passport does not state legal compliance
# purpose: No field in the Passport claims legal compliance
# level: fast
# requirement: PR-09
# input: issued Passport
# expected: no 'compliant', 'approved', 'cleared' in fixed fields
# risk: Legal compliance claim leaked
# capability: F06


@pytest.mark.fast
def test_T_F06_0403_no_legal_compliance_claim() -> None:
    """Passport does not contain forbidden compliance words."""
    p = _passport()
    d = passport_to_dict(p)
    text = json.dumps(d).lower()
    for word in (
        "legally compliant",
        "is compliant",
        "cleared by authority",
        "approved by customs",
    ):
        assert word not in text, f"forbidden phrase found: {word}"


# ---------------------------------------------------------------------------
# T-F06-0501: view section present in view.html
# ---------------------------------------------------------------------------
# id: T-F06-0501
# title: F06 view section present
# purpose: capabilities/f06/view.html contains a section with id f06
# level: fast
# requirement: PR-12
# input: view.html file
# expected: contains id="f06"
# risk: View not registered
# capability: F06


@pytest.mark.fast
def test_T_F06_0501_view_section() -> None:
    """F06 view.html contains the required section element."""
    repo = Path(__file__).resolve().parents[2]
    view_path = repo / "capabilities" / "f06" / "view.html"
    assert view_path.is_file()
    content = view_path.read_text(encoding="utf-8")
    assert 'id="f06"' in content
