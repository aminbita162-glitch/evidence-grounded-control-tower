"""Evaluate trade-based money-laundering red-flag indicators (K21, Part 5 §5.K21).

K21 looks for recorded TBML indicators on VERIFIED facts, compares the
counterparty's case to their own history via robust z-scores, and sends
what is found to a human reviewer with the facts behind it.  A red flag is
a reason to look, not an accusation.
"""

from __future__ import annotations

import math
import statistics
import unicodedata
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from kernel.decision import FactEntry
from kernel.lib.conformal import ValidationClass, calibrate
from kernel.types.decision import DecisionValue

__all__ = [
    "ALPHA",
    "COVERAGE_CLAIM",
    "BANNER",
    "Reason",
    "Indicator",
    "IndicatorPack",
    "JurisdictionList",
    "CounterpartyHistory",
    "Calibration",
    "K21Inputs",
    "IndicatorResult",
    "RedFlagReport",
    "evaluate",
    "evaluate_indicators",
    "evaluate_profile",
    "robust_zscore",
    "calibrate_threshold",
    "protective_fold",
]

ALPHA = 0.10
MIN_HISTORY = 20
MIN_CALIBRATION_DRAWS = 500
SCALE_FLOOR = Decimal("0.05")

COVERAGE_CLAIM = (
    "On the SYNTHETIC calibration distribution, and assuming exchangeability "
    "between a counterparty's earlier cases and the new case, a case that "
    "follows the counterparty's usual pattern is flagged with probability at "
    "most 10 percent (marginal). This statement says nothing about the "
    "detection of money laundering and does not apply to real histories."
)
BANNER = "advisory red-flag review, not a finding of wrongdoing"

_LOOKALIKES = str.maketrans("аеорсхуікмнтвαεορτυχικ", "aeopcxyikmhtbaepotyxik")


def protective_fold(text: str) -> str:
    """Fold look-alike characters for protective counterparty identity matching."""
    from kernel.lib.text import comparison_form

    normalized = unicodedata.normalize("NFKD", comparison_form(text)).translate(_LOOKALIKES)
    return "".join(
        char
        for char in normalized
        if not unicodedata.category(char).startswith("M") and unicodedata.category(char) != "Cf"
    )


class Reason(StrEnum):
    OK = "K21.OK.NO_INDICATORS"
    HIGH = "K21.REVIEW.HIGH_INDICATOR"
    COMBINED = "K21.REVIEW.COMBINED_INDICATORS"
    PROFILE_WITH = "K21.REVIEW.PROFILE_WITH_INDICATOR"
    SINGLE = "K21.OBS.SINGLE_INDICATOR"
    PROFILE_ALONE = "K21.OBS.PROFILE_DEVIATION_ALONE"
    PROFILE_UNAVAILABLE = "K21.OBS.PROFILE_UNAVAILABLE"
    NOT_EVALUATED = "K21.OBS.INDICATOR_NOT_EVALUATED"
    PACK_UNAVAILABLE = "K21.ABSTAIN.PACK_UNAVAILABLE"
    LIST_UNAVAILABLE = "K21.ABSTAIN.LIST_UNAVAILABLE"
    LIST_STALE = "K21.ABSTAIN.LIST_STALE"
    CALIBRATION_STALE = "K21.ABSTAIN.CALIBRATION_STALE"
    FACT_NOT_VERIFIED = "K21.ABSTAIN.FACT_NOT_VERIFIED"
    UPSTREAM = "K21.ABSTAIN.UPSTREAM"
    LABEL_INSUFFICIENT = "K21.ABSTAIN.LABEL_INSUFFICIENT"
    UNVALIDATED = "K21.REVIEW.UNVALIDATED_CALIBRATION"


@dataclass(frozen=True, slots=True)
class IndicatorPack:
    version_hash: str
    label: str
    source_id: str
    starts: datetime
    ends: datetime
    generic_terms: tuple[str, ...]
    circuitous_factor: Decimal
    revision_count: int
    round_unit: Decimal
    freshness_limit_days: int


@dataclass(frozen=True, slots=True)
class JurisdictionList:
    version_hash: str
    label: str
    source_id: str
    publication_date: datetime
    high_risk: tuple[str, ...]
    freshness_limit_days: int


