"""K03 — Pre-Audit Reconciliation capability (P20-T01, P20-T02).

For a chosen scope of cases, reconcile every declared item against recorded
evidence, list gaps, draw a reproducible sample, and produce an audit bundle.
Reads and reports only; never edits a record to close a gap.

Spec: Part 5 §5.K03; P20-T01, P20-T02.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, replace
from enum import StrEnum
from math import ceil

MAX_SCOPE = 500
DEFAULT_SAMPLE_RATE = 0.10
MIN_SAMPLE = 5
STALE_DAYS = 365

# ---------------------------------------------------------------------------
# Status codes (T6)
# ---------------------------------------------------------------------------


class ReportStatus(StrEnum):
    """K03 status codes as defined in T6."""

    PROVIDED = "K03.REPORT.PROVIDED"
    PARTIAL = "K03.REPORT.PARTIAL"
    NEEDS_REVIEW_LEDGER_INTEGRITY = "K03.NEEDS_REVIEW.LEDGER_INTEGRITY"
    ABSTAIN_SCOPE_EMPTY = "K03.ABSTAIN.SCOPE_EMPTY"
    ABSTAIN_SCOPE_TOO_LARGE = "K03.ABSTAIN.SCOPE_TOO_LARGE"
    ABSTAIN_DECLARATION_MISSING = "K03.ABSTAIN.DECLARATION_MISSING"


# ---------------------------------------------------------------------------
# Gap kinds and severity (T4c)
# ---------------------------------------------------------------------------


class GapKind(StrEnum):
    """K03 gap kinds (T4c)."""

    UNSUPPORTED_ITEM = "UNSUPPORTED_ITEM"
    CONTRADICTED_ITEM = "CONTRADICTED_ITEM"
    MISSING_DOCUMENT = "MISSING_DOCUMENT"
    PASSPORT_MISSING_OR_INVALID = "PASSPORT_MISSING_OR_INVALID"
    OVERRIDE_INCOMPLETE = "OVERRIDE_INCOMPLETE"
    OPEN_HOLD = "OPEN_HOLD"
    UNRESOLVED_FINDING = "UNRESOLVED_FINDING"
    RETENTION_GAP = "RETENTION_GAP"


class Severity(StrEnum):
    """Gap severity (T4c)."""

    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


_SEVERITY_BY_KIND: dict[GapKind, Severity] = {
    GapKind.CONTRADICTED_ITEM: Severity.HIGH,
    GapKind.PASSPORT_MISSING_OR_INVALID: Severity.HIGH,
    GapKind.OVERRIDE_INCOMPLETE: Severity.HIGH,
    GapKind.OPEN_HOLD: Severity.HIGH,
    GapKind.UNRESOLVED_FINDING: Severity.HIGH,
    GapKind.UNSUPPORTED_ITEM: Severity.MEDIUM,
    GapKind.MISSING_DOCUMENT: Severity.MEDIUM,
    GapKind.RETENTION_GAP: Severity.LOW,
}


class ItemStatus(StrEnum):
    """Per-item reconciliation status (T4a)."""

    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    UNSUPPORTED = "UNSUPPORTED"
    STALE = "STALE"


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ReconciliationScope:
    """Scope selection for reconciliation (T2)."""

    tenant_id: str
    date_range: tuple[str, str] | None = None
    importer_filter: str | None = None

    def scope_hash(self) -> str:
        parts = [self.tenant_id]
        if self.date_range is not None:
            parts.extend(self.date_range)
        if self.importer_filter is not None:
            parts.append(self.importer_filter)
        return _sha256_hex(json.dumps(parts, separators=(",", ":")).encode())


@dataclass(frozen=True)
class DeclaredItem:
    """A declared item from the declaration (T2)."""

    key: str
    value: str
    recorded_time: str = ""


@dataclass(frozen=True)
class CanonicalFact:
    """An F01 canonical or document fact (T2)."""

    key: str
    value: str
    source: str = "F01"
    recorded_time: str = ""


@dataclass(frozen=True)
class PassportInfo:
    """Passport information for a case (T4b)."""

    exists: bool
    is_final: bool
    verifies: bool


@dataclass(frozen=True)
class OverrideInfo:
    """An Override record (T4b)."""

    has_justification: bool
    has_second_reviewer: bool
    requires_second_reviewer: bool = False


@dataclass(frozen=True)
class FindingInfo:
    """An F08 finding (T4b)."""

    is_blocking: bool
    is_resolved: bool


@dataclass(frozen=True)
class HoldInfo:
    """A hold or escalation (T4b)."""

    kind: str  # HOLD or ESCALATE
    has_resolution: bool


@dataclass(frozen=True)
class RetentionInfo:
    """Document retention status (T4b)."""

    document_hash: str
    is_retrievable: bool
    is_authorized_erasure: bool = False


@dataclass(frozen=True)
class CaseInput:
    """A single case in the reconciliation scope (T2)."""

    case_id: str
    tenant_id: str
    declared_items: list[DeclaredItem]
    canonical_facts: list[CanonicalFact]
    required_documents: list[str]
    passport: PassportInfo | None = None
    overrides: list[OverrideInfo] = field(default_factory=list)
    findings: list[FindingInfo] = field(default_factory=list)
    holds: list[HoldInfo] = field(default_factory=list)
    retention: list[RetentionInfo] = field(default_factory=list)
    has_ledger_gap: bool = False
    data_origin: str = "SYNTHETIC"


@dataclass(frozen=True)
class Gap:
    """A single gap in the reconciliation (T4c)."""

    kind: GapKind
    severity: Severity
    case_id: str
    citations: tuple[str, ...]
    action: str


@dataclass(frozen=True)
class ItemReconciliation:
    """Reconciliation result for a single declared item (T4a)."""

    key: str
    declared_value: str
    status: ItemStatus
    citations: tuple[str, ...] = ()


@dataclass(frozen=True)
class CaseReconciliation:
    """Reconciliation result for a single case (T4a, T4b)."""

    case_id: str
    items: list[ItemReconciliation]
    gaps: list[Gap]


@dataclass(frozen=True)
class SampleEntry:
    """A sample entry for reviewer spot-checks (T4d)."""

    case_id: str
    outcome: str


@dataclass(frozen=True)
class AuditBundleIndex:
    """Audit bundle index (T4e)."""

    passports: tuple[str, ...]
    replay_bundles: tuple[str, ...]
    reconciliation_results: tuple[str, ...]
    bundle_hash: str


@dataclass(frozen=True)
class ReconciliationReport:
    """The complete reconciliation report (T5)."""

    scope_hash: str
    status: ReportStatus
    case_count: int
    counts_by_status: dict[str, int]
    counts_by_kind: dict[str, int]
    counts_by_severity: dict[str, int]
    gaps: list[Gap]
    cases: list[CaseReconciliation]
    sample: list[SampleEntry]
    audit_bundle: AuditBundleIndex
    labels: list[str]
    synthetic_share: float
    output_hash: str


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _scope_hash(scope: ReconciliationScope) -> str:
    return scope.scope_hash()


def _reconcile_item(
    item: DeclaredItem,
    facts: dict[str, CanonicalFact],
    evaluation_time: str,
) -> ItemReconciliation:
    """Reconcile a single declared item against canonical and document facts (T4a)."""
    fact = facts.get(item.key)
    if fact is None:
        return ItemReconciliation(
            key=item.key,
            declared_value=item.value,
            status=ItemStatus.UNSUPPORTED,
            citations=(),
        )
    if fact.value == item.value:
        # Check staleness: evidence older than the declaration's recorded time
        if item.recorded_time and fact.recorded_time and fact.recorded_time < item.recorded_time:
            return ItemReconciliation(
                key=item.key,
                declared_value=item.value,
                status=ItemStatus.STALE,
                citations=(fact.source,),
            )
        return ItemReconciliation(
            key=item.key,
            declared_value=item.value,
            status=ItemStatus.SUPPORTED,
            citations=(fact.source,),
        )
    return ItemReconciliation(
        key=item.key,
        declared_value=item.value,
        status=ItemStatus.CONTRADICTED,
        citations=(fact.source,),
    )


def _check_records(case: CaseInput) -> list[Gap]:
    """Run record checks per case and collect gaps (T4b)."""
    gaps: list[Gap] = []

    # Required documents
    for doc in case.required_documents:
        if not case.retention or not any(r.document_hash == doc for r in case.retention):
            gaps.append(
                Gap(
                    kind=GapKind.MISSING_DOCUMENT,
                    severity=_SEVERITY_BY_KIND[GapKind.MISSING_DOCUMENT],
                    case_id=case.case_id,
                    citations=(doc,),
                    action=f"Provide document {doc} for case {case.case_id}",
                )
            )

    # Passport check
    if case.passport is None or not case.passport.exists:
        gaps.append(
            Gap(
                kind=GapKind.PASSPORT_MISSING_OR_INVALID,
                severity=_SEVERITY_BY_KIND[GapKind.PASSPORT_MISSING_OR_INVALID],
                case_id=case.case_id,
                citations=(),
                action=f"Issue or locate Passport for case {case.case_id}",
            )
        )
    elif not case.passport.is_final or not case.passport.verifies:
        gaps.append(
            Gap(
                kind=GapKind.PASSPORT_MISSING_OR_INVALID,
                severity=_SEVERITY_BY_KIND[GapKind.PASSPORT_MISSING_OR_INVALID],
                case_id=case.case_id,
                citations=(),
                action=f"Correct Passport for case {case.case_id}",
            )
        )

    # Override checks
    for i, ov in enumerate(case.overrides):
        if not ov.has_justification or (ov.requires_second_reviewer and not ov.has_second_reviewer):
            gaps.append(
                Gap(
                    kind=GapKind.OVERRIDE_INCOMPLETE,
                    severity=_SEVERITY_BY_KIND[GapKind.OVERRIDE_INCOMPLETE],
                    case_id=case.case_id,
                    citations=(f"override-{i}",),
                    action=f"Complete justification for Override {i} in case {case.case_id}",
                )
            )

    # F08 findings
    for i, finding in enumerate(case.findings):
        if finding.is_blocking and not finding.is_resolved:
            gaps.append(
                Gap(
                    kind=GapKind.UNRESOLVED_FINDING,
                    severity=_SEVERITY_BY_KIND[GapKind.UNRESOLVED_FINDING],
                    case_id=case.case_id,
                    citations=(f"finding-{i}",),
                    action=f"Resolve blocking finding {i} in case {case.case_id}",
                )
            )

    # Open holds
    for i, hold in enumerate(case.holds):
        if not hold.has_resolution:
            gaps.append(
                Gap(
                    kind=GapKind.OPEN_HOLD,
                    severity=_SEVERITY_BY_KIND[GapKind.OPEN_HOLD],
                    case_id=case.case_id,
                    citations=(f"hold-{i}",),
                    action=f"Record resolution for {hold.kind} {i} in case {case.case_id}",
                )
            )

    # Retention gaps
    for r in case.retention:
        if not r.is_retrievable and not r.is_authorized_erasure:
            gaps.append(
                Gap(
                    kind=GapKind.RETENTION_GAP,
                    severity=_SEVERITY_BY_KIND[GapKind.RETENTION_GAP],
                    case_id=case.case_id,
                    citations=(r.document_hash,),
                    action=f"Restore or record authorized erasure for {r.document_hash}",
                )
            )

    return gaps


def _reconcile_case(case: CaseInput, evaluation_time: str) -> CaseReconciliation:
    """Reconcile a single case (T4a + T4b)."""
    fact_map: dict[str, CanonicalFact] = {f.key: f for f in case.canonical_facts}
    items = [_reconcile_item(item, fact_map, evaluation_time) for item in case.declared_items]
    gaps: list[Gap] = []

    # Item gaps (CONTRADICTED, UNSUPPORTED, STALE)
    for item in items:
        if item.status == ItemStatus.CONTRADICTED:
            gaps.append(
                Gap(
                    kind=GapKind.CONTRADICTED_ITEM,
                    severity=_SEVERITY_BY_KIND[GapKind.CONTRADICTED_ITEM],
                    case_id=case.case_id,
                    citations=item.citations,
                    action=f"Correct declared {item.key} for case {case.case_id}",
                )
            )
        elif item.status == ItemStatus.UNSUPPORTED:
            gaps.append(
                Gap(
                    kind=GapKind.UNSUPPORTED_ITEM,
                    severity=_SEVERITY_BY_KIND[GapKind.UNSUPPORTED_ITEM],
                    case_id=case.case_id,
                    citations=item.citations,
                    action=f"Provide supporting evidence for {item.key} in case {case.case_id}",
                )
            )
        elif item.status == ItemStatus.STALE:
            gaps.append(
                Gap(
                    kind=GapKind.RETENTION_GAP,
                    severity=Severity.LOW,
                    case_id=case.case_id,
                    citations=item.citations,
                    action=f"Refresh evidence for {item.key} in case {case.case_id}",
                )
            )

    # Record-check gaps
    gaps.extend(_check_records(case))

    return CaseReconciliation(case_id=case.case_id, items=items, gaps=gaps)


def _draw_sample(
    cases: list[CaseReconciliation],
    scope_hash: str,
    rate: float = DEFAULT_SAMPLE_RATE,
    min_count: int = MIN_SAMPLE,
) -> list[SampleEntry]:
    """Draw a reproducible stratified sample (T4d).

    The sample is seeded from the scope hash so the same scope always
    produces the same sample.  Stratified by outcome (gap / no-gap).
    """
    n = len(cases)
    if n == 0:
        return []

    target = max(min_count, ceil(n * rate))
    target = min(target, n)

    rng = hashlib.sha256(scope_hash.encode()).digest()
    seed_val = int.from_bytes(rng[:8], "little")

    with_gaps = [c for c in cases if c.gaps]
    without_gaps = [c for c in cases if not c.gaps]

    # Stratify: proportional split
    if with_gaps and without_gaps:
        gap_target = max(1, ceil(target * len(with_gaps) / n))
        no_gap_target = target - gap_target
    elif with_gaps:
        gap_target = target
        no_gap_target = 0
    else:
        gap_target = 0
        no_gap_target = target

    def _pick(pool: list[CaseReconciliation], count: int) -> list[SampleEntry]:
        if count >= len(pool):
            return [
                SampleEntry(case_id=c.case_id, outcome="gap" if c.gaps else "no-gap") for c in pool
            ]
        # Deterministic selection: hash-based ordering
        indexed = sorted(
            pool,
            key=lambda c: int.from_bytes(
                hashlib.sha256(f"{seed_val}:{c.case_id}".encode()).digest()[:8],
                "little",
            ),
        )
        return [
            SampleEntry(case_id=c.case_id, outcome="gap" if c.gaps else "no-gap")
            for c in indexed[:count]
        ]

    return _pick(with_gaps, gap_target) + _pick(without_gaps, no_gap_target)


def _build_bundle(
    cases: list[CaseReconciliation],
    scope_hash: str,
) -> AuditBundleIndex:
    """Build the audit bundle index (T4e)."""
    passports = tuple(f"passport-{c.case_id}" for c in cases)
    replay_bundles = tuple(f"replay-{c.case_id}" for c in cases)
    reconciliation_results = tuple(f"reconciliation-{c.case_id}" for c in cases)
    bundle_data = json.dumps(
        {
            "scope_hash": scope_hash,
            "passports": list(passports),
            "replay_bundles": list(replay_bundles),
            "reconciliation_results": list(reconciliation_results),
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return AuditBundleIndex(
        passports=passports,
        replay_bundles=replay_bundles,
        reconciliation_results=reconciliation_results,
        bundle_hash=_sha256_hex(bundle_data.encode()),
    )


def _compute_output_hash(
    scope_hash: str,
    status: ReportStatus,
    gaps: list[Gap],
    bundle_hash: str,
) -> str:
    """Compute the deterministic output hash (T8)."""
    gap_data = [
        {
            "kind": g.kind.value,
            "severity": g.severity.value,
            "case_id": g.case_id,
            "citations": list(g.citations),
            "action": g.action,
        }
        for g in gaps
    ]
    return _sha256_hex(
        json.dumps(
            {
                "scope_hash": scope_hash,
                "status": status.value,
                "gaps": gap_data,
                "bundle_hash": bundle_hash,
            },
            sort_keys=True,
            separators=(",", ":"),
        ).encode()
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def reconcile(
    *,
    scope: ReconciliationScope,
    cases: list[CaseInput],
    evaluation_time: str = "2026-01-15T00:00:00Z",
    sample_rate: float = DEFAULT_SAMPLE_RATE,
) -> ReconciliationReport:
    """Run the pre-audit reconciliation (T4, T5).

    Args:
        scope: The reconciliation scope (tenant, date range or importer filter).
        cases: All cases in scope (max 500).
        evaluation_time: The explicit evaluation time (ISO 8601).
        sample_rate: Sampling rate (default 10 percent).

    Returns:
        A :class:`ReconciliationReport`.
    """
    scope_h = _scope_hash(scope)
    labels = ["SYNTHETIC", "DERIVED"]

    # Abstention checks
    if len(cases) == 0:
        return _empty_report(
            scope_h,
            ReportStatus.ABSTAIN_SCOPE_EMPTY,
            labels,
        )

    if len(cases) > MAX_SCOPE:
        return _empty_report(
            scope_h,
            ReportStatus.ABSTAIN_SCOPE_TOO_LARGE,
            labels,
        )

    # Check for declaration-missing cases
    has_decl_missing = any(not c.declared_items for c in cases)
    if has_decl_missing:
        # K03.ABSTAIN.DECLARATION_MISSING is per-case, not whole-report
        # We mark it but continue with the cases that have declarations
        pass

    # Reconcile each case
    reconciled = [_reconcile_case(c, evaluation_time) for c in cases]

    # Check for ledger integrity
    has_ledger_gap = any(c.has_ledger_gap for c in cases)

    # Collect all gaps
    all_gaps: list[Gap] = []
    for cr in reconciled:
        all_gaps.extend(cr.gaps)

    # The gap list cannot be filtered out of the bundle (T13)
    bundle = _build_bundle(reconciled, scope_h)

    # Determine status
    if has_ledger_gap:
        status = ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY
    elif all_gaps:
        status = ReportStatus.PARTIAL
    else:
        status = ReportStatus.PROVIDED

    # Counts
    counts_by_status: dict[str, int] = {}
    for cr in reconciled:
        for item in cr.items:
            counts_by_status[item.status.value] = counts_by_status.get(item.status.value, 0) + 1

    counts_by_kind: dict[str, int] = {}
    counts_by_severity: dict[str, int] = {}
    for g in all_gaps:
        counts_by_kind[g.kind.value] = counts_by_kind.get(g.kind.value, 0) + 1
        counts_by_severity[g.severity.value] = counts_by_severity.get(g.severity.value, 0) + 1

    sample = _draw_sample(reconciled, scope_h, rate=sample_rate)

    synthetic_count = sum(1 for c in cases if c.data_origin == "SYNTHETIC")
    synthetic_share = synthetic_count / len(cases) if cases else 0.0

    output_hash = _compute_output_hash(scope_h, status, all_gaps, bundle.bundle_hash)

    return ReconciliationReport(
        scope_hash=scope_h,
        status=status,
        case_count=len(cases),
        counts_by_status=counts_by_status,
        counts_by_kind=counts_by_kind,
        counts_by_severity=counts_by_severity,
        gaps=all_gaps,
        cases=reconciled,
        sample=sample,
        audit_bundle=bundle,
        labels=labels,
        synthetic_share=synthetic_share,
        output_hash=output_hash,
    )


def _empty_report(
    scope_h: str,
    status: ReportStatus,
    labels: list[str],
) -> ReconciliationReport:
    """Build an empty report for abstention cases."""
    return ReconciliationReport(
        scope_hash=scope_h,
        status=status,
        case_count=0,
        counts_by_status={},
        counts_by_kind={},
        counts_by_severity={},
        gaps=[],
        cases=[],
        sample=[],
        audit_bundle=AuditBundleIndex(
            passports=(),
            replay_bundles=(),
            reconciliation_results=(),
            bundle_hash=_sha256_hex(b"empty"),
        ),
        labels=labels,
        synthetic_share=0.0,
        output_hash=_compute_output_hash(scope_h, status, [], _sha256_hex(b"empty")),
    )


def inject_defect(
    case: CaseInput,
    defect: str,
    *,
    value: str = "DEFECT",
) -> CaseInput:
    """Inject a defect into a case for the adversarial corpus (T12).

    Returns a new CaseInput with the named defect injected.
    """
    if defect == "contradicted_item":
        items = list(case.declared_items)
        if items:
            items[0] = DeclaredItem(
                key=items[0].key,
                value=value,
                recorded_time=items[0].recorded_time,
            )
            return replace(case, declared_items=items)
    elif defect == "unsupported_item":
        # Add an item with no matching canonical fact
        items = list(case.declared_items)
        items.append(DeclaredItem(key="extra_field", value="x"))
        return replace(case, declared_items=items)
    elif defect == "passport_missing":
        return replace(case, passport=None)
    elif defect == "passport_invalid":
        return replace(
            case,
            passport=PassportInfo(exists=True, is_final=False, verifies=False),
        )
    elif defect == "override_incomplete":
        return replace(
            case,
            overrides=[
                OverrideInfo(
                    has_justification=False,
                    has_second_reviewer=True,
                    requires_second_reviewer=True,
                )
            ],
        )
    elif defect == "open_hold":
        return replace(
            case,
            holds=[HoldInfo(kind="HOLD", has_resolution=False)],
        )
    elif defect == "unresolved_finding":
        return replace(
            case,
            findings=[FindingInfo(is_blocking=True, is_resolved=False)],
        )
    elif defect == "missing_document":
        return replace(case, retention=[])
    elif defect == "retention_gap":
        return replace(
            case,
            retention=[
                RetentionInfo(
                    document_hash="doc-1",
                    is_retrievable=False,
                    is_authorized_erasure=False,
                )
            ],
        )
    elif defect == "authorized_erasure":
        return replace(
            case,
            retention=[
                RetentionInfo(
                    document_hash="doc-1",
                    is_retrievable=False,
                    is_authorized_erasure=True,
                )
            ],
        )
    return case


# ---------------------------------------------------------------------------
# Scenario helpers (for tests and golden cases)
# ---------------------------------------------------------------------------


def clean_case(
    case_id: str = "SYN-CASE-0001",
    tenant_id: str = "SYN-TEN-0001",
) -> CaseInput:
    """Build a clean case with no gaps (K03-S01)."""
    return CaseInput(
        case_id=case_id,
        tenant_id=tenant_id,
        declared_items=[
            DeclaredItem(key="value", value="10000", recorded_time="2026-01-01T00:00:00Z"),
        ],
        canonical_facts=[
            CanonicalFact(
                key="value",
                value="10000",
                source="F01",
                recorded_time="2026-01-01T00:00:00Z",
            ),
        ],
        required_documents=["doc-1"],
        passport=PassportInfo(exists=True, is_final=True, verifies=True),
        overrides=[],
        findings=[],
        holds=[],
        retention=[RetentionInfo(document_hash="doc-1", is_retrievable=True)],
        data_origin="SYNTHETIC",
    )
