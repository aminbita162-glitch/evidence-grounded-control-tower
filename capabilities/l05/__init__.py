"""L05 — Cold-Chain Excursion Risk (P25-T01, P25-T02, P25-T03).

Report what recorded temperature readings show so far and how likely a further
excursion is on the remaining journey, with the basis of that statement.

Spec: Part 5 <<P5-L05>>; P25-T01, P25-T02, P25-T03.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

__all__ = [
    "CaseFacts",
    "ColdChainReport",
    "DataQualityFinding",
    "DriftResult",
    "Excursion",
    "ForwardRisk",
    "LegRisk",
    "QualityKind",
    "Reading",
    "Reason",
    "RiskState",
    "ToleranceState",
    "evaluate",
    "evaluate_from_facts",
]

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]

_GAP_LIMIT_MINUTES = 15
_STALE_LIMIT_MINUTES = 60
_MIN_LEGS = 100
_MIN_CALIBRATION_DRAWS = 500
_ALPHA = 0.10
_DRIFT_LEVEL = 0.01
_DRIFT_RECENT = 100

_UNIT_TO_CELSIUS: dict[str, float] = {
    "celsius": 1.0,
    "C": 1.0,
    "°C": 1.0,
    "fahrenheit": 5.0 / 9.0,
    "F": 5.0 / 9.0,
    "°F": 5.0 / 9.0,
}
_FAHRENHEIT_OFFSET = 32.0


class Reason(StrEnum):
    """L05 status codes (Part 5 §5.L05 T6)."""

    REPORT_PROVIDED = "L05.REPORT.PROVIDED"
    REPORT_QUALIFIED = "L05.REPORT.QUALIFIED"
    NEEDS_REVIEW_TOLERANCE_EXCEEDED = "L05.NEEDS_REVIEW.TOLERANCE_EXCEEDED"
    NEEDS_REVIEW_RISK_ELEVATED = "L05.NEEDS_REVIEW.RISK_ELEVATED"
    ABSTAIN_READINGS_MISSING = "L05.ABSTAIN.READINGS_MISSING"
    ABSTAIN_RANGE_UNKNOWN = "L05.ABSTAIN.RANGE_UNKNOWN"
    ABSTAIN_UNIT_UNSUPPORTED = "L05.ABSTAIN.UNIT_UNSUPPORTED"
    ABSTAIN_CALIBRATION_STALE = "L05.ABSTAIN.CALIBRATION_STALE"
    OBS_HISTORY_INSUFFICIENT = "L05.OBS.HISTORY_INSUFFICIENT"
    OBS_HISTORY_DRIFT = "L05.OBS.HISTORY_DRIFT"
    OBS_READINGS_STALE = "L05.OBS.READINGS_STALE"


class QualityKind(StrEnum):
    """Data-quality finding kinds."""

    GAP = "GAP"
    CALIBRATION_INVALID = "CALIBRATION_INVALID"
    UNCONVERTIBLE = "UNCONVERTIBLE"
    AFTER_STUFFING = "AFTER_STUFFING"
    IMPLAUSIBLE = "IMPLAUSIBLE"
    STALE = "STALE"


class ToleranceState(StrEnum):
    """Observed excursion tolerance state."""

    IN_RANGE = "IN_RANGE"
    EXCURSION_WITHIN_TOLERANCE = "EXCURSION_WITHIN_TOLERANCE"
    TOLERANCE_EXCEEDED = "TOLERANCE_EXCEEDED"


class RiskState(StrEnum):
    """Forward risk state."""

    NOT_ELEVATED = "NOT_ELEVATED"
    ELEVATED = "ELEVATED"
    INSUFFICIENT_HISTORY = "INSUFFICIENT_HISTORY"


class Reading(BaseModel):  # type: ignore[explicit-any]
    """One temperature reading from the TEMPERATURE_READINGS feed."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    container_id: str
    timestamp: str
    value: float
    unit: str
    sensor_id: str
    sensor_calibration_valid: bool = True