@dataclass(frozen=True, slots=True)
class CounterpartyHistory:
    tenant_id: str
    counterparty: str
    cases: tuple[dict[str, object], ...]


@dataclass(frozen=True, slots=True)
class Calibration:
    pack_hash: str
    artifact_id: str
    digest: str
    threshold: Decimal
    calibration_count: int
    source_id: str
    validation_class: ValidationClass = ValidationClass.CALIBRATED_SYNTHETIC


@dataclass(frozen=True, slots=True)
class Indicator:
    indicator_id: str
    weight: str
    evaluated: bool
    fact_ids: tuple[str, ...]
    detail: str


@dataclass(frozen=True, slots=True)
class IndicatorResult:
    indicators: tuple[Indicator, ...]
    not_evaluated: tuple[str, ...]
    coverage: dict[str, object]
    high_count: int
    medium_count: int
    low_count: int


@dataclass(frozen=True, slots=True)
class K21Inputs:
    facts: Sequence[FactEntry]
    evaluation_time: datetime
    origin: str


@dataclass(frozen=True, slots=True)
class RedFlagReport:
    outcome: DecisionValue
    reasons: tuple[Reason, ...]
    indicators: tuple[Indicator, ...]
    not_evaluated: tuple[str, ...]
    profile_available: bool
    profile_deviation: bool
    coverage: dict[str, object]
    calibration: Calibration | None = None
    synthetic: bool = False

    def view(self, role: str) -> dict[str, object]:
        show_details = role in {"reviewer", "administrator"}
        if show_details:
            return {
                "banner": BANNER,
                "outcome": self.outcome.name,
                "reason_codes": tuple(r.value for r in self.reasons),
                "indicators": [asdict(i) for i in self.indicators],
                "not_evaluated": list(self.not_evaluated),
                "profile_available": self.profile_available,
                "profile_deviation": self.profile_deviation,
                "coverage": self.coverage,
                "coverage_claim": COVERAGE_CLAIM if self.calibration else None,
                "calibration_basis": (
                    {
                        "artifact_id": self.calibration.artifact_id,
                        "hash": self.calibration.digest,
                        "validation_class": self.calibration.validation_class.value,
                    }
                    if self.calibration
                    else None
                ),
                "label": "SYNTHETIC" if self.synthetic else None,
            }
        return {
            "banner": BANNER,
            "outcome": self.outcome.name,
            "reason_codes": tuple(r.value for r in self.reasons),
            "indicators": [],
            "not_evaluated": [],
            "profile_available": False,
            "profile_deviation": False,
            "coverage": {},
            "coverage_claim": None,
            "calibration_basis": None,
            "label": "SYNTHETIC" if self.synthetic else None,
            "review_notice": "compliance review required",
        }


def _fact_value(facts: Sequence[FactEntry], key: str) -> str | None:
    for f in facts:
        if f.key == key and f.status == "VERIFIED":
            return f.value
    return None


def _fact_present(facts: Sequence[FactEntry], key: str) -> bool:
    return any(f.key == key for f in facts)


def _fact_label(facts: Sequence[FactEntry], key: str) -> str:
    for f in facts:
        if f.key == key:
            return f.label
    return ""


def _has_some_facts(facts: Sequence[FactEntry], keys: Sequence[str]) -> bool:
    """Check if any of the indicator\'s required keys are present in the case."""
    return any(_fact_present(facts, k) for k in keys)


def _all_verified(facts: Sequence[FactEntry], keys: Sequence[str]) -> bool:
    """Check if all required keys are present and VERIFIED."""
    return all(any(f.key == k and f.status == "VERIFIED" for f in facts) for k in keys)


# Required fact keys per indicator
_IND_KEYS: dict[str, tuple[str, ...]] = {
    "IND-01": ("k05.anomaly",),
    "IND-02": ("goods_description",),
    "IND-03": ("bank_country", "seller_country", "buyer_country"),
    "IND-04": ("payer", "buyer_name"),
    "IND-05": ("total_route_length", "direct_route_length"),
    "IND-06": ("seller_country",),
    "IND-07": ("revision_count",),
    "IND-08": ("payment_terms", "counterparty_prior_cases"),
    "IND-09": ("arrival_date", "shipped_on_board_date"),
    "IND-10": ("line_amount",),
}


