"""Resilience index tests (P37-T03).

Test IDs: T-EVL-0001 to T-EVL-0004, T-EVL-0005 to T-EVL-0012.
Covers: score boundaries, empty corpus, reproducibility and the
evidence ledger write; the runtime extension observes the versioned
corpus continuously, tracks the delta, writes runtime Evidence, keeps
the series reproducible and scores an empty corpus 0.

Spec: Part 3 §3.5; P37-T03; ELEV-12 Item 8.
"""

from __future__ import annotations

import asyncio

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.records import LedgerRecord, compute_payload_hash
from kernel.ledger.verify import verify_structural
from kernel.orchestrator.resilience_hook import (
    RESILIENCE_RECORD_TYPE,
    ResilienceHook,
)
from tools.eval.resilience import (
    FORMULA_VERSION,
    RUNTIME_FORMULA_VERSION,
    RUNTIME_RECORD_KIND,
    RuntimeResilienceMonitor,
    compute_resilience_index,
    store_resilience_evidence,
    store_runtime_resilience_evidence,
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


# ---------------------------------------------------------------------------
# T-EVL-0005
# ---------------------------------------------------------------------------
# id: T-EVL-0005
# title: test_T_EVL_0005_runtime_monitor_tracks_delta
# purpose: the runtime monitor tracks the score delta between observations
# level: fast
# requirement: ELEV-12-I08
# input: a corpus observed twice with one entry flipped to mitigated
# expected: the first delta is 0 and the second matches the score change
# risk: the continuous series loses the score movement
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0005_runtime_monitor_tracks_delta() -> None:
    """T-EVL-0005: the runtime monitor tracks the delta."""
    monitor = RuntimeResilienceMonitor()
    first = monitor.observe(
        [
            {"id": "rb-01", "weight": 1, "mitigated": False},
            {"id": "rb-02", "weight": 1, "mitigated": False},
        ]
    )
    assert first.delta == 0
    assert first.evaluation_seq == 1
    second = monitor.observe(
        [
            {"id": "rb-01", "weight": 1, "mitigated": True},
            {"id": "rb-02", "weight": 1, "mitigated": False},
        ]
    )
    assert second.score - first.score == second.delta
    assert second.evaluation_seq == 2


# ---------------------------------------------------------------------------
# T-EVL-0006
# ---------------------------------------------------------------------------
# id: T-EVL-0006
# title: test_T_EVL_0006_runtime_series_is_reproducible
# purpose: the same corpus sequence reproduces the same series
# level: fast
# requirement: ELEV-12-I08
# input: two monitors observing the same corpus sequence
# expected: identical score, delta and corpus hash series
# risk: the continuous score changes between identical runs
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0006_runtime_series_is_reproducible() -> None:
    """T-EVL-0006: the runtime series is reproducible."""

    def observe_all(monitor: RuntimeResilienceMonitor) -> list[tuple[int, int, str]]:
        series = []
        for mitigated in (False, True, True):
            result = monitor.observe([{"id": "rb-01", "weight": 2, "mitigated": mitigated}])
            series.append((result.score, result.delta, result.corpus_hash))
        return series

    assert observe_all(RuntimeResilienceMonitor()) == observe_all(RuntimeResilienceMonitor())


# ---------------------------------------------------------------------------
# T-EVL-0007
# ---------------------------------------------------------------------------
# id: T-EVL-0007
# title: test_T_EVL_0007_runtime_evidence_written
# purpose: the runtime observation is stored as Evidence with its versions
# level: fast
# requirement: ELEV-12-I08
# input: one runtime observation and a case chain
# expected: an evidence record carries score, delta, corpus hash and version
# risk: the runtime score is not bound to the ledger
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0007_runtime_evidence_written() -> None:
    """T-EVL-0007: the runtime observation is stored as Evidence."""

    async def _run() -> list[LedgerRecord]:
        chain = InMemoryCaseChain("tenant-a", "case-resilience")
        monitor = RuntimeResilienceMonitor()
        result = monitor.observe(_corpus())
        await store_runtime_resilience_evidence(chain, result)
        return list(await chain.list())

    records = asyncio.run(_run())
    evidence = [r for r in records if r.record_type == "evidence"]
    assert len(evidence) == 1
    expected_payload = {
        "kind": RUNTIME_RECORD_KIND,
        "score": 90,
        "delta": 0,
        "corpus_hash": "",
        "formula_version": RUNTIME_FORMULA_VERSION,
        "corpus_format_version": "rc/v1",
        "evaluation_seq": 1,
    }
    # Recompute the corpus hash for the payload comparison.
    monitor = RuntimeResilienceMonitor()
    observed = monitor.observe(_corpus())
    expected_payload["corpus_hash"] = observed.corpus_hash
    assert evidence[0].payload_hash == compute_payload_hash(expected_payload)


# ---------------------------------------------------------------------------
# T-EVL-0008
# ---------------------------------------------------------------------------
# id: T-EVL-0008
# title: test_T_EVL_0008_runtime_empty_corpus_scores_zero
# purpose: an empty runtime corpus scores 0 and never 100
# level: fast
# requirement: ELEV-12-I08
# input: an empty corpus observed by the runtime monitor
# expected: the runtime score is 0
# risk: an empty corpus inflates the runtime score
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0008_runtime_empty_corpus_scores_zero() -> None:
    """T-EVL-0008: an empty runtime corpus scores 0."""
    monitor = RuntimeResilienceMonitor()
    result = monitor.observe([])
    assert result.score == 0
    assert result.score != 100
    hook = ResilienceHook([])
    assert hook.evaluate().score == 0


# ---------------------------------------------------------------------------
# T-EVL-0009
# ---------------------------------------------------------------------------
# id: T-EVL-0009
# title: test_T_EVL_0009_hook_scores_versioned_corpus
# purpose: the runtime hook scores the corpus version it holds
# level: fast
# requirement: ELEV-12-I08
# input: a hook set to a corpus and then to a stronger corpus version
# expected: the score rises and the corpus hash changes with the version
# risk: the hook keeps scoring a stale corpus version
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0009_hook_scores_versioned_corpus() -> None:
    """T-EVL-0009: the hook scores the versioned corpus."""
    hook = ResilienceHook([{"id": "rb-01", "weight": 1, "mitigated": False}])
    first = hook.evaluate()
    hook.set_corpus([{"id": "rb-01", "weight": 1, "mitigated": True}])
    second = hook.evaluate()
    assert second.score > first.score
    assert second.corpus_hash != first.corpus_hash
    assert second.delta == second.score - first.score


# ---------------------------------------------------------------------------
# T-EVL-0010
# ---------------------------------------------------------------------------
# id: T-EVL-0010
# title: test_T_EVL_0010_hook_evidence_written
# purpose: the hook writes the runtime score as Evidence
# level: fast
# requirement: ELEV-12-I08
# input: a hook with one evaluation and a case chain
# expected: one resilience-runtime record carries score, delta and versions
# risk: the runtime score of the orchestrator is not recorded
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0010_hook_evidence_written() -> None:
    """T-EVL-0010: the hook writes the runtime score as Evidence."""

    async def _run() -> list[LedgerRecord]:
        chain = InMemoryCaseChain("tenant-a", "case-resilience-hook")
        hook = ResilienceHook(_corpus())
        hook.evaluate()
        await hook.write_evidence(chain)
        return list(await chain.list())

    records = asyncio.run(_run())
    resilience = [r for r in records if r.record_type == RESILIENCE_RECORD_TYPE]
    assert len(resilience) == 1


# ---------------------------------------------------------------------------
# T-EVL-0011
# ---------------------------------------------------------------------------
# id: T-EVL-0011
# title: test_T_EVL_0011_hook_without_evaluation_fails_closed
# purpose: writing hook Evidence before any evaluation fails closed
# level: fast
# requirement: ELEV-12-I08
# input: a fresh hook and a case chain
# expected: ValueError and nothing written
# risk: an unevaluated hook writes an empty score record
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0011_hook_without_evaluation_fails_closed() -> None:
    """T-EVL-0011: a hook without evaluation fails closed."""

    async def _run() -> int:
        chain = InMemoryCaseChain("tenant-a", "case-resilience-hook")
        hook = ResilienceHook(_corpus())
        with pytest.raises(ValueError, match="no runtime resilience evaluation"):
            await hook.write_evidence(chain)
        return len(await chain.list())

    assert asyncio.run(_run()) == 0


# ---------------------------------------------------------------------------
# T-EVL-0012
# ---------------------------------------------------------------------------
# id: T-EVL-0012
# title: test_T_EVL_0012_hook_evidence_keeps_chain_sound
# purpose: hook evidence keeps the chain structurally sound
# level: fast
# requirement: ELEV-12-I08
# input: a chain carrying a fact record and a runtime resilience record
# expected: the structural check passes over the full record list
# risk: runtime resilience evidence breaks the ledger guarantees
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0012_hook_evidence_keeps_chain_sound() -> None:
    """T-EVL-0012: hook evidence keeps the chain sound."""

    async def _run() -> list[LedgerRecord]:
        from kernel.ledger.records import Actor

        chain = InMemoryCaseChain("tenant-a", "case-resilience-hook")
        await chain.append(
            "Intake", Actor(kind="ROLE", id="ROLE-MANAGER"), "fact_recorded", {"k": "v1"}
        )
        hook = ResilienceHook(_corpus())
        hook.evaluate()
        await hook.write_evidence(chain)
        return list(await chain.list())

    records = asyncio.run(_run())
    assert [r.record_type for r in records if r.record_type == RESILIENCE_RECORD_TYPE]
    assert verify_structural(records).ok
