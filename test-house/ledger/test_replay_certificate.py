"""Tests for the deterministic replay certificate (ELEV-12 Item 3).

Test IDs: T-LED-0123 to T-LED-0132.
Covers: a successful full replay emits a deterministic certificate; a
failed replay emits none; the offline kernel check accepts the emitted
certificate and rejects tampered steps, roots, paths and hashes; the
standalone verifier (no Kernel import) accepts the certificate and
rejects a tampered one; the standalone CLI exits 0 on a valid
certificate file and 1 on a tampered one; a certificate without steps
fails closed.

Spec: ELEV-12 Item 3; Part 3 §3.5.
"""

from __future__ import annotations

import asyncio
import importlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.records import Actor
from kernel.ledger.replay import CaseExport, replay
from kernel.ledger.replay_certificate import (
    build_replay_certificate,
    certificate_payload,
    verify_replay_certificate,
)
from kernel.ledger.tree import ZERO_HASH

# The standalone verifier lives in a hyphenated package, so it is
# imported through importlib (the k18 test-house convention) and
# exercised through the CLI in T-LED-0132.
_standalone = importlib.import_module("tools.verify-certificate")

_REPO_ROOT = Path(__file__).resolve().parents[2]
_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")
_EVALUATION_TIME = "2000-01-07T00:00:00+00:00"


def _export() -> CaseExport:
    """Build a small SYNTHETIC case export with matching payloads."""

    async def _build() -> tuple[list[object], dict[str, object]]:
        chain = InMemoryCaseChain("SYN-TEN-0001", "case-replay-cert")
        first = {"fact": "SYN-FACT-0001"}
        second = {"decision": "HOLD", "reason_codes": ["SYN-RULE-01"]}
        await chain.append("Intake", _ACTOR, "fact_recorded", first)
        await chain.append("Decision", _ACTOR, "decision", second)
        records = await chain.list()
        payloads = {
            records[0].record_id: first,
            records[1].record_id: second,
        }
        return list(records), payloads

    records, payloads = asyncio.run(_build())
    return CaseExport(
        records=records,  # type: ignore[arg-type]
        payloads=payloads,
        evaluation_time=_EVALUATION_TIME,
        pack_versions={"SYN-PACK-01": "1.0.0"},
        model_outputs={},
    )


def _certificate_payload() -> dict[str, object]:
    export = _export()
    result = replay(export)
    assert result.ok, result.mismatches
    assert result.certificate is not None
    return certificate_payload(result.certificate)


# ---------------------------------------------------------------------------
# T-LED-0123
# ---------------------------------------------------------------------------
# id: T-LED-0123
# title: test_T_LED_0123_certificate_is_deterministic
# purpose: the same replayed records produce the same certificate
# level: fast
# requirement: ELEV-12-I03
# input: a SYNTHETIC case export replayed twice
# expected: identical certificate hashes and payload shapes
# risk: the certificate changes between identical replays
# capability: ledger
@pytest.mark.fast
def test_T_LED_0123_certificate_is_deterministic() -> None:
    """T-LED-0123: the replay certificate is deterministic."""
    export = _export()
    first = build_replay_certificate(list(export.records))
    second = build_replay_certificate(list(export.records))
    assert first.certificate_hash == second.certificate_hash
    payload = certificate_payload(first)
    assert payload["initial_root"] == ZERO_HASH
    assert payload["schema_version"] == 1
    steps = payload["steps"]
    assert isinstance(steps, list) and len(steps) == 2
    assert steps[0]["stage"] == "Intake"
    assert steps[1]["stage"] == "Decision"
    assert payload["final_root"]
    assert payload["merkle_path"]


# ---------------------------------------------------------------------------
# T-LED-0124
# ---------------------------------------------------------------------------
# id: T-LED-0124
# title: test_T_LED_0124_successful_replay_emits_certificate
# purpose: a successful full replay emits the certificate
# level: fast
# requirement: ELEV-12-I03
# input: a valid SYNTHETIC case export and a broken one
# expected: the valid replay carries a certificate; the broken one none
# risk: a failed replay produces a certificate
# capability: ledger
@pytest.mark.fast
def test_T_LED_0124_successful_replay_emits_certificate() -> None:
    """T-LED-0124: successful replay emits, failed replay does not."""
    result = replay(_export())
    assert result.ok, result.mismatches
    assert result.certificate is not None
    assert result.certificate.initial_root == ZERO_HASH
    broken = CaseExport(
        records=list(_export().records),
        payloads={},
        evaluation_time=_EVALUATION_TIME,
        pack_versions={},
        model_outputs={},
    )
    failed = replay(broken)
    assert not failed.ok
    assert failed.certificate is None