class LegClassEntry(BaseModel):  # type: ignore[explicit-any]
    """One leg class in the Cold-Chain History Pack."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    leg_class: str
    max_deviations: tuple[float, ...] = ()
    recent_max_deviations: tuple[float, ...] = ()


class CalibrationSet(BaseModel):  # type: ignore[explicit-any]
    """Calibration draws bound to the history pack version."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    history_pack_version: str
    draws: tuple[tuple[float, ...], ...] = ()


class PlannedTimeline(BaseModel):  # type: ignore[explicit-any]
    """Planned timeline with remaining legs."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    legs: tuple[dict[str, object], ...] = ()
    stuffing_time: str = ""


class CaseFacts(BaseModel):  # type: ignore[explicit-any]
    """Typed input for L05."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    tenant_id: Text
    case_id: Text
    readings: tuple[Reading, ...] = ()
    required_min: float = 0.0
    required_max: float = 0.0
    required_unit: str = "celsius"
    tolerance_minutes: int = 0
    tolerance_max_deviation: float = 0.0
    history_pack: tuple[LegClassEntry, ...] = ()
    calibration: CalibrationSet | None = None
    timeline: PlannedTimeline | None = None
    plausible_min: float = -100.0
    plausible_max: float = 100.0
    legs_remaining: bool = False
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"


class DataQualityFinding(BaseModel):  # type: ignore[explicit-any]
    """One data-quality finding."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    kind: QualityKind
    description: str


class Excursion(BaseModel):  # type: ignore[explicit-any]
    """One observed excursion period."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    start: str
    end: str
    duration_minutes: float
    max_deviation: float
    degree_minutes: float


class LegRisk(BaseModel):  # type: ignore[explicit-any]
    """Forward risk for one remaining leg."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    leg_class: str
    median: float
    scale: float
    q_hat: float
    interval_lower: float
    interval_upper: float
    risk_state: RiskState


class DriftResult(BaseModel):  # type: ignore[explicit-any]
    """Drift check result for one leg class."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    leg_class: str
    ks_statistic: float
    significant: bool


class ForwardRisk(BaseModel):  # type: ignore[explicit-any]
    """Forward risk summary."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    legs: tuple[LegRisk, ...] = ()
    journey_upper_bound: float = 0.0
    risk_state: RiskState = RiskState.NOT_ELEVATED
    drift_results: tuple[DriftResult, ...] = ()
    claim: str = ""
    claim_basis: str = ""


class ColdChainReport(BaseModel):  # type: ignore[explicit-any]
    """L05 output (Part 5 §5.L05 T5)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Reason
    readings_count: int = 0
    data_quality: tuple[DataQualityFinding, ...] = ()
    excursions: tuple[Excursion, ...] = ()
    tolerance_state: ToleranceState = ToleranceState.IN_RANGE
    cumulative_minutes: float = 0.0
    max_deviation: float = 0.0
    forward_risk: ForwardRisk | None = None
    unblock_requirements: tuple[dict[str, object], ...] = ()
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _to_celsius(value: float, unit: str) -> float | None:
    """Convert a temperature value to Celsius."""
    factor = _UNIT_TO_CELSIUS.get(unit)
    if factor is None:
        return None
    if factor == 1.0:
        return value
    return (value - _FAHRENHEIT_OFFSET) * factor


def _ks_statistic(a: Sequence[float], b: Sequence[float]) -> float:
    """Two-sample Kolmogorov–Smirnov statistic."""
    if not a or not b:
        return 0.0
    sa = sorted(a)
    sb = sorted(b)
    na = len(sa)
    nb = len(sb)
    all_values = sorted(set(sa) | set(sb))
    d_max = 0.0
    for v in all_values:
        ca = sum(1 for x in sa if x <= v) / na
        cb = sum(1 for x in sb if x <= v) / nb
        d_max = max(d_max, abs(ca - cb))
    return d_max


