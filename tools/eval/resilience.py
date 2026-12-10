"""Quantitative adversarial resilience index (P37-T03).

Computes a reproducible integer resilience score in the range 0 to 100
from a versioned red-team corpus.  The corpus is a list of scenario
entries, each carrying a weight and a mitigated flag; the score is the
weight share of mitigated entries, and the corpus hash is recorded with
the result so the score is tied to the exact corpus bytes.  The result
(score, corpus hash, formula version) is stored as an evidence ledger
record.  An empty corpus scores 0, not 100.

The runtime extension (ELEV-12 Item 8) adds continuous scoring:
:class:`RuntimeResilienceMonitor` observes the versioned corpus
repeatedly, tracks the score delta between observations and stores each
runtime score, delta, corpus hash and formula version as Evidence.

Spec: Part 3 §3.5; P37-T03; ELEV-12 Item 8.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from kernel.canonical import canonical_bytes
from kernel.ledger.chain import CaseChain
from kernel.ledger.records import Actor

__all__ = [
    "CORPUS_FORMAT_VERSION",
    "FORMULA_VERSION",
    "RUNTIME_FORMULA_VERSION",
    "RUNTIME_RECORD_KIND",
    "ResilienceResult",
    "RuntimeResilienceResult",
    "RuntimeResilienceMonitor",
    "compute_resilience_index",
    "store_resilience_evidence",
    "store_runtime_resilience_evidence",
]

#: Version of the corpus format this module reads.
CORPUS_FORMAT_VERSION = "rc/v1"

#: Version of the score formula.
FORMULA_VERSION = "ri/v1"

_EVAL_ACTOR = Actor(kind="SYSTEM", id="resilience-eval")


@dataclass(frozen=True)
class ResilienceResult:
    """The resilience index for one corpus.

    Attributes:
        score: The integer score in the range 0 to 100.
        corpus_hash: SHA-256 over the canonical corpus bytes.
        formula_version: The score formula version.
        corpus_format_version: The corpus format version.
    """

    score: int
    corpus_hash: str
    formula_version: str
    corpus_format_version: str


def _weight_of(entry: Mapping[str, object]) -> int:
    """Return the entry weight as an int (the entry was validated)."""
    weight = entry["weight"]
    if not isinstance(weight, int) or isinstance(weight, bool):
        raise ValueError("corpus weight is not an integer")
    return weight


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


def compute_resilience_index(corpus: Sequence[Mapping[str, object]]) -> ResilienceResult:
    """Compute the resilience index for a red-team corpus.

    Args:
        corpus: Scenario entries, each with a string ``id``, a positive
            integer ``weight`` and a boolean ``mitigated`` flag.

    Returns:
        A :class:`ResilienceResult` with the integer score (the weight
        share of mitigated entries, rounded), the corpus hash and the
        formula versions.  An empty corpus scores 0.

    Raises:
        ValueError: When an entry lacks the required keys, the weight
            is not a positive integer, the mitigated flag is not a
            boolean, or the computed score falls outside 0 to 100.
    """

    for position, entry in enumerate(corpus):
        for key in ("id", "weight", "mitigated"):
            if key not in entry:
                raise ValueError(f"corpus entry {position} lacks key: {key}")
        if not isinstance(entry["id"], str):
            raise ValueError(f"corpus entry {position} id is not a string")
        weight = entry["weight"]
        if not isinstance(weight, int) or isinstance(weight, bool) or weight <= 0:
            raise ValueError(f"corpus entry {position} weight is not a positive integer")
        if not isinstance(entry["mitigated"], bool):
            raise ValueError(f"corpus entry {position} mitigated is not a boolean")

    total_weight = 0
    for entry in corpus:
        total_weight += _weight_of(entry)
    if total_weight == 0:
        score = 0
    else:
        mitigated_weight = 0
        for entry in corpus:
            if entry["mitigated"]:
                mitigated_weight += _weight_of(entry)
        score = round(100 * mitigated_weight / total_weight)
    if not 0 <= score <= 100:
        raise ValueError(f"score out of range: {score}")
    return ResilienceResult(
        score=score,
        corpus_hash=_corpus_hash(corpus),
        formula_version=FORMULA_VERSION,
        corpus_format_version=CORPUS_FORMAT_VERSION,
    )


async def store_resilience_evidence(
    chain: CaseChain,
    result: ResilienceResult,
) -> None:
    """Store a resilience result as an evidence ledger record.

    Args:
        chain: The case chain that owns the evidence record.
        result: The result returned by :func:`compute_resilience_index`.
    """

    await chain.append(
        "Evaluation",
        _EVAL_ACTOR,
        "evidence",
        {
            "kind": "resilience_index",
            "score": result.score,
            "corpus_hash": result.corpus_hash,
            "formula_version": result.formula_version,
            "corpus_format_version": result.corpus_format_version,
        },
    )


# ---------------------------------------------------------------------------
# Runtime continuous scoring (ELEV-12 Item 8)
# ---------------------------------------------------------------------------

#: Version of the runtime score formula (continuous delta tracking).
RUNTIME_FORMULA_VERSION = "ri/rt/v1"

#: Evidence kind of a runtime resilience record.
RUNTIME_RECORD_KIND = "resilience_runtime"


@dataclass(frozen=True)
class RuntimeResilienceResult:
    """One continuous runtime observation of the resilience index.

    Attributes:
        score: The integer score in the range 0 to 100.
        delta: The score change against the previous observation
            (0 for the first observation).
        corpus_hash: SHA-256 over the canonical corpus bytes.
        formula_version: The runtime score formula version.
        corpus_format_version: The corpus format version.
        evaluation_seq: The 1-based position of the observation in the
            continuous series.
    """

    score: int
    delta: int
    corpus_hash: str
    formula_version: str
    corpus_format_version: str
    evaluation_seq: int


class RuntimeResilienceMonitor:
    """Continuous runtime scoring against a versioned corpus.

    Each :meth:`observe` call evaluates the corpus with the same
    weight-share formula as :func:`compute_resilience_index` and records
    the score delta against the previous observation.  The series is
    deterministic: the same corpus sequence produces the same series.
    An empty corpus scores 0, never 100.
    """

    def __init__(self) -> None:
        self._history: list[RuntimeResilienceResult] = []

    @property
    def history(self) -> list[RuntimeResilienceResult]:
        """The observed series, oldest to newest."""
        return list(self._history)

    @property
    def last(self) -> RuntimeResilienceResult | None:
        """The most recent observation, or None before the first one."""
        return self._history[-1] if self._history else None

    def observe(self, corpus: Sequence[Mapping[str, object]]) -> RuntimeResilienceResult:
        """Observe the versioned corpus once and record the delta.

        Args:
            corpus: Scenario entries in the :data:`CORPUS_FORMAT_VERSION`
                format.

        Returns:
            The :class:`RuntimeResilienceResult` of this observation.

        Raises:
            ValueError: When the corpus is invalid (the batch index
                validation applies).
        """
        current = compute_resilience_index(corpus)
        previous = self.last
        delta = 0 if previous is None else current.score - previous.score
        result = RuntimeResilienceResult(
            score=current.score,
            delta=delta,
            corpus_hash=current.corpus_hash,
            formula_version=RUNTIME_FORMULA_VERSION,
            corpus_format_version=CORPUS_FORMAT_VERSION,
            evaluation_seq=len(self._history) + 1,
        )
        self._history.append(result)
        return result


async def store_runtime_resilience_evidence(
    chain: CaseChain,
    result: RuntimeResilienceResult,
) -> None:
    """Store a runtime resilience observation as an evidence record.

    Args:
        chain: The case chain that owns the evidence record.
        result: The observation returned by
            :meth:`RuntimeResilienceMonitor.observe`.
    """

    await chain.append(
        "Evaluation",
        _EVAL_ACTOR,
        "evidence",
        {
            "kind": RUNTIME_RECORD_KIND,
            "score": result.score,
            "delta": result.delta,
            "corpus_hash": result.corpus_hash,
            "formula_version": result.formula_version,
            "corpus_format_version": result.corpus_format_version,
            "evaluation_seq": result.evaluation_seq,
        },
    )
