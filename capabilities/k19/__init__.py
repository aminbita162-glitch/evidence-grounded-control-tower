"""K19 — Governance Report Generator capability (P19-T08, P19-T09).

For a period and tenant, maps the system's own controls to framework control
families, with evidence behind each mapping and gaps listed.  Never asserts
compliance with any framework; uses fixed template wording.

Spec: Part 5 §5.K19; P19-T08, P19-T09.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import StrEnum
from typing import cast

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SMALL_CELL_THRESHOLD = 5  # T4d: counts below 5 are suppressed outside admin scope
_TEMPLATE_EVIDENCED = "evidence present"
_TEMPLATE_PARTIAL = "evidence partial"
_TEMPLATE_NO_EVIDENCE = "no evidence recorded"

# Forbidden words in report output per T4g
_FORBIDDEN_CLAIMS = frozenset(["satisfied", "certified", "compliant"])


# ---------------------------------------------------------------------------
# Status codes (T6)
# ---------------------------------------------------------------------------


class ReportStatus(StrEnum):
    """K19 status codes as defined in T6."""

    PROVIDED = "K19.REPORT.PROVIDED"
    PARTIAL = "K19.REPORT.PARTIAL"
    NEEDS_REVIEW_LEDGER_INTEGRITY = "K19.NEEDS_REVIEW.LEDGER_INTEGRITY"
    ABSTAIN_MAPPING_PACK_MISSING = "K19.ABSTAIN.MAPPING_PACK_MISSING"
    ABSTAIN_PERIOD_EMPTY = "K19.ABSTAIN.PERIOD_EMPTY"


# ---------------------------------------------------------------------------
# Evidence status per control
# ---------------------------------------------------------------------------


class EvidenceStatus(StrEnum):
    """Evidence status per control (T4a)."""

    EVIDENCED = "EVIDENCED"
    PARTIAL = "PARTIAL"
    NO_EVIDENCE = "NO_EVIDENCE"
    NOT_APPLICABLE = "NOT_APPLICABLE"


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ControlMapping:
    """A single control mapping from the Control Mapping Pack."""

    framework_id: str
    edition: str
    control_id: str
    description: str  # own-words one-line description
    expected_evidence_kinds: list[str]  # e.g. ["LEDGER_STAT", "CONFIGURATION"]
    is_not_applicable: bool = False
    edition_unverified: bool = False


@dataclass(frozen=True)
class LedgerStats:
    """Statistics derived from ledger records (T4b)."""

    decisions_by_outcome: dict[str, int]
    abstention_count: int
    escalation_count: int
    approval_count: int
    override_count: int
    quarantine_count: int
    kill_switch_count: int
    budget_breach_count: int
    passports_issued: int
    certificates_issued: int
    refused_requests_by_reason: dict[str, int]
    model_calls_by_region: dict[str, int]
    drift_events: int


@dataclass(frozen=True)
class ExceptionRecord:
    """A single exception (Override, quarantine, kill-switch, drift, refusal)."""

    kind: str  # OVERRIDE | QUARANTINE | KILL_SWITCH | DRIFT | REFUSAL
    record_reference: str
    reason: str


@dataclass(frozen=True)
class ControlEvidence:
    """Evidence status for a single control."""

    control_id: str
    framework_id: str
    description: str
    status: EvidenceStatus
    present_kinds: list[str]
    missing_kinds: list[str]
    edition_flagged: bool
    wording: str  # from fixed template


@dataclass(frozen=True)
class GovernanceReport:
    """The complete governance report for a period and tenant."""

    period: str
    tenant_scope: str
    status: ReportStatus
    control_evidence: list[ControlEvidence]
    statistics: LedgerStats | None
    exceptions: list[ExceptionRecord]
    gaps: list[str]
    record_hashes: list[str]
    labels: list[str]
    export_json: str
    export_html: str


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _suppress_count(count: int, is_admin: bool) -> str:
    """Apply small-cell suppression per T4d."""
    if not is_admin and 0 < count < SMALL_CELL_THRESHOLD:
        return f"fewer than {SMALL_CELL_THRESHOLD}"
    return str(count)


def _control_wording(status: EvidenceStatus) -> str:
    """Return fixed-template wording for a control status."""
    if status == EvidenceStatus.EVIDENCED:
        return _TEMPLATE_EVIDENCED
    if status == EvidenceStatus.PARTIAL:
        return _TEMPLATE_PARTIAL
    return _TEMPLATE_NO_EVIDENCE


def _assess_control(
    mapping: ControlMapping,
    available_kinds: set[str],
) -> ControlEvidence:
    """Assess a single control against available evidence kinds."""
    if mapping.is_not_applicable:
        return ControlEvidence(
            control_id=mapping.control_id,
            framework_id=mapping.framework_id,
            description=mapping.description,
            status=EvidenceStatus.NOT_APPLICABLE,
            present_kinds=[],
            missing_kinds=[],
            edition_flagged=mapping.edition_unverified,
            wording=_TEMPLATE_EVIDENCED,
        )

    present = [k for k in mapping.expected_evidence_kinds if k in available_kinds]
    missing = [k for k in mapping.expected_evidence_kinds if k not in available_kinds]

    if not missing:
        status = EvidenceStatus.EVIDENCED
    elif present:
        status = EvidenceStatus.PARTIAL
    else:
        status = EvidenceStatus.NO_EVIDENCE

    return ControlEvidence(
        control_id=mapping.control_id,
        framework_id=mapping.framework_id,
        description=mapping.description,
        status=status,
        present_kinds=present,
        missing_kinds=missing,
        edition_flagged=mapping.edition_unverified,
        wording=_control_wording(status),
    )


def _build_gaps(evidence_list: list[ControlEvidence]) -> list[str]:
    """List controls with PARTIAL or NO_EVIDENCE and what would complete them (T4e)."""
    gaps = []
    for ev in evidence_list:
        if ev.status in (EvidenceStatus.PARTIAL, EvidenceStatus.NO_EVIDENCE):
            missing_str = ", ".join(ev.missing_kinds)
            gaps.append(
                f"{ev.framework_id}/{ev.control_id}: {ev.wording}; "
                f"missing kinds: {missing_str or 'all'}"
            )
    return gaps


def _record_set_hash(record_hashes: list[str]) -> str:
    """H of the sorted record hashes (T4f)."""
    combined = json.dumps(sorted(record_hashes), separators=(",", ":"), ensure_ascii=False)
    return _sha256_hex(combined.encode("utf-8"))


def _build_export_json(
    report: GovernanceReport,
    is_admin: bool,
) -> str:
    """Build JSON export of the report."""
    stats = report.statistics
    output: dict[str, object] = {
        "certificates_issued": stats.certificates_issued if stats else 0,
        "control_evidence": [
            {
                "control_id": ev.control_id,
                "edition_flagged": ev.edition_flagged,
                "framework_id": ev.framework_id,
                "missing_kinds": ev.missing_kinds,
                "present_kinds": ev.present_kinds,
                "status": ev.status.value,
                "wording": ev.wording,
            }
            for ev in report.control_evidence
        ],
        "exceptions_count": str(len(report.exceptions)),
        "gaps": report.gaps,
        "labels": report.labels,
        "passports_issued": stats.passports_issued if stats else 0,
        "period": report.period,
        "record_set_hash": _record_set_hash(report.record_hashes),
        "status": report.status.value,
        "tenant_scope": report.tenant_scope,
    }
    if stats:
        output["decisions_by_outcome"] = {
            k: _suppress_count(v, is_admin) for k, v in stats.decisions_by_outcome.items()
        }
    return json.dumps(output, indent=2, sort_keys=True, ensure_ascii=False)


def _build_export_html(report: GovernanceReport) -> str:
    """Build printable HTML export (no inline scripts; static only)."""
    rows = ""
    for ev in report.control_evidence:
        rows += (
            f"<tr><td>{ev.framework_id}</td><td>{ev.control_id}</td><td>{ev.wording}</td></tr>\n"
        )
    gap_items = "".join(f"<li>{g}</li>" for g in report.gaps)
    return (
        f"<!DOCTYPE html>\n<html><head><title>Governance Report {report.period}</title></head>\n"
        f"<body><h1>Governance Report</h1>\n"
        f"<p>Period: {report.period} | Tenant: {report.tenant_scope} | "
        f"Status: {report.status.value}</p>\n"
        f"<table><thead><tr><th>Framework</th><th>Control</th><th>Evidence</th></tr></thead>"
        f"<tbody>\n{rows}</tbody></table>\n"
        f"<h2>Gaps</h2><ul>{gap_items}</ul>\n"
        f"<p><strong>This report does not assert that any framework is satisfied, "
        f"certified, or compliant.</strong></p>\n"
        f"</body></html>\n"
    )


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------


def generate_report(
    *,
    period: str,
    tenant_id: str,
    is_admin: bool = True,
    control_mappings: list[ControlMapping],
    available_evidence_kinds: set[str],
    ledger_records: list[dict[str, object]],
    exception_records: list[ExceptionRecord],
    has_ledger_gap: bool = False,
    platform_wide: bool = False,
) -> GovernanceReport:
    """Generate a Governance Report for a period and tenant.

    Args:
        period: Calendar period (e.g., "2026-06").
        tenant_id: Tenant identifier (opaque in platform-wide reports).
        is_admin: Whether the viewer is an administrator.
        control_mappings: Control Mapping Pack entries.
        available_evidence_kinds: Kinds of evidence recorded in the period.
        ledger_records: All ledger records for the period.
        exception_records: Override, quarantine, kill-switch, drift, refusal records.
        has_ledger_gap: Whether a ledger integrity gap was detected.
        platform_wide: Whether this is a platform-wide aggregated report.

    Returns:
        A :class:`GovernanceReport`.
    """
    # Eligibility: mapping pack required
    if not control_mappings:
        return GovernanceReport(
            period=period,
            tenant_scope=tenant_id if not platform_wide else "PLATFORM",
            status=ReportStatus.ABSTAIN_MAPPING_PACK_MISSING,
            control_evidence=[],
            statistics=None,
            exceptions=[],
            gaps=[],
            record_hashes=[],
            labels=["SYNTHETIC"],
            export_json="{}",
            export_html="",
        )

    # Period empty check
    if not ledger_records:
        return GovernanceReport(
            period=period,
            tenant_scope=tenant_id if not platform_wide else "PLATFORM",
            status=ReportStatus.ABSTAIN_PERIOD_EMPTY,
            control_evidence=[],
            statistics=None,
            exceptions=[],
            gaps=[],
            record_hashes=[],
            labels=["SYNTHETIC"],
            export_json="{}",
            export_html="",
        )

    # Build statistics from ledger records
    stats = _compute_stats(ledger_records)

    # Assess each control
    evidence_list = [_assess_control(m, available_evidence_kinds) for m in control_mappings]

    # Build record hashes
    record_hashes = [
        _sha256_hex(json.dumps(r, sort_keys=True).encode("utf-8")) for r in ledger_records
    ]

    gaps = _build_gaps(evidence_list)

    # Tenant isolation in platform-wide reports
    tenant_scope = "PLATFORM" if platform_wide else tenant_id

    # Determine status
    if has_ledger_gap:
        status = ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY
    elif gaps:
        status = ReportStatus.PARTIAL
    else:
        status = ReportStatus.PROVIDED

    labels = ["SYNTHETIC", "DERIVED"]

    # Build a minimal GovernanceReport first without export (we need the struct for export)
    temp_report = GovernanceReport(
        period=period,
        tenant_scope=tenant_scope,
        status=status,
        control_evidence=evidence_list,
        statistics=stats,
        exceptions=exception_records,
        gaps=gaps,
        record_hashes=record_hashes,
        labels=labels,
        export_json="",
        export_html="",
    )
    export_json = _build_export_json(temp_report, is_admin)
    export_html = _build_export_html(temp_report)

    return GovernanceReport(
        period=period,
        tenant_scope=tenant_scope,
        status=status,
        control_evidence=evidence_list,
        statistics=stats,
        exceptions=exception_records,
        gaps=gaps,
        record_hashes=record_hashes,
        labels=labels,
        export_json=export_json,
        export_html=export_html,
    )


def _compute_stats(records: list[dict[str, object]]) -> LedgerStats:
    """Compute statistics from a flat list of ledger records."""
    decisions_by_outcome: dict[str, int] = {}
    abstentions = 0
    escalations = 0
    approvals = 0
    overrides = 0
    quarantines = 0
    kill_switches = 0
    breaches = 0
    passports = 0
    certificates = 0
    refused: dict[str, int] = {}
    model_calls: dict[str, int] = {}
    drift = 0

    for rec in records:
        kind = cast(str, rec.get("kind", "UNKNOWN"))
        if kind == "DECISION":
            outcome = cast(str, rec.get("outcome", "UNKNOWN"))
            decisions_by_outcome[outcome] = decisions_by_outcome.get(outcome, 0) + 1
            if outcome == "ABSTAIN":
                abstentions += 1
            elif outcome == "ESCALATE":
                escalations += 1
        elif kind == "APPROVAL":
            approvals += 1
        elif kind == "OVERRIDE":
            overrides += 1
        elif kind == "QUARANTINE":
            quarantines += 1
        elif kind == "KILL_SWITCH":
            kill_switches += 1
        elif kind == "BUDGET_BREACH":
            breaches += 1
        elif kind == "PASSPORT":
            passports += 1
        elif kind == "CERTIFICATE":
            certificates += 1
        elif kind == "REFUSAL":
            reason = cast(str, rec.get("reason_code", "UNKNOWN"))
            refused[reason] = refused.get(reason, 0) + 1
        elif kind == "MODEL_CALL":
            region = cast(str, rec.get("region", "UNKNOWN"))
            model_calls[region] = model_calls.get(region, 0) + 1
        elif kind == "DRIFT":
            drift += 1

    return LedgerStats(
        decisions_by_outcome=decisions_by_outcome,
        abstention_count=abstentions,
        escalation_count=escalations,
        approval_count=approvals,
        override_count=overrides,
        quarantine_count=quarantines,
        kill_switch_count=kill_switches,
        budget_breach_count=breaches,
        passports_issued=passports,
        certificates_issued=certificates,
        refused_requests_by_reason=refused,
        model_calls_by_region=model_calls,
        drift_events=drift,
    )