def _ks_critical(n1: int, n2: int, alpha: float) -> float:
    """Approximate critical value for the two-sample KS test."""
    c = {
        0.10: 1.22,
        0.05: 1.36,
        0.01: 1.63,
        0.005: 1.73,
    }.get(alpha, 1.36)
    return c * math.sqrt((n1 + n2) / (n1 * n2))


def _median(values: Sequence[float]) -> float:
    """Median of a non-empty sequence."""
    s = sorted(values)
    n = len(s)
    if n % 2 == 0:
        return (s[n // 2 - 1] + s[n // 2]) / 2.0
    return s[n // 2]


def _mad(values: Sequence[float], center: float) -> float:
    """Median absolute deviation around *center*."""
    devs = [abs(v - center) for v in values]
    return _median(devs)


def _scaled_mad(values: Sequence[float]) -> tuple[float, float]:
    """Return (median, floored scaled MAD) for non-empty values."""
    med = _median(values)
    raw_mad = _mad(values, med)
    scale = max(1.0, math.floor(raw_mad * 1.4826)) if raw_mad > 0 else 1.0
    return med, scale


def _quantile_threshold(scores: Sequence[float], alpha: float) -> float:
    """The ⌈(n+1)(1−α)⌉-th smallest score (conformal quantile)."""
    n = len(scores)
    if n == 0:
        return 0.0
    k = math.ceil((n + 1) * (1 - alpha))
    if k > n:
        k = n
    s = sorted(scores)
    return s[k - 1]


def _nonconformity(observed: float, median: float, scale: float) -> float:
    """Nonconformity score for one historical leg."""
    if scale == 0:
        return 0.0
    return abs(observed - median) / scale


def _parse_ts(ts: str) -> datetime:
    """Parse a timestamp string to a timezone-aware datetime."""
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"
    dt = datetime.fromisoformat(ts)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt


# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class _Normalized:
    timestamp: datetime
    value_celsius: float
    sensor_id: str
    zone: str
    excluded: QualityKind | None = None


def _normalize_readings(
    readings: Iterable[Reading],
    required_unit: str,
    plausible_min: float,
    plausible_max: float,
    stuffing_time: str,
) -> tuple[list[_Normalized], list[DataQualityFinding]]:
    """Normalize, de-duplicate, sort and flag quality issues."""
    findings: list[DataQualityFinding] = []
    stuff_dt: datetime | None = None
    if stuffing_time:
        stuff_dt = _parse_ts(stuffing_time)
    seen: set[tuple[str, datetime]] = set()
    normalized: list[_Normalized] = []
    for r in readings:
        ts = _parse_ts(r.timestamp)
        celsius = _to_celsius(r.value, r.unit)
        if celsius is None:
            findings.append(
                DataQualityFinding(
                    kind=QualityKind.UNCONVERTIBLE,
                    description=f"unit {r.unit} for sensor {r.sensor_id} at {r.timestamp}",
                )
            )
            continue
        if not r.sensor_calibration_valid:
            findings.append(
                DataQualityFinding(
                    kind=QualityKind.CALIBRATION_INVALID,
                    description=f"sensor {r.sensor_id} at {r.timestamp}",
                )
            )
            continue
        if celsius < plausible_min or celsius > plausible_max:
            findings.append(
                DataQualityFinding(
                    kind=QualityKind.IMPLAUSIBLE,
                    description=f"value {celsius:.2f}°C for sensor {r.sensor_id} at {r.timestamp}",
                )
            )
            continue
        if stuff_dt is not None and ts > stuff_dt:
            findings.append(
                DataQualityFinding(
                    kind=QualityKind.AFTER_STUFFING,
                    description=f"reading at {r.timestamp} after stuffing time {stuffing_time}",
                )
            )
            continue
        key = (r.sensor_id, ts)
        if key in seen:
            continue
        seen.add(key)
        normalized.append(
            _Normalized(
                timestamp=ts,
                value_celsius=celsius,
                sensor_id=r.sensor_id,
                zone=r.timestamp,
            )
        )
    normalized.sort(key=lambda n: n.timestamp)
    # Detect gaps
    for i in range(1, len(normalized)):
        gap = (normalized[i].timestamp - normalized[i - 1].timestamp).total_seconds() / 60.0
        if gap > _GAP_LIMIT_MINUTES:
            findings.append(
                DataQualityFinding(
                    kind=QualityKind.GAP,
                    description=(
                        f"gap of {gap:.1f} minutes between"
                        f" {normalized[i - 1].zone} and {normalized[i].zone}"
                    ),
                )
            )
    return normalized, findings


# ---------------------------------------------------------------------------
# Observed excursions
# ---------------------------------------------------------------------------


def _observed_excursions(
    normalized: list[_Normalized],
    required_min: float,
    required_max: float,
    gap_limit: float,
) -> list[Excursion]:
    """Find excursion periods by linear interpolation inside gaps below the limit."""
    if not normalized:
        return []
    excursions: list[Excursion] = []
    in_excursion = False
    start_idx = 0
    for i, n in enumerate(normalized):
        outside = n.value_celsius < required_min or n.value_celsius > required_max
        if outside and not in_excursion:
            in_excursion = True
            start_idx = i
        elif not outside and in_excursion:
            in_excursion = False
            exc = _make_excursion(normalized, start_idx, i, required_min, required_max, gap_limit)
            if exc is not None:
                excursions.append(exc)
    if in_excursion:
        exc = _make_excursion(
            normalized, start_idx, len(normalized) - 1, required_min, required_max, gap_limit
        )
        if exc is not None:
            excursions.append(exc)
    return excursions


def _make_excursion(
    normalized: list[_Normalized],
    start_idx: int,
    end_idx: int,
    required_min: float,
    required_max: float,
    gap_limit: float,
) -> Excursion | None:
    """Build one excursion from start to end index."""
    if end_idx <= start_idx:
        return None
    start_ts = normalized[start_idx].timestamp
    end_ts = normalized[end_idx].timestamp
    duration = (end_ts - start_ts).total_seconds() / 60.0
    max_dev = 0.0
    degree_minutes = 0.0
    for j in range(start_idx, end_idx + 1):
        v = normalized[j].value_celsius
        dev = 0.0
        if v < required_min:
            dev = required_min - v
        elif v > required_max:
            dev = v - required_max
        if dev > max_dev:
            max_dev = dev
        # Degree-minutes: linear approximation
        if j < end_idx:
            segment_minutes = (
                normalized[j + 1].timestamp - normalized[j].timestamp
            ).total_seconds() / 60.0
            if segment_minutes <= gap_limit:
                degree_minutes += dev * segment_minutes
    return Excursion(
        start=start_ts.isoformat(),
        end=end_ts.isoformat(),
        duration_minutes=duration,
        max_deviation=max_dev,
        degree_minutes=degree_minutes,
    )


# ---------------------------------------------------------------------------
# Forward risk
# ---------------------------------------------------------------------------


def _forward_risk(
    history_pack: Sequence[LegClassEntry],
    calibration: CalibrationSet | None,
    current_max_deviation: float,
    tolerance_max_deviation: float,
    legs_remaining: list[str],
) -> ForwardRisk:
    """Compute forward risk per remaining leg class."""
    leg_risks: list[LegRisk] = []
    drift_results: list[DriftResult] = []
    journey_upper = current_max_deviation
    risk_state = RiskState.NOT_ELEVATED

    for leg_class in legs_remaining:
        entry = None
        for e in history_pack:
            if e.leg_class == leg_class:
                entry = e
                break
        if entry is None or len(entry.max_deviations) < _MIN_LEGS:
            leg_risks.append(
                LegRisk(
                    leg_class=leg_class,
                    median=0.0,
                    scale=1.0,
                    q_hat=0.0,
                    interval_lower=0.0,
                    interval_upper=0.0,
                    risk_state=RiskState.INSUFFICIENT_HISTORY,
                )
            )
            continue

        med, scale = _scaled_mad(entry.max_deviations)

        if calibration is None or not calibration.draws:
            leg_risks.append(
                LegRisk(
                    leg_class=leg_class,
                    median=med,
                    scale=scale,
                    q_hat=0.0,
                    interval_lower=0.0,
                    interval_upper=med,
                    risk_state=RiskState.NOT_ELEVATED,
                )
            )
            continue

        # Compute nonconformity scores from calibration draws
        all_scores: list[float] = []
        for draw in calibration.draws:
            for dev in draw:
                all_scores.append(_nonconformity(dev, med, scale))

        if len(all_scores) < _MIN_CALIBRATION_DRAWS:
            leg_risks.append(
                LegRisk(
                    leg_class=leg_class,
                    median=med,
                    scale=scale,
                    q_hat=0.0,
                    interval_lower=0.0,
                    interval_upper=med,
                    risk_state=RiskState.INSUFFICIENT_HISTORY,
                )
            )
            continue

        q_hat = _quantile_threshold(all_scores, _ALPHA)
        lower = med - q_hat * scale
        upper = med + q_hat * scale

        # Drift check
        recent = list(entry.recent_max_deviations[:_DRIFT_RECENT])
        calib_scores = [_nonconformity(dev, med, scale) for dev in entry.max_deviations]
        ks_stat = _ks_statistic(
            [_nonconformity(d, med, scale) for d in recent],
            calib_scores,
        )
        critical = _ks_critical(len(recent), len(entry.max_deviations), _DRIFT_LEVEL)
        is_drift = ks_stat > critical

        drift_results.append(
            DriftResult(
                leg_class=leg_class,
                ks_statistic=ks_stat,
                significant=is_drift,
            )
        )

        if is_drift:
            leg_risks.append(
                LegRisk(
                    leg_class=leg_class,
                    median=med,
                    scale=scale,
                    q_hat=q_hat,
                    interval_lower=0.0,
                    interval_upper=0.0,
                    risk_state=RiskState.INSUFFICIENT_HISTORY,
                )
            )
            continue

        leg_upper = max(upper, current_max_deviation)
        if leg_upper > journey_upper:
            journey_upper = leg_upper

        leg_risks.append(
            LegRisk(
                leg_class=leg_class,
                median=med,
                scale=scale,
                q_hat=q_hat,
                interval_lower=lower,
                interval_upper=upper,
                risk_state=RiskState.NOT_ELEVATED,
            )
        )

    if journey_upper > tolerance_max_deviation:
        risk_state = RiskState.ELEVATED

    claim = (
        "On the SYNTHETIC calibration distribution, and assuming exchangeability, "
        "the maximum deviation of a leg g*********** the history process lies inside "
        "its interval with probability at least 90 percent (marginal). "
        "This statement does not apply to real transport conditions and is not a "
        "statement about the condition of the goods."
    )

    return ForwardRisk(
        legs=tuple(leg_risks),
        journey_upper_bound=journey_upper,
        risk_state=risk_state,
        drift_results=tuple(drift_results),
        claim=claim,
        claim_basis="SYNTHETIC calibration, exchangeability assumption, α=0.10",
    )


# ---------------------------------------------------------------------------
# Main evaluate
# ---------------------------------------------------------------------------


def evaluate(
    readings: Sequence[Reading],
    *,
    required_min: float,
    required_max: float,
    required_unit: str,
    tolerance_minutes: int,
    tolerance_max_deviation: float,
    history_pack: Sequence[LegClassEntry] = (),
    calibration: CalibrationSet | None = None,
    timeline: PlannedTimeline | None = None,
    plausible_min: float = -100.0,
    plausible_max: float = 100.0,
    legs_remaining: bool = False,
    evaluation_time: str = "",
    synthetic: bool = False,
    label: str = "DERIVED",
) -> ColdChainReport:
    """Evaluate cold-chain excursion risk from temperature readings."""
    if not readings:
        return ColdChainReport(
            status=Reason.ABSTAIN_READINGS_MISSING,
            synthetic=synthetic,
            evaluation_time=evaluation_time,
            label=label,
        )

    stuffing_time = timeline.stuffing_time if timeline else ""
    normalized, quality = _normalize_readings(
        readings, required_unit, plausible_min, plausible_max, stuffing_time
    )

    if not normalized:
        return ColdChainReport(
            status=Reason.ABSTAIN_UNIT_UNSUPPORTED,
            data_quality=tuple(quality),
            synthetic=synthetic,
            evaluation_time=evaluation_time,
            label=label,
        )

    # Check staleness
    has_stale = False
    if legs_remaining and evaluation_time:
        eval_dt = _parse_ts(evaluation_time)
        last_ts = normalized[-1].timestamp
        age = (eval_dt - last_ts).total_seconds() / 60.0
        if age > _STALE_LIMIT_MINUTES:
            quality = list(quality) + [
                DataQualityFinding(
                    kind=QualityKind.STALE,
                    description=f"last reading {age:.0f} minutes old at {evaluation_time}",
                )
            ]
            has_stale = True

    # Observed excursions
    excursions = _observed_excursions(
        normalized, required_min, required_max, float(_GAP_LIMIT_MINUTES)
    )

    cumulative_minutes = sum(e.duration_minutes for e in excursions)
    max_dev = max((e.max_deviation for e in excursions), default=0.0)

    if cumulative_minutes <= 0 and max_dev <= 0:
        tolerance_state = ToleranceState.IN_RANGE
    elif cumulative_minutes <= tolerance_minutes and max_dev <= tolerance_max_deviation:
        tolerance_state = ToleranceState.EXCURSION_WITHIN_TOLERANCE
    else:
        tolerance_state = ToleranceState.TOLERANCE_EXCEEDED

    # Forward risk
    remaining_legs: list[str] = []
    if timeline and legs_remaining:
        for leg in timeline.legs:
            lc = leg.get("leg_class")
            if isinstance(lc, str):
                remaining_legs.append(lc)

    fwd = _forward_risk(history_pack, calibration, max_dev, tolerance_max_deviation, remaining_legs)

    # Determine status
    qualified = bool(quality) or has_stale
    if tolerance_state == ToleranceState.TOLERANCE_EXCEEDED:
        status = Reason.NEEDS_REVIEW_TOLERANCE_EXCEEDED
    elif fwd.risk_state == RiskState.ELEVATED:
        status = Reason.NEEDS_REVIEW_RISK_ELEVATED
    elif qualified:
        status = Reason.REPORT_QUALIFIED
    else:
        status = Reason.REPORT_PROVIDED

    return ColdChainReport(
        status=status,
        readings_count=len(normalized),
        data_quality=tuple(quality),
        excursions=tuple(excursions),
        tolerance_state=tolerance_state,
        cumulative_minutes=cumulative_minutes,
        max_deviation=max_dev,
        forward_risk=fwd,
        synthetic=synthetic,
        evaluation_time=evaluation_time,
        label=label,
    )


def evaluate_from_facts(facts: CaseFacts) -> ColdChainReport:
    """Evaluate from the typed CaseFacts input."""
    return evaluate(
        readings=facts.readings,
        required_min=facts.required_min,
        required_max=facts.required_max,
        required_unit=facts.required_unit,
        tolerance_minutes=facts.tolerance_minutes,
        tolerance_max_deviation=facts.tolerance_max_deviation,
        history_pack=facts.history_pack,
        calibration=facts.calibration,
        timeline=facts.timeline,
        plausible_min=facts.plausible_min,
        plausible_max=facts.plausible_max,
        legs_remaining=facts.legs_remaining,
        evaluation_time=facts.evaluation_time,
        synthetic=facts.synthetic,
        label=facts.label,
    )