# ---------------------------------------------------------------------------
# T-LED-0125
# ---------------------------------------------------------------------------
# id: T-LED-0125
# title: test_T_LED_0125_kernel_check_accepts_emitted_certificate
# purpose: the offline kernel check accepts the emitted certificate
# level: fast
# requirement: ELEV-12-I03
# input: the serialized certificate of a successful replay
# expected: the offline check passes with no failures
# risk: a legitimate certificate fails its own offline check
# capability: ledger
@pytest.mark.fast
def test_T_LED_0125_kernel_check_accepts_emitted_certificate() -> None:
    """T-LED-0125: the offline kernel check accepts the certificate."""
    verification = verify_replay_certificate(_certificate_payload())
    assert verification.ok, verification.failures


# ---------------------------------------------------------------------------
# T-LED-0126
# ---------------------------------------------------------------------------
# id: T-LED-0126
# title: test_T_LED_0126_tampered_step_fails
# purpose: a tampered step record hash fails the offline check
# level: fast
# requirement: ELEV-12-I03
# input: a certificate whose first step hash was altered
# expected: the offline check fails on the root and hash checks
# risk: a spliced step passes as part of the replay
# capability: ledger
@pytest.mark.fast
def test_T_LED_0126_tampered_step_fails() -> None:
    """T-LED-0126: a tampered step hash fails the check."""
    payload = _certificate_payload()
    steps = payload["steps"]
    assert isinstance(steps, list) and steps
    tampered = dict(steps[0])
    tampered["record_hash"] = "f" * 64
    payload["steps"] = [tampered, *steps[1:]]
    verification = verify_replay_certificate(payload)
    assert not verification.ok
    assert "final root mismatch" in verification.failures


# ---------------------------------------------------------------------------
# T-LED-0127
# ---------------------------------------------------------------------------
# id: T-LED-0127
# title: test_T_LED_0127_tampered_final_root_fails
# purpose: a tampered final root fails the offline check
# level: fast
# requirement: ELEV-12-I03
# input: a certificate whose final root was altered
# expected: the offline check fails on the root check
# risk: a wrong root passes as the replay result
# capability: ledger
@pytest.mark.fast
def test_T_LED_0127_tampered_final_root_fails() -> None:
    """T-LED-0127: a tampered final root fails the check."""
    payload = _certificate_payload()
    payload["final_root"] = "e" * 64
    verification = verify_replay_certificate(payload)
    assert not verification.ok
    assert "final root mismatch" in verification.failures


# ---------------------------------------------------------------------------
# T-LED-0128
# ---------------------------------------------------------------------------
# id: T-LED-0128
# title: test_T_LED_0128_tampered_merkle_path_fails
# purpose: a tampered Merkle path fails the offline check
# level: fast
# requirement: ELEV-12-I03
# input: a certificate whose path entry was altered
# expected: the offline check fails on the path check
# risk: a wrong path passes as proof of the final step
# capability: ledger
@pytest.mark.fast
def test_T_LED_0128_tampered_merkle_path_fails() -> None:
    """T-LED-0128: a tampered Merkle path fails the check."""
    payload = _certificate_payload()
    path = payload["merkle_path"]
    assert isinstance(path, list) and path
    tampered = [["a" * 64, path[0][1]], *path[1:]]
    payload["merkle_path"] = tampered
    verification = verify_replay_certificate(payload)
    assert not verification.ok
    assert "merkle path does not reconstruct the final root" in verification.failures


# ---------------------------------------------------------------------------
# T-LED-0129
# ---------------------------------------------------------------------------
# id: T-LED-0129
# title: test_T_LED_0129_tampered_certificate_hash_fails
# purpose: a tampered certificate hash fails the offline check
# level: fast
# requirement: ELEV-12-I03
# input: a certificate whose binding digest was altered
# expected: the offline check fails on the hash check
# risk: altered certificate content passes with the old digest
# capability: ledger
@pytest.mark.fast
def test_T_LED_0129_tampered_certificate_hash_fails() -> None:
    """T-LED-0129: a tampered certificate hash fails the check."""
    payload = _certificate_payload()
    payload["certificate_hash"] = "0" * 64
    verification = verify_replay_certificate(payload)
    assert not verification.ok
    assert "certificate hash mismatch" in verification.failures