def evaluate_indicators(
    facts: Sequence[FactEntry],
    pack: IndicatorPack,
    jurisdiction: JurisdictionList | None,
) -> IndicatorResult:
    """Evaluate each indicator on VERIFIED facts only."""
    indicators: list[Indicator] = []
    not_evaluated: list[str] = []
    high = medium = low = 0

    def val(key: str) -> str | None:
        return _fact_value(facts, key)

    # IND-01: value anomaly
    if _has_some_facts(facts, _IND_KEYS["IND-01"]):
        anomaly = val("k05.anomaly") == "true" or val("k05.declared_mismatch") == "true"
        indicators.append(Indicator("IND-01", "MEDIUM", True, ("k05.anomaly",), "value anomaly"))
        if anomaly:
            medium += 1
    # IND-02: generic goods description
    if _has_some_facts(facts, _IND_KEYS["IND-02"]):
        desc = val("goods_description")
        if desc is not None:
            is_generic = any(term.lower() in desc.lower() for term in pack.generic_terms)
            indicators.append(
                Indicator("IND-02", "MEDIUM", True, ("goods_description",), "generic description")
            )
            if is_generic:
                medium += 1
    # IND-03: bank country differs
    if _has_some_facts(facts, _IND_KEYS["IND-03"]):
        bank_c = val("bank_country")
        seller_c = val("seller_country")
        buyer_c = val("buyer_country")
        if bank_c and seller_c and buyer_c:
            differs = bank_c not in (seller_c, buyer_c)
            reason_fact = val("bank_country_diff_reason")
            indicators.append(
                Indicator("IND-03", "MEDIUM", True, ("bank_country",), "bank country differs")
            )
            if differs and not reason_fact:
                medium += 1
        else:
            not_evaluated.append("IND-03")
    # IND-04: third-party payer (protective mode)
    if _has_some_facts(facts, _IND_KEYS["IND-04"]):
        payer = val("payer")
        buyer = val("buyer_name")
        if payer is not None and buyer is not None:
            payer_folded = protective_fold(payer)
            buyer_folded = protective_fold(buyer)
            differs = payer_folded != buyer_folded
            relationship = val("payer_relationship")
            indicators.append(Indicator("IND-04", "HIGH", True, ("payer",), "third-party payer"))
            if differs and not relationship:
                high += 1
        else:
            not_evaluated.append("IND-04")
    # IND-05: circuitous route
    if _has_some_facts(facts, _IND_KEYS["IND-05"]):
        total_r = val("total_route_length")
        direct_r = val("direct_route_length")
        if total_r and direct_r:
            try:
                ratio = Decimal(total_r) / Decimal(direct_r)
                is_circuitous = ratio > pack.circuitous_factor
            except Exception:
                is_circuitous = False
            indicators.append(
                Indicator("IND-05", "MEDIUM", True, ("total_route_length",), "circuitous route")
            )
            if is_circuitous:
                medium += 1
        else:
            not_evaluated.append("IND-05")
    # IND-06: high-risk jurisdiction
    if _has_some_facts(facts, _IND_KEYS["IND-06"]):
        party_c = val("seller_country") or val("buyer_country") or val("bank_country")
        if jurisdiction and party_c:
            is_high = party_c in jurisdiction.high_risk
            indicators.append(
                Indicator("IND-06", "MEDIUM", True, ("seller_country",), "high-risk jurisdiction")
            )
            if is_high:
                medium += 1
        else:
            not_evaluated.append("IND-06")
    # IND-07: repeated amendment
    if _has_some_facts(facts, _IND_KEYS["IND-07"]):
        rev = val("revision_count")
        if rev:
            is_repeated = int(rev) >= pack.revision_count
            indicators.append(
                Indicator("IND-07", "MEDIUM", True, ("revision_count",), "repeated amendment")
            )
            if is_repeated:
                medium += 1
        else:
            not_evaluated.append("IND-07")
    # IND-08: atypical payment terms
    if _has_some_facts(facts, _IND_KEYS["IND-08"]):
        pt = val("payment_terms")
        pc = val("counterparty_prior_cases")
        if pt and pc:
            is_atypical = pt.lower() in ("full_advance", "advance") and int(pc) < MIN_HISTORY
            indicators.append(
                Indicator("IND-08", "MEDIUM", True, ("payment_terms",), "atypical payment terms")
            )
            if is_atypical:
                medium += 1
        else:
            not_evaluated.append("IND-08")
    # IND-09: impossible timing
    if _has_some_facts(facts, _IND_KEYS["IND-09"]):
        arr = val("arrival_date")
        ship = val("shipped_on_board_date")
        if arr and ship:
            impossible = arr < ship
            indicators.append(
                Indicator("IND-09", "HIGH", True, ("arrival_date",), "impossible timing")
            )
            if impossible:
                high += 1
        else:
            not_evaluated.append("IND-09")
    # IND-10: round amounts
    if _has_some_facts(facts, _IND_KEYS["IND-10"]):
        la = val("line_amount")
        if la:
            try:
                amount = Decimal(la)
                is_round = amount % pack.round_unit == 0
            except Exception:
                is_round = False
            indicators.append(Indicator("IND-10", "LOW", True, ("line_amount",), "round amounts"))
            if is_round:
                low += 1
        else:
            not_evaluated.append("IND-10")

    return IndicatorResult(
        tuple(indicators),
        tuple(not_evaluated),
        {
            "indicators_evaluated": len(indicators),
            "indicators_not_evaluated": len(not_evaluated),
            "high_count": high,
            "medium_count": medium,
            "low_count": low,
        },
        high,
        medium,
        low,
    )


