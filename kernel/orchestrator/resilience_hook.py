"""Runtime resilience scoring hook (ELEV-12 Item 8).

A :class:`ResilienceHook` keeps a continuous quantitative resilience
score over a versioned corpus while the orchestrator runs.  Each
evaluation applies the same weight-share formula as the evaluation
suite, tracks the score delta against the previous evaluation and
writes the score, delta, corpus hash and formula version to the case
chain as Evidence.  An empty corpus scores 0, never 100.  The hook is
passive: the production path stays unchanged while no hook is attached.

Spec: ELEV-12 Item 8; Part 3 §3.5, §3.9.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from kernel.canonical import canonical_bytes

if TYPE_CHECKING:
    from kernel.ledger.chain import CaseChain
    from kernel.ledger.records import LedgerRecord

__all__ = [
    "RUNTIME_FORMULA_VERSION",
    "RESILIENCE_RECORD_TYPE",
    "RuntimeResilienceScore",
    "ResilienceHook",
]

#: Version of the runtime scoring formula.
RUNTIME_FORMULA_VERSION = "ri/rt/v1"

#: Record type of a runtime resilience evidence record.
RESILIENCE_RECORD_TYPE = "resilience-runtime"

#: Stage label of the runtime resilience record.
_RESILIENCE_STAGE = "Resilience"


@dataclass(frozen=True)
class RuntimeResilienceScore:
    """One continuous runtime evaluation of the resilience corpus.

    Attributes:
        score: The integer score in the range 0 to 100.
        delta: The score change against the previous evaluation
            (0 for the first evaluation).
        corpus_hash: SHA-256 over the canonical corpus bytes.
        formula_version: The runtime scoring formula version.
        evaluation_seq: The 1-based position of this evaluation.
    """

    score: int
    delta: int
    corpus_hash: str
    formula_version: str
    evaluation_seq: int


def _corpus_hash(corpus: Sequence[Mapping[str, object]]) -> str:
    """Hash the canonical bytes of the corpus entries."""
    entries = [
        {
            "id": entry["id"],
            "weight": entry["weight"],
            "mitigated": entry["mitigated"],
        }
        for entry in corpus
    ]
    return hashlib.sha256(canonical_bytes(entries)).hexdigest()


class ResilienceHook:
    """Continuous runtime resilience scoring over a versioned corpus.

    The hook evaluates the corpus it was constructed with; the corpus
    may be replaced between evaluations so a runtime component can
    score against the current corpus version.
    """

    def __init__(self, corpus: Sequence[Mapping[str, object]]) -> None:
        self._history: list[RuntimeResilienceScore] = []
        self._corpus: list[Mapping[str, object]] = list(corpus)

    def set_corpus(self, corpus: Sequence[Mapping[str, object]]) -> None:
        """Set the corpus version the next evaluation scores against.

        Args:
            corpus: Scenario entries, each with a string ``id``, a
                positive integer ``weight`` and a boolean ``mitigated``
                flag.
        """
        self._corpus = list(corpus)

    @property
    def history(self) -> list[RuntimeResilienceScore]:
        """The evaluation series, oldest to newest."""
        return list(self._history)

    @property
    def last(self) -> RuntimeResilienceScore | None:
        """The most recent evaluation, or None before the first one."""
        return self._history[-1] if self._history else None

    def evaluate(self) -> RuntimeResilienceScore:
        """Evaluate the current corpus once and record the delta.

        The score is the weight share of mitigated entries; an empty
        corpus scores 0, never 100.

        Returns:
            The :class:`RuntimeResilienceScore` of this evaluation.

        Raises:
            ValueError: When a corpus entry lacks the required keys,
                the weight is not a positive integer or the mitigated
                flag is not a boolean.
        """
        corpus = self._corpus
        for position, entry in enumerate(corpus):
            for key in ("id", "weight", "mitigated"):
                if key not in entry:
                    raise ValueError(f"corpus entry {position} lacks key: {key}")
            weight = entry["weight"]
            if (
                not isinstance(entry["id"], str)
                or not isinstance(weight, int)
                or isinstance(weight, bool)
                or weight <= 0
            ):
                raise ValueError(f"corpus entry {position} is invalid")
            if not isinstance(entry["mitigated"], bool):
                raise ValueError(f"corpus entry {position} mitigated is not a boolean")
        weights: list[int] = []
        mitigated: list[int] = []
        for entry in corpus:
            weight = entry["weight"]
            if isinstance(weight, int):
                weights.append(weight)
                if entry["mitigated"]:
                    mitigated.append(weight)
        total_weight = sum(weights)
        score = 0 if total_weight == 0 else round(100 * sum(mitigated) / total_weight)
        if not 0 <= score <= 100:
            raise ValueError(f"score out of range: {score}")
        previous = self.last
        delta = 0 if previous is None else score - previous.score
        result = RuntimeResilienceScore(
            score=score,
            delta=delta,
            corpus_hash=_corpus_hash(corpus),
            formula_version=RUNTIME_FORMULA_VERSION,
            evaluation_seq=len(self._history) + 1,
        )
        self._history.append(result)
        return result

    async def write_evidence(self, chain: CaseChain) -> LedgerRecord:
        """Write the most recent evaluation to *chain* as Evidence.

        Args:
            chain: The case chain the evidence is written to.

        Returns:
            The appended evidence record.

        Raises:
            ValueError: When no evaluation has happened yet.
        """
        from kernel.ledger.records import Actor  # noqa: PLC0415 - cycle-safe

        last = self.last
        if last is None:
            raise ValueError("no runtime resilience evaluation to record")
        actor = Actor(kind="SYSTEM", id="SYSTEM-RESILIENCE")
        return await chain.append(
            stage=_RESILIENCE_STAGE,
            actor=actor,
            record_type=RESILIENCE_RECORD_TYPE,
            payload={
                "score": last.score,
                "delta": last.delta,
                "corpus_hash": last.corpus_hash,
                "formula_version": last.formula_version,
                "evaluation_seq": last.evaluation_seq,
            },
        )