# ---------------------------------------------------------------------------
# T-LED-0130
# ---------------------------------------------------------------------------
# id: T-LED-0130
# title: test_T_LED_0130_standalone_verifier_accepts_certificate
# purpose: the standalone no-Kernel verifier accepts the certificate
# level: fast
# requirement: ELEV-12-I03
# input: the serialized certificate of a successful replay
# expected: the standalone check returns REPLAY_CERT.OK
# risk: the offline standalone check rejects a legitimate certificate
# capability: ledger
@pytest.mark.fast
def test_T_LED_0130_standalone_verifier_accepts_certificate() -> None:
    """T-LED-0130: the standalone verifier accepts the certificate."""
    code, checks = _standalone.verify_replay_certificate(_certificate_payload())
    assert code == _standalone.REPLAY_CERT_OK, checks


# ---------------------------------------------------------------------------
# T-LED-0131
# ---------------------------------------------------------------------------
# id: T-LED-0131
# title: test_T_LED_0131_standalone_verifier_rejects_tampering
# purpose: the standalone verifier rejects a tampered certificate
# level: fast
# requirement: ELEV-12-I03
# input: a certificate whose step hash and digest were altered
# expected: the standalone check returns REPLAY_CERT.FAIL
# risk: the standalone check accepts tampered certificates
# capability: ledger
@pytest.mark.fast
def test_T_LED_0131_standalone_verifier_rejects_tampering() -> None:
    """T-LED-0131: the standalone verifier rejects tampering."""
    payload = _certificate_payload()
    steps = payload["steps"]
    assert isinstance(steps, list) and steps
    tampered_step = dict(steps[0])
    tampered_step["record_hash"] = "f" * 64
    payload["steps"] = [tampered_step, *steps[1:]]
    code, checks = _standalone.verify_replay_certificate(payload)
    assert code == _standalone.REPLAY_CERT_FAIL
    assert checks


# ---------------------------------------------------------------------------
# T-LED-0132
# ---------------------------------------------------------------------------
# id: T-LED-0132
# title: test_T_LED_0132_standalone_cli_exit_codes
# purpose: the standalone CLI exits 0 on a valid file and 1 on tampering
# level: fast
# requirement: ELEV-12-I03
# input: certificate files written to a temporary directory
# expected: exit code 0 for the valid certificate, 1 for the tampered one
# risk: the offline CLI misreports verification outcomes
# capability: ledger
@pytest.mark.fast
def test_T_LED_0132_standalone_cli_exit_codes(tmp_path: Path) -> None:
    """T-LED-0132: the standalone CLI exit codes follow the checks."""
    valid = tmp_path / "replay-certificate.json"
    valid.write_text(json.dumps(_certificate_payload()), encoding="utf-8")
    ok = subprocess.run(
        [
            sys.executable,
            str(_REPO_ROOT / "tools/verify-certificate/__init__.py"),
            str(valid),
            "--replay",
        ],
        cwd=_REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert ok.returncode == 0, ok.stdout + ok.stderr
    assert "result: REPLAY_CERT.OK" in ok.stdout

    payload = _certificate_payload()
    payload["final_root"] = "e" * 64
    tampered = tmp_path / "replay-certificate-tampered.json"
    tampered.write_text(json.dumps(payload), encoding="utf-8")
    bad = subprocess.run(
        [
            sys.executable,
            str(_REPO_ROOT / "tools/verify-certificate/__init__.py"),
            str(tampered),
            "--replay",
        ],
        cwd=_REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert bad.returncode == 1, bad.stdout + bad.stderr
    assert "result: REPLAY_CERT.FAIL" in bad.stdout

    empty = tmp_path / "replay-certificate-empty.json"
    empty.write_text(json.dumps({"schema_version": 1}), encoding="utf-8")
    none = subprocess.run(
        [
            sys.executable,
            str(_REPO_ROOT / "tools/verify-certificate/__init__.py"),
            str(empty),
            "--replay",
        ],
        cwd=_REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert none.returncode == 1
