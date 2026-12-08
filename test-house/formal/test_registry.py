"""Formal assurance registry tests (P37-T04).

Test IDs: T-FRM-0001 to T-FRM-0003.
Covers: a successful bind of the existing TLA+ artifact with its model
hash and the evidence write, a hash mismatch, and a missing artifact.

Spec: Part 3 §3.5; P37-T04.
"""

from __future__ import annotations

import asyncio
import hashlib
from pathlib import Path

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from tools.formal.bind import (
    FormalAssuranceError,
    bind_formal_artifact,
    store_formal_evidence,
)

_TLA = Path("docs/architecture/isolation.tla")


# ---------------------------------------------------------------------------
# T-FRM-0001
# ---------------------------------------------------------------------------
# id: T-FRM-0001
# title: test_T_FRM_0001_successful_bind_and_evidence_write
# purpose: the existing TLA+ artifact binds with its model hash and stores as evidence
# level: fast
# requirement: P37-T04
# input: docs/architecture/isolation.tla with tool name, version and check result
# expected: model hash equals the sha256 of the file; the chain holds one evidence record
# risk: the registry entry does not match the artifact bytes
# capability: ledger
@pytest.mark.fast
def test_T_FRM_0001_successful_bind_and_evidence_write() -> None:
    """T-FRM-0001: a successful bind registers the artifact as evidence."""

    async def _run() -> None:
        artifact = bind_formal_artifact(
            _TLA,
            tool="tlaplus",
            tool_version="1.7.0",
            check_result="passed",
        )
        expected = hashlib.sha256(_TLA.read_bytes()).hexdigest()
        assert artifact.model_hash == expected
        chain = InMemoryCaseChain("tenant-a", "case-formal")
        await store_formal_evidence(chain, artifact)
        records = await chain.list()
        evidence = [r for r in records if r.record_type == "evidence"]
        assert len(evidence) == 1

    asyncio.run(_run())


# ---------------------------------------------------------------------------
# T-FRM-0002
# ---------------------------------------------------------------------------
# id: T-FRM-0002
# title: test_T_FRM_0002_hash_mismatch_rejected
# purpose: a bind whose expected model hash differs from the artifact fails
# level: fast
# requirement: P37-T04
# input: the TLA+ artifact with a wrong expected_model_hash
# expected: bind_formal_artifact raises ValueError
# risk: a modified artifact is registered against a stale hash
# capability: ledger
@pytest.mark.fast
def test_T_FRM_0002_hash_mismatch_rejected() -> None:
    """T-FRM-0002: a hash mismatch raises."""
    with pytest.raises(ValueError, match="model hash mismatch"):
        bind_formal_artifact(
            _TLA,
            tool="tlaplus",
            tool_version="1.7.0",
            check_result="passed",
            expected_model_hash="0" * 64,
        )


# ---------------------------------------------------------------------------
# T-FRM-0003
# ---------------------------------------------------------------------------
# id: T-FRM-0003
# title: test_T_FRM_0003_missing_artifact_rejected
# purpose: a bind for a file that does not exist fails
# level: fast
# requirement: P37-T04
# input: a path that does not exist
# expected: bind_formal_artifact raises FormalAssuranceError
# risk: an assurance entry names an artifact that is absent
# capability: ledger
@pytest.mark.fast
def test_T_FRM_0003_missing_artifact_rejected() -> None:
    """T-FRM-0003: a missing artifact raises."""
    with pytest.raises(FormalAssuranceError, match="artifact not found"):
        bind_formal_artifact(
            Path("docs/architecture/absent-model.tla"),
            tool="tlaplus",
            tool_version="1.7.0",
            check_result="passed",
        )
