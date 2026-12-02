"""Calibrated confidence report for probabilistic outputs (K16, Part 5 §5.K16).

K16 collects every probabilistic output of a case, shows its exact coverage
claim, its basis, and how the capability has behaved in monitoring, so that
nobody reads a calibrated set as more than it is.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from enum import StrEnum

__all__ = [
    "ALPHA",
    "Z_95",
    "COVERAGE_CLAIM",
    "BANNER",
    "Reason",
    "ProbabilisticOutput",
    "MonitoringRecord",
    "DriftState",
    "ClaimEntry",
    "MonitoringStat",
    "ConfidenceReport",
    "wilson_interval",
    "evaluate",
]

Z_95 = 1.959963984540054
ALPHA = 0.10

COVERAGE_CLAIM = (
    "Observed coverage is a frequency over the listed events. It is not a "
    "guarantee and does not apply to cases unlike those events. The joint "
    "lower bound holds only under the assumptions of the individual claims, "
    "on the SYNTHETIC distribution."
)
BANNER = "advisory coverage report, not a guarantee"


class Reason(StrEnum):
    PROVIDED = "K16.REPORT.PROVIDED"
    PARTIAL = "K16.REPORT.PARTIAL"
    DRIFT = "K16.NEEDS_REVIEW.COVERAGE_DRIFT"
    NO_OUTPUT = "K16.ABSTAIN.NO_PROBABILISTIC_OUTPUT"
    CALIBRATION_MISSING = "K16.ABSTAIN.CALIBRATION_MISSING"
    UPSTREAM = "K16.ABSTAIN.UPSTREAM"


class DriftState(StrEnum):
    DRIFT = "DRIFT"
    WATCH = "WATCH"
    OK = "OK"
    NOT_MEASURABLE = "NOT_MEASURABLE"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"


@dataclass(frozen=True, slots=True)
class ProbabilisticOutput:
    capability: str
    alpha: float
    set_size: int | None
    interval_width: float | None
    calibration_artifact_id: str
    calibration_artifact_hash: str
    pack_version: str
    claim_text: str
    abstained: bool = False
    calibration_count: int = 0
    diagnostics: dict[str, object] | None = None
    basis_label: str = "SYNTHETIC"


@dataclass(frozen=True, slots=True)
class MonitoringRecord:
    capability: str
    artifact_id: str
    n: int
    k: int
    label: str


@dataclass(frozen=True, slots=True)
class MonitoringStat:
    artifact_id: str
    n: int
    k: int
    p_hat: float
    lower: float
    upper: float
    state: DriftState
    label: str


@dataclass(frozen=True, slots=True)
class ClaimEntry:
    capability: str
    alpha: float
    set_size: int | None
    interval_width: float | None
    abstained: bool
    calibration_count: int
    claim_text: str
    basis_label: str
    stale: bool = False


@dataclass(frozen=True, slots=True)
class ConfidenceReport:
    outcome: str
    reasons: tuple[Reason, ...]
    claims: tuple[ClaimEntry, ...]
    monitoring: tuple[MonitoringStat, ...]
    joint_lower_bound: float | None
    abstention_share: float
    avg_set_size: float
    stale_calibrations: tuple[str, ...]
    coverage_claim: str
    synthetic: bool = False

    def view(self, role: str) -> dict[str, object]:
        return {
            "banner": BANNER,
            "outcome": self.outcome,
            "reason_codes": tuple(r.value for r in self.reasons),
            "claims": [asdict(c) for c in self.claims],
            "monitoring": [asdict(m) for m in self.monitoring],
            "joint_lower_bound": self.joint_lower_bound,
            "abstention_share": self.abstention_share,
            "avg_set_size": self.avg_set_size,
            "stale_calibrations": list(self.stale_calibrations),
            "coverage_claim": self.coverage_claim,
            "label": "SYNTHETIC" if self.synthetic else None,
        }


def wilson_interval(k: int, n: int, z: float = Z_95) -> tuple[float, float, float]:
    """Compute the Wilson 95% interval for k successes in n trials.

    Returns (p_hat, lower, upper) in fixed-point decimal arithmetic.
    """
    if n <= 0:
        return 0.0, 0.0, 0.0
    p_hat = k / n
    if n == 0:
        return 0.0, 0.0, 0.0
    denom = 1 + z * z / n
    center = (p_hat + z * z / (2 * n)) / denom
    margin = z * math.sqrt(p_hat * (1 - p_hat) / n + z * z / (4 * n * n)) / denom
    lower = max(0.0, center - margin)
    upper = min(1.0, center + margin)
    return p_hat, lower, upper


def _drift_state(p_hat: float, lower: float, upper: float, n: int, alpha: float) -> DriftState:
    """Determine drift state from monitoring statistics."""
    if n < 30:
        return DriftState.INSUFFICIENT_DATA
    target = 1 - alpha
    if upper < target:
        return DriftState.DRIFT
    if p_hat < target:
        return DriftState.WATCH
    return DriftState.OK


def evaluate(
    outputs: Sequence[ProbabilisticOutput] | None,
    *,
    monitoring: Sequence[MonitoringRecord] | None = None,
    data_origin: str = "SYNTHETIC",
) -> ConfidenceReport:
    """Evaluate calibrated confidence report for a case's probabilistic outputs."""
    if outputs is None or not outputs:
        return ConfidenceReport(
            "ABSTAINED",
            (Reason.NO_OUTPUT,),
            (),
            (),
            None,
            0.0,
            0.0,
            (),
            COVERAGE_CLAIM,
            data_origin == "SYNTHETIC",
        )

    # Build claim table
    claims: list[ClaimEntry] = []
    stale: list[str] = []
    for out in outputs:
        is_stale: bool = (
            bool(out.calibration_artifact_id)
            and bool(out.pack_version)
            and not bool(out.calibration_artifact_hash)
        )
        if is_stale:
            stale.append(out.capability)
        claims.append(
            ClaimEntry(
                out.capability,
                out.alpha,
                out.set_size,
                out.interval_width,
                out.abstained,
                out.calibration_count,
                out.claim_text,
                out.basis_label,
                is_stale,
            )
        )

    # Build monitoring stats
    mon_stats: list[MonitoringStat] = []
    if monitoring:
        for mon in monitoring:
            p_hat, lower, upper = wilson_interval(mon.k, mon.n)
            state = _drift_state(p_hat, lower, upper, mon.n, ALPHA)
            mon_stats.append(
                MonitoringStat(
                    mon.artifact_id,
                    mon.n,
                    mon.k,
                    p_hat,
                    lower,
                    upper,
                    state,
                    mon.label,
                )
            )

    # Joint lower bound (union bound)
    total_alpha = sum(o.alpha for o in outputs)
    joint = 1.0 - total_alpha if outputs else None

    # Usefulness figures
    abstention_share = sum(1 for o in outputs if o.abstained) / len(outputs) if outputs else 0.0
    set_sizes = [o.set_size for o in outputs if o.set_size is not None]
    avg_set = sum(set_sizes) / len(set_sizes) if set_sizes else 0.0

    # Determine outcome
    has_drift = any(s.state == DriftState.DRIFT for s in mon_stats)
    has_partial = (
        any(s.state in (DriftState.NOT_MEASURABLE, DriftState.INSUFFICIENT_DATA) for s in mon_stats)
        or stale
    )

    if has_drift:
        outcome = "NEEDS_REVIEW"
        reasons: tuple[Reason, ...] = (Reason.DRIFT,)
    elif has_partial:
        outcome = "PROVIDED"
        reasons = (Reason.PARTIAL,)
    else:
        outcome = "PROVIDED"
        reasons = (Reason.PROVIDED,)

    return ConfidenceReport(
        outcome,
        reasons,
        tuple(claims),
        tuple(mon_stats),
        joint,
        abstention_share,
        avg_set,
        tuple(stale),
        COVERAGE_CLAIM,
        data_origin == "SYNTHETIC",
    )
