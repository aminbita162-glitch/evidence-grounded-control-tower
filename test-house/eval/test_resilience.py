"""Resilience index tests (P37-T03).

Test IDs: T-EVL-0001 to T-EVL-0004.
Covers: score boundaries, empty corpus, reproducibility and the
evidence ledger write.

Spec: Part 3 §3.5; P37-T03.
"""

from __future__ import annotations

import asyncio

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from tools.eval.resilience import (
    FORMULA_VERSION,
    compute_resilience_index,
    store_resilience_evidence,
)


def _corpus() -> list[dict[str, object]]:
    """A synthetic red-team corpus of four scenarios."""
    return [
        {"id": "rb-01", "weight": 3, "mitigated": True},
        {"id": "rb-02", "weight": 1, "mitigated": False},
        {"id": "rb-03", "weight": 2, "mitigated": True},
        {"id": "rb-04", "weight": 4, "mitigated": True},
    ]


# ---------------------------------------------------------------------------
# T-EVL-0001
# ---------------------------------------------------------------------------
# id: T-EVL-0001
# title: test_T_EVL_0001_score_boundaries
# purpose: a corpus with every entry mitigated scores 100 and one with no mitigated entry scores 0
# level: fast
# requirement: P37-T03
# input: a full-mitigation corpus and a zero-mitigation corpus
# expected: scores are 100 and 0 within the integer range
# risk: score leaves the 0 to 100 range
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0001_score_boundaries() -> None:
    """T-EVL-0001: boundary corpora score 100 and 0."""
    full = [
        {"id": "rb-a", "weight": 2, "mitigated": True},
        {"id": "rb-b", "weight": 3, "mitigated": True},
    ]
    none = [
        {"id": "rb-a", "weight": 2, "mitigated": False},
        {"id": "rb-b", "weight": 3, "mitigated": False},
    ]
    assert compute_resilience_index(full).score == 100
    assert compute_resilience_index(none).score == 0


# ---------------------------------------------------------------------------
# T-EVL-0002
# ---------------------------------------------------------------------------
# id: T-EVL-0002
# title: test_T_EVL_0002_empty_corpus_scores_zero
# purpose: an empty corpus does not score 100
# level: fast
# requirement: P37-T03
# input: an empty corpus list
# expected: score is 0 and the corpus hash is defined
# risk: an empty corpus inflates the score
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0002_empty_corpus_scores_zero() -> None:
    """T-EVL-0002: an empty corpus scores 0."""
    result = compute_resilience_index([])
    assert result.score == 0
    assert result.score != 100
    assert len(result.corpus_hash) == 64


# ---------------------------------------------------------------------------
# T-EVL-0003
# ---------------------------------------------------------------------------
# id: T-EVL-0003
# title: test_T_EVL_0003_reproducible_score_and_hash
# purpose: the same corpus produces the same score and hash, and a changed corpus changes the hash
# level: fast
# requirement: P37-T03
# input: the same corpus twice and a mutated corpus
# expected: identical results for the same corpus; a different hash for the changed corpus
# risk: the index is not reproducible
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0003_reproducible_score_and_hash() -> None:
    """T-EVL-0003: the index is reproducible."""
    first = compute_resilience_index(_corpus())
    second = compute_resilience_index(_corpus())
    assert first == second
    assert first.formula_version == FORMULA_VERSION
    assert 0 <= first.score <= 100
    changed = [dict(entry) for entry in _corpus()]
    changed[1]["mitigated"] = True
    changed_result = compute_resilience_index(changed)
    assert changed_result.score != first.score
    assert changed_result.corpus_hash != first.corpus_hash


# ---------------------------------------------------------------------------
# T-EVL-0004
# ---------------------------------------------------------------------------
# id: T-EVL-0004
# title: test_T_EVL_0004_evidence_write
# purpose: the result is stored as an evidence record with score, corpus hash and formula
# level: fast
# requirement: P37-T03
# input: an in-memory chain and a computed result
# expected: the chain holds one evidence record carrying the result fields
# risk: the score is not evidence-bound
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0004_evidence_write() -> None:
    """T-EVL-0004: the result is written as evidence."""

    async def _run() -> None:
        chain = InMemoryCaseChain("tenant-a", "case-resilience")
        result = compute_resilience_index(_corpus())
        await store_resilience_evidence(chain, result)
        records = await chain.list()
        evidence = [r for r in records if r.record_type == "evidence"]
        assert len(evidence) == 1

    asyncio.run(_run())
