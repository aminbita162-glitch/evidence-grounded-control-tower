"""Tests for the automated compliance evidence exporter (P38-T04).

Test IDs: T-EXP-0001 to T-EXP-0006.
Covers: the package is complete and self-contained; the package is
deterministic; a tampered record fails verification; a tampered package
hash fails; offline verification needs no exporter state; a package
without the SYNTHETIC flag is refused.

Spec: Part 3 §3.5, §3.17; Phase 38 P38-T04.
"""

from __future__ import annotations

import json

import pytest

from kernel.ledger.records import Actor, LedgerRecord, compute_payload_hash, compute_record_hash
from kernel.ledger.tree import ZERO_HASH
from tools.export.compliance import (
    REQUIRED_MANIFEST_KEYS,
    export_compliance_package,
    serialize_package,
    verify_compliance_package,
)

_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")
_CREATED_AT = "2026-01-01T00:00:00Z"


def _record(seq: int, prev_hash: str) -> LedgerRecord:
    """Build one chained SYNTHETIC evidence record."""
    payload = {"case_id": "case-compliance", "seq": seq, "fact": f"SYN-FACT-{seq:04d}"}
    payload_hash = compute_payload_hash(payload)
    record_without_hash = {
        "seq": seq,
        "record_id": f"SYN-REC-{seq:04d}",
        "tenant_id": "SYN-TEN-0001",
        "case_id": "case-compliance",
        "stage": "Decision" if seq == 2 else "Intake",
        "actor_kind": _ACTOR.kind,
        "actor_id": _ACTOR.id,
        "type": "decision" if seq == 2 else "fact_recorded",
        "payload_hash": payload_hash,
        "salt_id": None,
        "payload_ref": f"synthetic://case-compliance/{seq:04d}",
        "prev_hash": prev_hash,
        "alg": "sha256",
        "schema_version": 1,
    }
    return LedgerRecord(
        seq=seq,
        record_id=f"SYN-REC-{seq:04d}",
        tenant_id="SYN-TEN-0001",
        case_id="case-compliance",
        stage="Decision" if seq == 2 else "Intake",
        actor=_ACTOR,
        record_type="decision" if seq == 2 else "fact_recorded",
        payload_hash=payload_hash,
        salt_id=None,
        payload_ref=f"synthetic://case-compliance/{seq:04d}",
        prev_hash=prev_hash,
        record_hash=compute_record_hash(record_without_hash, prev_hash),
    )


def _records() -> list[LedgerRecord]:
    """Build a three-record SYNTHETIC chain."""
    first = _record(1, ZERO_HASH)
    second = _record(2, first.record_hash)
    third = _record(3, second.record_hash)
    return [first, second, third]


def _package() -> dict[str, object]:
    """Build a valid SYNTHETIC compliance package."""
    return export_compliance_package(
        _records(),
        case_id="case-compliance",
        tenant_id="SYN-TEN-0001",
        decision_record_id="SYN-REC-0002",
        created_at=_CREATED_AT,
    )


def _package_text() -> str:
    """Return the serialized package text."""
    return serialize_package(_package())


# ---------------------------------------------------------------------------
# T-EXP-0001 — package is complete and self-contained
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_EXP_0001_package_complete() -> None:
    """T-EXP-0001: package complete.

    id: T-EXP-0001
    title: package is complete and self-contained
    purpose: Verify the package carries every manifest key, records and proofs
    level: fast
    requirement: P38-T04
    input: a package exported from a three-record SYNTHETIC chain
    expected: every required manifest key present, three records and three proofs
    risk: an incomplete package fails a compliance audit later
    capability: compliance
    """
    package = _package()
    manifest = package["manifest"]
    assert isinstance(manifest, dict)
    for key in REQUIRED_MANIFEST_KEYS:
        assert key in manifest, key
        assert manifest[key] != ""
    assert manifest["synthetic"] is True
    assert manifest["record_count"] == 3
    records = package["records"]
    proofs = package["proofs"]
    assert isinstance(records, list)
    assert isinstance(proofs, list)
    assert len(records) == 3
    assert len(proofs) == 3