def robust_zscore(values: Sequence[float], value: float, floor: float = 0.05) -> float:
    """Compute robust z-score using median and scaled MAD."""
    if len(values) < 2:
        return 0.0
    med = statistics.median(values)
    mad = statistics.median([abs(v - med) for v in values])
    scale = max(1.4826 * mad, floor)
    return abs(value - med) / scale


def evaluate_profile(
    case_features: dict[str, float],
    history: Sequence[dict[str, object]],
) -> tuple[bool, float]:
    """Check whether the case deviates from the counterparty\'s history."""
    if len(history) < MIN_HISTORY:
        return False, 0.0
    feature_names = (
        "unit_value_ratio",
        "route_circuity",
        "payment_term_category",
        "revision_count",
    )
    max_z = 0.0
    for name in feature_names:
        if name not in case_features:
            continue
        hist_values: list[float] = []
        for h in history:
            if name not in h:
                continue
            v = h[name]
            if isinstance(v, (int, float)):
                hist_values.append(float(v))
        if len(hist_values) < 2:
            continue
        z = robust_zscore(hist_values, case_features[name])
        if z > max_z:
            max_z = z
    return True, max_z


def calibrate_threshold(
    draws: Sequence[float],
    *,
    pack_hash: str,
    source_id: str,
    alpha: float = ALPHA,
) -> Calibration:
    """Build a conformal threshold from calibration nonconformity scores."""
    if len(draws) < MIN_CALIBRATION_DRAWS:
        raise ValueError("insufficient calibration draws")
    max_val = max(draws) if draws else 1.0
    if max_val <= 0:
        max_val = 1.0
    normalised = [min(d / max_val, 1.0) for d in draws]
    ordered = sorted(normalised)
    k = math.ceil((len(ordered) + 1) * (1 - alpha))
    threshold_val = ordered[min(k - 1, len(ordered) - 1)]
    artifact = calibrate(
        {"default": normalised},
        alpha=alpha,
        version=pack_hash,
        source_id=source_id,
    )
    return Calibration(
        pack_hash=pack_hash,
        artifact_id=artifact.artifact_id,
        digest=artifact.digest,
        threshold=Decimal(str(threshold_val)),
        calibration_count=len(ordered),
        source_id=source_id,
    )


