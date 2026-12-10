"""Conformal abstention (A3).

Split-conformal prediction over SYNTHETIC exchangeable calibration
data: the quantile of the calibration scores at miscoverage
``alpha`` bounds the prediction set.  A singleton set accepts its
label; a larger set escalates with the candidates; an empty set (or a
monitor breach) abstains.  Every risk certificate records the exact
mandatory coverage sentence; no real-world coverage claim is made.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping, Sequence

from kernel.assurance.proof import PROOF_STAGE
from kernel.ledger.chain import CaseChain
from kernel.ledger.records import Actor

__all__ = [
    "RISK_CERTIFICATE_RECORD_TYPE",
    "COVERAGE_STATEMENT",
    "conformal_set",
    "classify",
    "risk_payload",
    "record_risk_certificate",
    "calibration_hash",
]

#: Ledger record type of a recorded risk certificate.
RISK_CERTIFICATE_RECORD_TYPE = "RISK_CERTIFICATE"
#: The mandatory coverage sentence (exact string, never altered).
COVERAGE_STATEMENT = "calibration_origin: SYNTHETIC — no real-world coverage claim"


def _quantile(calibration: Sequence[float], alpha: float) -> float:
    """The split-conformal quantile of *calibration* at level *alpha*.

    Finite-sample correction: the ``ceil((n + 1) * (1 - alpha))``
    smallest calibration score (the last one when the rank exceeds n).
    """
    if not calibration:
        return float("inf")
    ordered = sorted(calibration)
    n = len(ordered)
    rank = math.ceil((n + 1) * (1.0 - alpha))
    if rank < 1:
        rank = 1
    if rank > n:
        return ordered[-1]
    return ordered[rank - 1]


def conformal_set(
    scores: Sequence[float],
    calibration: Sequence[float],
    alpha: float,
) -> tuple[float, set[str]]:
    """Return the conformal quantile and the prediction set of labels.

    ``scores`` are the nonconformity scores of the candidate labels in
    a fixed candidate order; label ``i`` enters the prediction set
    exactly when its score does not exceed the quantile.  Ties keep
    every tied label (sets are built per label, never per rank).
    """
    quantile = _quantile(calibration, alpha)
    labels = {f"label-{index}" for index, score in enumerate(scores) if score <= quantile}
    return quantile, labels


def classify(
    scores: Sequence[float],
    calibration: Sequence[float],
    alpha: float,
    *,
    monitor_breach: bool = False,
) -> str:
    """Map the prediction set to the assurance action.

    Exactly one label → ``ACCEPT`` (the label); more than one →
    ``ESCALATE`` (the candidates); none, or a monitor breach →
    ``ABSTAIN``.
    """
    if monitor_breach:
        return "ABSTAIN"
    _quantile, labels = conformal_set(scores, calibration, alpha)
    if len(labels) == 1:
        return "ACCEPT"
    if len(labels) > 1:
        return "ESCALATE"
    return "ABSTAIN"


def calibration_hash(calibration: Sequence[float]) -> str:
    """SHA-256 hex digest of the canonical calibration score list."""
    canonical = json.dumps([float(s) for s in sorted(calibration)], separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def risk_payload(
    alpha: float,
    quantile: float,
    calibration: Sequence[float],
    labels: set[str],
    action: str,
) -> dict[str, object]:
    """Serialize a risk certificate payload (mandatory sentence included)."""
    return {
        "alpha": alpha,
        "quantile": quantile,
        "calibration_set_hash": calibration_hash(calibration),
        "coverage_statement": COVERAGE_STATEMENT,
        "prediction_set": sorted(labels),
        "action": action,
    }


async def record_risk_certificate(
    chain: CaseChain,
    alpha: float,
    quantile: float,
    calibration: Sequence[float],
    labels: set[str],
    action: str,
) -> None:
    """Record a ``RISK_CERTIFICATE`` on the existing ledger append path."""
    await chain.append(
        stage=PROOF_STAGE,
        actor=Actor(kind="SYSTEM", id="ASSURANCE"),
        record_type=RISK_CERTIFICATE_RECORD_TYPE,
        payload=risk_payload(alpha, quantile, calibration, labels, action),
    )


def payload_has_mandatory_sentence(payload: Mapping[str, object]) -> bool:
    """True when *payload* carries the exact mandatory coverage sentence."""
    return payload.get("coverage_statement") == COVERAGE_STATEMENT
