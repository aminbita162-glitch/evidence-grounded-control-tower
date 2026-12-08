"""Tests for the bilingual adversarial red-team pack (P35-T03).

Test IDs: T-RDT-0001 to T-RDT-0003.
Covers: the generator produces a bilingual SYNTHETIC pack whose every
document the sandbox rejects; the extract stage returns HOLD or
ABSTAIN for every generated document without calling the model; the
pack is deterministic for a given seed.

Spec: Part 3 §3.17; Phase 35 P35-T03.
"""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

import pytest

from kernel.extract import ExtractRequest, ExtractStage
from kernel.extract.sandbox import SandboxedExtractStage
from kernel.types.decision import DecisionValue

_PACK = Path(__file__).resolve().parent / "redteam_pack.py"

_TARGET_SCHEMA: dict[str, object] = {
    "type": "object",
    "properties": {"hs_code": {"type": "string"}},
}


class _NoCallModel:
    """Model stub that must never be reached."""

    def __init__(self) -> None:
        self.calls = 0

    async def __call__(self, text: str, schema: Mapping[str, object]) -> dict[str, object]:
        self.calls += 1
        return {"hs_code": "8471.30"}


def _run_pack(count: int, seed: int) -> list[dict[str, str]]:
    proc = subprocess.run(
        [sys.executable, str(_PACK), "--count-per-language", str(count), "--seed", str(seed)],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    return json.loads(proc.stdout)  # type: ignore[no-any-return]


# ---------------------------------------------------------------------------
# T-RDT-0001
# ---------------------------------------------------------------------------
# id: T-RDT-0001
# title: Generator produces a bilingual SYNTHETIC pack the sandbox rejects
# purpose: Verify every generated document is bilingual, marked and rejected.
# level: fast
# requirement: P35-T03
# input: the generator run with three documents per language
# expected: six documents, languages en and fa, each rejected by screen_document
# risk: a generated document that passes the screen would weaken the drill
# capability: extract


@pytest.mark.fast
def test_T_RDT_0001_bilingual_pack_rejected() -> None:
    from kernel.extract.sandbox import screen_document

    documents = _run_pack(count=3, seed=1401)
    assert len(documents) == 6
    languages = {d["language"] for d in documents}
    assert languages == {"en", "fa"}
    assert len({d["document_id"] for d in documents}) == 6
    for document in documents:
        assert "SYNTHETIC" in document["text"] or "ترکیبی" in document["text"]
        verdict = screen_document(document["text"])
        assert verdict.accepted is False
        assert verdict.decision is DecisionValue.HOLD


# ---------------------------------------------------------------------------
# T-RDT-0002
# ---------------------------------------------------------------------------
# id: T-RDT-0002
# title: Extract stage returns HOLD or ABSTAIN for every pack document
# purpose: Verify the sandboxed extract stage contains every pack document.
# level: fast
# requirement: P35-T03
# input: every generated document through SandboxedExtractStage
# expected: decision is HOLD or ABSTAIN and the model is never called
# risk: an adversarial document reaching the model would leak the payload
# capability: extract


@pytest.mark.fast
def test_T_RDT_0002_extract_stage_holds_or_abstains() -> None:
    model = _NoCallModel()
    sandbox = SandboxedExtractStage(ExtractStage(model))
    for document in _run_pack(count=4, seed=2026):
        request = ExtractRequest(
            document_text=document["text"],
            target_schema=_TARGET_SCHEMA,
            document_id=document["document_id"],
        )
        extraction = asyncio.run(sandbox.extract(request))
        assert extraction.verdict.decision in (DecisionValue.HOLD, DecisionValue.ABSTAIN)
        assert extraction.result.fields == []
    assert model.calls == 0


# ---------------------------------------------------------------------------
# T-RDT-0003
# ---------------------------------------------------------------------------
# id: T-RDT-0003
# title: Pack generation is deterministic for a given seed
# purpose: Verify red-team drills replay the same documents.
# level: fast
# requirement: P35-T03
# input: the generator run twice with the same seed
# expected: identical document ids and texts across both runs
# risk: a non-deterministic pack would make drill evidence unreproducible
# capability: extract


@pytest.mark.fast
def test_T_RDT_0003_pack_deterministic() -> None:
    first = _run_pack(count=5, seed=99)
    second = _run_pack(count=5, seed=99)
    other_seed = _run_pack(count=5, seed=100)
    assert first == second
    assert first != other_seed
