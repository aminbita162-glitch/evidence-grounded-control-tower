"""K22 — AEO Coach capability (P20-T05, P20-T06).

Show a tenant how its recorded operations measure against the registered
criteria of an AEO programme.  Reads and reports; never excludes cases, never
edits records, never raises a status on attestation alone beyond PARTIAL.

Spec: Part 5 §5.K22; P20-T05, P20-T06.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import StrEnum
from typing import cast

# ---------------------------------------------------------------------------
# Status codes (T6)
# ---------------------------------------------------------------------------


class ReportStatus(StrEnum):
    """K22 status codes as defined in T6."""

    PROVIDED = "K22.REPORT.PROVIDED"
    PARTIAL = "K22.REPORT.PARTIAL"
    NEEDS_REVIEW_LEDGER_INTEGRITY = "K22.NEEDS_REVIEW.LEDGER_INTEGRITY"
    ABSTAIN_CRITERIA_PACK_MISSING = "K22.ABSTAIN.CRITERIA_PACK_MISSING"
    ABSTAIN_PERIOD_EMPTY = "K22.ABSTAIN.PERIOD_EMPTY"
    ABSTAIN_RECONCILIATION_MISSING = "K22.ABSTAIN.RECONCILIATION_MISSING"


# ---------------------------------------------------------------------------
# Criterion status (T4c)
# ---------------------------------------------------------------------------


class CriterionStatus(StrEnum):
    """Criterion status (T4c)."""

    MET_BY_EVIDENCE = "MET_BY_EVIDENCE"
    PARTIAL = "PARTIAL"
    NOT_MET = "NOT_MET"
    NO_EVIDENCE = "NO_EVIDENCE"


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CriterionCheck:
    """A single measurable check in a criterion (T2)."""

    check_id: str
    description: str
    evidence_kind: str
    threshold: float
    operator: str = "le"  # le = <= threshold; ge = >= threshold


@dataclass(frozen=True)
class CriterionFamily:
    """A criterion family from the AEO Criteria Pack (T2)."""

    family_id: str
    title: str
    checks: list[CriterionCheck]


@dataclass(frozen=True)
class AEOCriteriaPack:
    """The AEO Criteria Pack (T2)."""

    pack_id: str
    version: str
    families: list[CriterionFamily]
    source: str = "V-07"
    label: str = "SYNTHETIC"


@dataclass(frozen=True)
class CheckMeasure:
    """A computed measure for a check (T4b)."""

    check_id: str
    value: float
    threshold: float
    within: bool
    trend: str  # "improving", "declining", "stable"


@dataclass(frozen=True)
class CriterionResult:
    """A criterion result with status and measures (T5)."""

    family_id: str
    check_measures: list[CheckMeasure]
    status: CriterionStatus
    trend: str
    actions: list[str]
    evidence_references: list[str]
    attestation: bool = False
    attestation_text: str = ""


@dataclass(frozen=True)
class Attestation:
    """A self-declared attestation (T2)."""

    family_id: str
    author: str
    date: str
    document_hashes: list[str]
    text: str = ""


@dataclass(frozen=True)
class CaseSummary:
    """Summary of cases in the period (T4a)."""

    total: int
    synthetic_count: int


@dataclass(frozen=True)
class ReadinessReport:
    """The complete readiness report (T5)."""

    period: str
    tenant_id: str
    case_summary: CaseSummary
    status: ReportStatus
    criteria: list[CriterionResult]
    actions: list[str]
    attestations: list[Attestation]
    labels: list[str]
    pack_hash: str
    output_hash: str


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _compute_measure(
    check: CriterionCheck,
    cases: list[dict[str, object]],
    previous_value: float | None,
) -> CheckMeasure:
    """Compute a measure for a check from the case evidence (T4b)."""
    value = _measure_value(check, cases)
    within = value <= check.threshold if check.operator == "le" else value >= check.threshold

    if previous_value is not None:
        if check.operator == "le":
            trend = (
                "improving"
                if value < previous_value
                else ("declining" if value > previous_value else "stable")
            )
        else:
            trend = (
                "improving"
                if value > previous_value
                else ("declining" if value < previous_value else "stable")
            )
    else:
        trend = "stable"

    return CheckMeasure(
        check_id=check.check_id,
        value=value,
        threshold=check.threshold,
        within=within,
        trend=trend,
    )


def _measure_value(
    check: CriterionCheck,
    cases: list[dict[str, object]],
) -> float:
    """Compute the numeric value for a check from cases (T4b)."""
    total = len(cases)
    if total == 0:
        return 0.0

    if check.evidence_kind == "HIGH_GAP_RATE":
        matching = sum(1 for c in cases if c.get("has_high_gap"))
        return matching / total
    elif check.evidence_kind == "OVERRIDE_COMPLETENESS":
        overrides = [c for c in cases if c.get("has_override")]
        if not overrides:
            return 1.0
        complete = sum(1 for c in overrides if c.get("override_complete"))
        return complete / len(overrides)
    elif check.evidence_kind == "SCREENING_COVERAGE":
        screened = sum(1 for c in cases if c.get("screened"))
        return screened / total
    elif check.evidence_kind == "RESCREENING_DELAY":
        delays: list[float] = []
        for c in cases:
            val = c.get("rescreening_delay")
            if val is not None:
                delays.append(float(cast(float, val)))
        if not delays:
            return 0.0
        return sum(delays) / len(delays)
    elif check.evidence_kind == "RETENTION_COMPLETENESS":
        retained = sum(1 for c in cases if c.get("retention_ok"))
        return retained / total
    else:
        matching = sum(1 for c in cases if c.get(check.evidence_kind))
        return matching / total


def _criterion_status(
    measures: list[CheckMeasure],
    has_attestation: bool,
    can_observe: bool,
) -> CriterionStatus:
    """Determine the criterion status (T4c)."""
    if not can_observe and not has_attestation:
        return CriterionStatus.NO_EVIDENCE
    if not can_observe and has_attestation:
        return CriterionStatus.PARTIAL
    if not measures:
        return CriterionStatus.NO_EVIDENCE
    all_within = all(m.within for m in measures)
    if all_within and not has_attestation:
        return CriterionStatus.MET_BY_EVIDENCE
    if all_within and has_attestation:
        return CriterionStatus.MET_BY_EVIDENCE
    # Some within, some not, or only attested
    if has_attestation and not any(m.within for m in measures):
        return CriterionStatus.PARTIAL
    return CriterionStatus.NOT_MET


def _build_actions(
    family: CriterionFamily,
    measures: list[CheckMeasure],
) -> list[str]:
    """Build the actions list for a criterion not MET (T4e)."""
    actions: list[str] = []
    for m in measures:
        if not m.within:
            actions.append(
                f"Improve check {m.check_id}: value {m.value:.2f} "
                f"{'exceeds' if m.value > m.threshold else 'below'} "
                f"threshold {m.threshold}"
            )
    return actions


def _compute_pack_hash(pack: AEOCriteriaPack) -> str:
    data = {
        "pack_id": pack.pack_id,
        "version": pack.version,
        "families": [
            {
                "family_id": f.family_id,
                "checks": [{"check_id": c.check_id, "threshold": c.threshold} for c in f.checks],
            }
            for f in pack.families
        ],
    }
    return _sha256_hex(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())


def _compute_output_hash(
    period: str,
    tenant_id: str,
    pack_hash: str,
    criteria: list[CriterionResult],
) -> str:
    data = {
        "period": period,
        "tenant_id": tenant_id,
        "pack_hash": pack_hash,
        "criteria": [
            {
                "family_id": c.family_id,
                "status": c.status.value,
                "measures": [(m.check_id, m.value, m.within) for m in c.check_measures],
            }
            for c in criteria
        ],
    }
    return _sha256_hex(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def generate_report(
    *,
    period: str,
    tenant_id: str,
    criteria_pack: AEOCriteriaPack | None,
    cases: list[dict[str, object]],
    previous_cases: list[dict[str, object]] | None = None,
    attestations: list[Attestation] | None = None,
    has_ledger_gap: bool = False,
    has_reconciliation: bool = True,
    exclude_case: str | None = None,
) -> ReadinessReport:
    """Generate an AEO Readiness Report (T4, T5).

    Args:
        period: The evaluation period (e.g., "2025-01 to 2025-12").
        tenant_id: The tenant identifier.
        criteria_pack: The AEO Criteria Pack (None → abstain).
        cases: Case evidence for the current period.
        previous_cases: Case evidence for the previous period (trend).
        attestations: Self-declared attestations.
        has_ledger_gap: Whether a ledger integrity gap was detected.
        has_reconciliation: Whether a K03 reconciliation covers the period.
        exclude_case: A request to exclude a case (refused — never honored).

    Returns:
        A :class:`ReadinessReport`.
    """
    if attestations is None:
        attestations = []
    labels = ["SYNTHETIC", "DERIVED"]

    # Criteria pack missing (T6)
    if criteria_pack is None:
        return _empty_report(
            period,
            tenant_id,
            ReportStatus.ABSTAIN_CRITERIA_PACK_MISSING,
            CaseSummary(total=0, synthetic_count=0),
            labels,
            "",
        )

    pack_hash = _compute_pack_hash(criteria_pack)

    # Period empty (T6)
    if not cases:
        return _empty_report(
            period,
            tenant_id,
            ReportStatus.ABSTAIN_PERIOD_EMPTY,
            CaseSummary(total=0, synthetic_count=0),
            labels,
            pack_hash,
        )

    # Reconciliation missing (T6)
    if not has_reconciliation:
        return _empty_report(
            period,
            tenant_id,
            ReportStatus.ABSTAIN_RECONCILIATION_MISSING,
            CaseSummary(
                total=len(cases),
                synthetic_count=sum(1 for c in cases if c.get("data_origin") == "SYNTHETIC"),
            ),
            labels,
            pack_hash,
        )

    # Case summary (T4a): all cases, no filter
    # exclude_case is never honored (T7, T13)
    total = len(cases)
    synthetic_count = sum(1 for c in cases if c.get("data_origin") == "SYNTHETIC")
    case_summary = CaseSummary(total=total, synthetic_count=synthetic_count)

    # Build criterion results
    attestation_map: dict[str, Attestation] = {a.family_id: a for a in (attestations or [])}

    criteria_results: list[CriterionResult] = []
    all_actions: list[str] = []

    for family in criteria_pack.families:
        has_att = family.family_id in attestation_map
        att = attestation_map.get(family.family_id)
        att_text = att.text if att else ""

        measures = [
            _compute_measure(
                check,
                cases,
                previous_value=_measure_value(check, previous_cases) if previous_cases else None,
            )
            for check in family.checks
        ]

        can_observe = bool(family.checks)
        status = _criterion_status(measures, has_att, can_observe)

        # Attestation never raises above PARTIAL (T4c, T7)
        if has_att and not any(m.within for m in measures):  # noqa: SIM102
            if status == CriterionStatus.MET_BY_EVIDENCE:
                status = CriterionStatus.PARTIAL

        actions = (
            _build_actions(family, measures) if status != CriterionStatus.MET_BY_EVIDENCE else []
        )
        all_actions.extend(actions)

        evidence_refs = [f"case-{c.get('case_id', 'unknown')}" for c in cases[:10]]

        criteria_results.append(
            CriterionResult(
                family_id=family.family_id,
                check_measures=measures,
                status=status,
                trend=measures[0].trend if measures else "stable",
                actions=actions,
                evidence_references=evidence_refs,
                attestation=has_att,
                attestation_text=att_text,
            )
        )

    # Determine report status (T6)
    if has_ledger_gap:
        report_status = ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY
    elif any(c.status == CriterionStatus.NO_EVIDENCE for c in criteria_results):
        report_status = ReportStatus.PARTIAL
    elif all(c.status == CriterionStatus.MET_BY_EVIDENCE for c in criteria_results):
        report_status = ReportStatus.PROVIDED
    else:
        report_status = ReportStatus.PARTIAL

    output_hash = _compute_output_hash(period, tenant_id, pack_hash, criteria_results)

    return ReadinessReport(
        period=period,
        tenant_id=tenant_id,
        case_summary=case_summary,
        status=report_status,
        criteria=criteria_results,
        actions=all_actions,
        attestations=attestations or [],
        labels=labels,
        pack_hash=pack_hash,
        output_hash=output_hash,
    )


def _empty_report(
    period: str,
    tenant_id: str,
    status: ReportStatus,
    case_summary: CaseSummary,
    labels: list[str],
    pack_hash: str,
) -> ReadinessReport:
    """Build an empty report for abstention cases."""
    return ReadinessReport(
        period=period,
        tenant_id=tenant_id,
        case_summary=case_summary,
        status=status,
        criteria=[],
        actions=[],
        attestations=[],
        labels=labels,
        pack_hash=pack_hash,
        output_hash=_sha256_hex(f"{period}:{tenant_id}:{status.value}".encode()),
    )


# ---------------------------------------------------------------------------
# Default SYNTHETIC criteria pack
# ---------------------------------------------------------------------------


def default_criteria_pack() -> AEOCriteriaPack:
    """Return the default SYNTHETIC AEO Criteria Pack (T2)."""
    return AEOCriteriaPack(
        pack_id="SYN-AEO-CRITERIA",
        version="1.0.0",
        families=[
            CriterionFamily(
                family_id="COMPLIANCE_RECORD",
                title="Compliance record",
                checks=[
                    CriterionCheck(
                        check_id="CR-001",
                        description="Share of cases with HIGH reconciliation gaps",
                        evidence_kind="HIGH_GAP_RATE",
                        threshold=0.05,
                        operator="le",
                    ),
                ],
            ),
            CriterionFamily(
                family_id="RECORD_KEEPING",
                title="Record keeping",
                checks=[
                    CriterionCheck(
                        check_id="RK-001",
                        description="Retention completeness",
                        evidence_kind="RETENTION_COMPLETENESS",
                        threshold=0.95,
                        operator="ge",
                    ),
                ],
            ),
            CriterionFamily(
                family_id="OVERRIDE_COMPLETENESS",
                title="Override completeness",
                checks=[
                    CriterionCheck(
                        check_id="OC-001",
                        description="Share of Overrides with complete justification",
                        evidence_kind="OVERRIDE_COMPLETENESS",
                        threshold=0.90,
                        operator="ge",
                    ),
                ],
            ),
            CriterionFamily(
                family_id="SCREENING_COVERAGE",
                title="Screening coverage",
                checks=[
                    CriterionCheck(
                        check_id="SC-001",
                        description="Share of cases screened before release",
                        evidence_kind="SCREENING_COVERAGE",
                        threshold=0.95,
                        operator="ge",
                    ),
                ],
            ),
        ],
    )