def evaluate(
    facts: Sequence[FactEntry],
    *,
    at: datetime,
    pack: IndicatorPack | None,
    jurisdiction: JurisdictionList | None,
    calibration: Calibration | None,
    history: Sequence[dict[str, object]] | None,
    case_features: dict[str, float] | None,
    data_origin: str,
) -> RedFlagReport:
    """Evaluate TBML red-flag indicators and counterparty profile."""
    if not facts:
        return RedFlagReport(
            DecisionValue.ABSTAIN, (Reason.UPSTREAM,), (), (), False, False, {}, None, False
        )
    if pack is None:
        return RedFlagReport(
            DecisionValue.ABSTAIN,
            (Reason.PACK_UNAVAILABLE,),
            (),
            (),
            False,
            False,
            {"pack_available": False},
            None,
            data_origin == "SYNTHETIC",
        )
    if jurisdiction is None:
        return RedFlagReport(
            DecisionValue.ABSTAIN,
            (Reason.LIST_UNAVAILABLE,),
            (),
            (),
            False,
            False,
            {"list_available": False},
            None,
            data_origin == "SYNTHETIC",
        )
    age_days = (at - jurisdiction.publication_date).days
    if age_days > jurisdiction.freshness_limit_days:
        return RedFlagReport(
            DecisionValue.ABSTAIN,
            (Reason.LIST_STALE,),
            (),
            (),
            False,
            False,
            {"list_age_days": age_days, "limit": jurisdiction.freshness_limit_days},
            None,
            data_origin == "SYNTHETIC",
        )
    if calibration is None or calibration.pack_hash != pack.version_hash:
        return RedFlagReport(
            DecisionValue.ABSTAIN,
            (Reason.CALIBRATION_STALE,),
            (),
            (),
            False,
            False,
            {"calibration_bound": False},
            None,
            data_origin == "SYNTHETIC",
        )

    result = evaluate_indicators(facts, pack, jurisdiction)

    profile_available = False
    profile_deviation = False
    if history is not None and len(history) > 0 and case_features:
        profile_available, nonconformity = evaluate_profile(case_features, history)
        if profile_available and calibration is not None:
            threshold_val = float(calibration.threshold)
            if nonconformity > threshold_val:
                profile_deviation = True

    reasons: list[Reason] = []
    if result.high_count > 0:
        reasons.append(Reason.HIGH)
    elif result.medium_count >= 2:
        reasons.append(Reason.COMBINED)
    elif result.medium_count == 1:
        reasons.append(Reason.SINGLE)

    if profile_deviation and (
        result.high_count > 0 or result.medium_count >= 1 or result.low_count > 0
    ):
        reasons.append(Reason.PROFILE_WITH)
    elif profile_deviation:
        reasons.append(Reason.PROFILE_ALONE)

    has_escalate = any(
        r in (Reason.HIGH, Reason.COMBINED, Reason.PROFILE_WITH, Reason.UNVALIDATED)
        for r in reasons
    )
    if has_escalate:
        outcome = DecisionValue.ESCALATE
    else:
        labels = [_fact_label(facts, f.key) for f in facts] or ["SYNTHETIC"]
        eligible = all(
            lbl in ("OFFICIAL", "DERIVED", "SYNTHETIC", "SIMULATED_RULE", "") for lbl in labels
        )
        if (
            data_origin != "SYNTHETIC"
            and calibration
            and calibration.validation_class == ValidationClass.CALIBRATED_SYNTHETIC
        ):
            outcome = DecisionValue.ESCALATE
            if Reason.UNVALIDATED not in reasons:
                reasons.append(Reason.UNVALIDATED)
        elif eligible:
            outcome = DecisionValue.ALLOW
            if not reasons:
                if result.indicators:
                    reasons = [Reason.OK]
                elif result.not_evaluated:
                    reasons = [Reason.NOT_EVALUATED]
                else:
                    reasons = [Reason.OK]
            if (
                history is not None
                and len(history) > 0
                and not profile_available
                and Reason.PROFILE_UNAVAILABLE not in reasons
            ):
                reasons.append(Reason.PROFILE_UNAVAILABLE)
        else:
            outcome = DecisionValue.ABSTAIN
            reasons = [Reason.LABEL_INSUFFICIENT]

    return RedFlagReport(
        outcome,
        tuple(reasons),
        result.indicators,
        result.not_evaluated,
        profile_available,
        profile_deviation,
        result.coverage,
        calibration,
        data_origin == "SYNTHETIC",
    )