# ---------------------------------------------------------------------------
# T-EXP-0002 — package is deterministic
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_EXP_0002_package_deterministic() -> None:
    """T-EXP-0002: package deterministic.

    id: T-EXP-0002
    title: package serialization is deterministic
    purpose: Verify the same inputs produce byte-identical package text
    level: fast
    requirement: P38-T04
    input: two exports of the same record list and manifest inputs
    expected: identical serialized package bytes
    risk: a non-deterministic package cannot be reproduced in an audit
    capability: compliance
    """
    assert _package_text() == _package_text()


# ---------------------------------------------------------------------------
# T-EXP-0003 — tampered record fails verification
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_EXP_0003_tampered_record_detected() -> None:
    """T-EXP-0003: tampered record detected.

    id: T-EXP-0003
    title: tampered record fails offline verification
    purpose: Verify tamper detection over the serialized records
    level: fast
    requirement: P38-T04
    input: a package whose second record payload hash was altered
    expected: verification fails with a record hash mismatch and a root mismatch
    risk: an altered evidence record passes as genuine
    capability: compliance
    """
    package = _package()
    records = package["records"]
    assert isinstance(records, list)
    second = records[1]
    assert isinstance(second, dict)
    second["payload_hash"] = "f" * 64
    result = verify_compliance_package(serialize_package(package))
    assert result.ok is False
    assert any("record hash mismatch" in f for f in result.failures)
    assert any("package hash mismatch" in f for f in result.failures)


# ---------------------------------------------------------------------------
# T-EXP-0004 — tampered package hash fails verification
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_EXP_0004_tampered_package_hash_detected() -> None:
    """T-EXP-0004: tampered package hash detected.

    id: T-EXP-0004
    title: tampered package hash fails offline verification
    purpose: Verify the integrity hash binds manifest, records and proofs
    level: fast
    requirement: P38-T04
    input: a package whose manifest decision id was changed after export
    expected: verification fails with a package hash mismatch
    risk: a substituted manifest passes as the exported one
    capability: compliance
    """
    package = _package()
    manifest = package["manifest"]
    assert isinstance(manifest, dict)
    manifest["decision_record_id"] = "SYN-REC-9999"
    result = verify_compliance_package(serialize_package(package))
    assert result.ok is False
    assert "package hash mismatch" in result.failures


# ---------------------------------------------------------------------------
# T-EXP-0005 — offline verification of the untampered package
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_EXP_0005_offline_verify_clean() -> None:
    """T-EXP-0005: offline verify clean.

    id: T-EXP-0005
    title: untampered package verifies offline
    purpose: Verify a third party can verify the package from the text alone
    level: fast
    requirement: P38-T04
    input: the serialized package text, verified without exporter state
    expected: verification passes with no failures
    risk: a genuine package is rejected by the offline verifier
    capability: compliance
    """
    text = _package_text()
    assert json.loads(text)["manifest"]["synthetic"] is True
    result = verify_compliance_package(text)
    assert result.ok is True
    assert result.failures == []


# ---------------------------------------------------------------------------
# T-EXP-0006 — package without the SYNTHETIC flag is refused
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_EXP_0006_synthetic_flag_required() -> None:
    """T-EXP-0006: synthetic flag required.

    id: T-EXP-0006
    title: package without the SYNTHETIC flag is refused
    purpose: Verify the verifier fails closed on a package with the flag cleared
    level: fast
    requirement: P38-T04
    input: a package whose manifest synthetic flag was set to False
    expected: verification fails with the synthetic flag failure
    risk: non-synthetic data passes through the compliance path
    capability: compliance
    """
    package = _package()
    manifest = package["manifest"]
    assert isinstance(manifest, dict)
    manifest["synthetic"] = False
    result = verify_compliance_package(serialize_package(package))
    assert result.ok is False
    assert "synthetic flag not set" in result.failures
