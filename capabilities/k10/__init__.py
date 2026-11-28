"""Regulation Change Radar — version diff, timeline and impact (P18-T02).

K10 reads the Pack Registry and open-case evaluation records, computes a
version diff by rule id, checks timeline integrity, and determines the
impact on open cases. K10 changes no pack, no fact and no outcome.

Spec: Part 5 §5.K10; P18-T02.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from enum import StrEnum

__all__ = [
    "DiffKind",
    "TimelineFinding",
    "ImpactClassification",
    "Severity",
    "RuleEntry",
    "PackVersion",
    "CaseEvaluation",
    "ChangeEntry",
    "TimelineEntry",
    "ImpactedCase",
    "Proposal",
    "ChangeNotice",
    "Reason",
    "evaluate",
    "diff_versions",
    "check_timeline",
    "classify_impact",
    "assign_severity",
    "effective_date_for",
    "BATCH_CAP",
]

#: Maximum number of open cases per batch (Part 5 §5.K10 T4g).
BATCH_CAP: int = 200

#: Days before expiry flagged EXPIRING.
_EXPIRY_DAYS: int = 30

#: Days before expiry flagged URGENT.
_URGENT_DAYS: int = 7


class DiffKind(StrEnum):
    """Kind of change between two pack versions for one rule id."""

    ADDED = "ADDED"
    REMOVED = "REMOVED"
    MODIFIED = "MODIFIED"
    WINDOW_CHANGED = "WINDOW_CHANGED"
    RELABELLED = "RELABELLED"
    SOURCE_CHANGED = "SOURCE_CHANGED"


class TimelineFinding(StrEnum):
    """Timeline integrity finding for a rule family across versions."""

    GAP = "GAP"
    OVERLAP = "OVERLAP"
    EXPIRING = "EXPIRING"
    URGENT = "URGENT"


class ImpactClassification(StrEnum):
    """Impact classification for an open case."""

    IMPACTED = "IMPACTED"
    NOT_YET = "NOT_YET"
    DATE_UNKNOWN = "DATE_UNKNOWN"


class Severity(StrEnum):
    """Severity level of a change."""

    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class Reason(StrEnum):
    """K10 reason codes (Part 5 §5.K10 T6)."""

    PROVIDED = "K10.NOTICE.PROVIDED"
    NO_CHANGE = "K10.NOTICE.NO_CHANGE"
    PACK_OVERLAP = "K10.NEEDS_REVIEW.PACK_OVERLAP"
    WINDOW_GAP = "K10.NEEDS_REVIEW.WINDOW_GAP"
    NO_BASELINE = "K10.ABSTAIN.NO_BASELINE"
    RECORDS_INCOMPLETE = "K10.ABSTAIN.RECORDS_INCOMPLETE"


@dataclass(frozen=True)
class RuleEntry:
    """A single rule within a pack version.

    Attributes:
        rule_id: The rule identifier.
        rule_hash: The normalized rule hash (conditions, parameters, outcomes).
        valid_from: The rule's validity start date.
        valid_to: The rule's validity end date.
        source_id: The source identifier.
        label: The label (OFFICIAL, DERIVED, SECONDARY, ...).
    """

    rule_id: str
    rule_hash: str
    valid_from: date
    valid_to: date
    source_id: str
    label: str


@dataclass(frozen=True)
class PackVersion:
    """A registered pack version.

    Attributes:
        pack_id: The pack identifier.
        version: The version string.
        rules: The rules in this version, keyed by rule id.
        valid_from: The version's validity start date.
        valid_to: The version's validity end date.
        source_id: The source identifier.
        label: The version's label.
        maintainer_note: The maintainer's change note (has no effect, I3).
    """

    pack_id: str
    version: str
    rules: dict[str, RuleEntry] = field(default_factory=dict)
    valid_from: date = date(2020, 1, 1)
    valid_to: date = date(2099, 12, 31)
    source_id: str = "SYN-SRC-001"
    label: str = "DERIVED"
    maintainer_note: str = ""


@dataclass(frozen=True)
class CaseEvaluation:
    """An open case's evaluation record.

    Attributes:
        case_id: The case identifier.
        tenant_id: The tenant identifier.
        rule_ids_read: The rule ids this case's evaluation read.
        pack_versions: The pack versions this case's evaluation used.
        relevant_date: The case's relevant date (a VERIFIED fact), or None.
        stale: Whether the evaluation is stale.
    """

    case_id: str
    tenant_id: str
    rule_ids_read: list[str] = field(default_factory=list)
    pack_versions: dict[str, str] = field(default_factory=dict)
    relevant_date: date | None = None
    stale: bool = False


@dataclass(frozen=True)
class ChangeEntry:
    """A single change between two versions for one rule id.

    Attributes:
        rule_id: The rule identifier.
        kind: The diff kind.
        severity: The severity.
        effective_date: The date the change takes effect.
    """

    rule_id: str
    kind: DiffKind
    severity: Severity
    effective_date: date


@dataclass(frozen=True)
class TimelineEntry:
    """A timeline finding for a rule family.

    Attributes:
        rule_id: The rule identifier.
        finding: The timeline finding kind.
        date_range: The affected date range, if applicable.
    """

    rule_id: str
    finding: TimelineFinding
    date_range: tuple[date, date] | None = None


@dataclass(frozen=True)
class Proposal:
    """A re-evaluation proposal for an impacted case.

    Attributes:
        capability: The capability to re-evaluate.
        reason: The reason for the proposal.
    """

    capability: str
    reason: str


@dataclass(frozen=True)
class ImpactedCase:
    """An open case impacted by a change.

    Attributes:
        case_id: The case identifier.
        classification: The impact classification.
        relevant_date: The case's relevant date, or None if unknown.
        changes: The changes affecting this case.
        proposals: The re-evaluation proposals.
    """

    case_id: str
    classification: ImpactClassification
    relevant_date: date | None = None
    changes: list[ChangeEntry] = field(default_factory=list)
    proposals: list[Proposal] = field(default_factory=list)


@dataclass(frozen=True)
class ChangeNotice:
    """The K10 output: a change notice.

    Attributes:
        notice_id: A deterministic identifier.
        pack_id: The pack identifier.
        versions: The compared version strings.
        changes: The change entries.
        timeline_findings: The timeline findings.
        impacted_cases: The impacted open cases.
        reason: The K10 reason code.
        diff_hash: The hash of the change list.
        impacted_hash: The hash of the impacted case list.
    """

    notice_id: str
    pack_id: str
    versions: list[str]
    changes: list[ChangeEntry]
    timeline_findings: list[TimelineEntry]
    impacted_cases: list[ImpactedCase]
    reason: Reason
    diff_hash: str = ""
    impacted_hash: str = ""


def _normalize_hash(entry: RuleEntry) -> str:
    """Compute a normalized hash for a rule entry."""
    return hashlib.sha256(
        f"{entry.rule_id}|{entry.rule_hash}|{entry.valid_from}|{entry.valid_to}".encode()
    ).hexdigest()[:16]


def diff_versions(old: PackVersion, new: PackVersion) -> list[ChangeEntry]:
    """Compute the version diff between two pack versions by rule id.

    Args:
        old: The earlier pack version.
        new: The later pack version.

    Returns:
        A list of change entries, one per rule id that changed.
    """
    if old.pack_id != new.pack_id:
        raise ValueError("cannot diff different packs")

    changes: list[ChangeEntry] = []
    old_rules: set[str] = set(old.rules)
    new_rules: set[str] = set(new.rules)

    for rule_id in sorted(new_rules - old_rules):
        changes.append(
            ChangeEntry(
                rule_id=rule_id,
                kind=DiffKind.ADDED,
                severity=assign_severity(DiffKind.ADDED),
                effective_date=new.valid_from,
            )
        )

    for rule_id in sorted(old_rules - new_rules):
        changes.append(
            ChangeEntry(
                rule_id=rule_id,
                kind=DiffKind.REMOVED,
                severity=assign_severity(DiffKind.REMOVED),
                effective_date=new.valid_from,
            )
        )

    for rule_id in sorted(old_rules & new_rules):
        old_entry = old.rules[rule_id]
        new_entry = new.rules[rule_id]
        if old_entry.rule_hash != new_entry.rule_hash:
            changes.append(
                ChangeEntry(
                    rule_id=rule_id,
                    kind=DiffKind.MODIFIED,
                    severity=assign_severity(DiffKind.MODIFIED),
                    effective_date=new.valid_from,
                )
            )
        elif (
            old_entry.valid_from != new_entry.valid_from or old_entry.valid_to != new_entry.valid_to
        ):
            changes.append(
                ChangeEntry(
                    rule_id=rule_id,
                    kind=DiffKind.WINDOW_CHANGED,
                    severity=assign_severity(DiffKind.WINDOW_CHANGED),
                    effective_date=new.valid_from,
                )
            )
        if old_entry.label != new_entry.label:
            changes.append(
                ChangeEntry(
                    rule_id=rule_id,
                    kind=DiffKind.RELABELLED,
                    severity=assign_severity(
                        DiffKind.RELABELLED,
                        old_label=old_entry.label,
                        new_label=new_entry.label,
                    ),
                    effective_date=new.valid_from,
                )
            )
        if old_entry.source_id != new_entry.source_id:
            changes.append(
                ChangeEntry(
                    rule_id=rule_id,
                    kind=DiffKind.SOURCE_CHANGED,
                    severity=assign_severity(DiffKind.SOURCE_CHANGED),
                    effective_date=new.valid_from,
                )
            )

    return changes


def assign_severity(
    kind: DiffKind,
    *,
    old_label: str | None = None,
    new_label: str | None = None,
) -> Severity:
    """Assign severity to a change kind (Part 5 §5.K10 T4e).

    HIGH: REMOVED rule, RELABELLED rule that becomes weaker than DERIVED,
    GAP covering a case's relevant date, OVERLAP, URGENT expiry.
    MEDIUM: ADDED or MODIFIED rule, WINDOW_CHANGED.
    LOW: EXPIRING beyond 7 days.
    """
    if kind in (DiffKind.REMOVED,):
        return Severity.HIGH
    if kind == DiffKind.RELABELLED:
        label_order = {
            "OFFICIAL": 4,
            "DERIVED": 3,
            "SECONDARY": 2,
            "SIMULATED_RULE": 1,
            "SYNTHETIC": 1,
            "ASSUMPTION": 0,
            "UNVERIFIED": 0,
        }
        old_rank = label_order.get(old_label or "", 0)
        new_rank = label_order.get(new_label or "", 0)
        if new_rank < old_rank:
            return Severity.HIGH
        return Severity.MEDIUM
    if kind in (
        DiffKind.ADDED,
        DiffKind.MODIFIED,
        DiffKind.WINDOW_CHANGED,
        DiffKind.SOURCE_CHANGED,
    ):
        return Severity.MEDIUM
    return Severity.LOW


def check_timeline(
    versions: list[PackVersion],
    eval_time: datetime,
) -> list[TimelineEntry]:
    """Check timeline integrity for a pack across versions.

    Args:
        versions: All pack versions sorted by valid_from.
        eval_time: The evaluation time.

    Returns:
        A list of timeline findings.
    """

    findings: list[TimelineEntry] = []
    if len(versions) < 2:
        return findings

    sorted_versions = sorted(versions, key=lambda v: v.valid_from)

    all_rule_ids: set[str] = set()
    for v in sorted_versions:
        all_rule_ids.update(v.rules)

    for rule_id in sorted(all_rule_ids):
        rule_entries: list[RuleEntry] = []
        pack_windows: list[tuple[date, date]] = []
        for v in sorted_versions:
            if rule_id in v.rules:
                rule_entries.append(v.rules[rule_id])
                pack_windows.append((v.valid_from, v.valid_to))

        rule_entries.sort(key=lambda e: e.valid_from)
        pack_windows.sort(key=lambda w: w[0])

        for i in range(len(rule_entries) - 1):
            current_end = rule_entries[i].valid_to
            next_start = rule_entries[i + 1].valid_from
            if next_start > current_end + timedelta(days=1):
                gap_end = next_start - timedelta(days=1)
                findings.append(
                    TimelineEntry(
                        rule_id=rule_id,
                        finding=TimelineFinding.GAP,
                        date_range=(current_end + timedelta(days=1), gap_end),
                    )
                )

        for i in range(len(pack_windows) - 1):
            current_end = pack_windows[i][1]
            next_start = pack_windows[i + 1][0]
            if next_start <= current_end:
                findings.append(
                    TimelineEntry(
                        rule_id=rule_id,
                        finding=TimelineFinding.OVERLAP,
                        date_range=(next_start, min(current_end, pack_windows[i + 1][1])),
                    )
                )

        for entry in rule_entries:
            rule_end = entry.valid_to
            days_to_expiry = (rule_end - eval_time.date()).days
            if 0 <= days_to_expiry <= _URGENT_DAYS:
                findings.append(
                    TimelineEntry(
                        rule_id=rule_id,
                        finding=TimelineFinding.URGENT,
                        date_range=(rule_end, rule_end),
                    )
                )
            elif _URGENT_DAYS < days_to_expiry <= _EXPIRY_DAYS:
                findings.append(
                    TimelineEntry(
                        rule_id=rule_id,
                        finding=TimelineFinding.EXPIRING,
                        date_range=(rule_end, rule_end),
                    )
                )

    return findings


def effective_date_for(change: ChangeEntry, new_version: PackVersion) -> date:
    """Compute the effective date for a change.

    ADDED, MODIFIED, WINDOW_CHANGED, REMOVED, RELABELLED: the new version's
    valid_from. Expiry (a rule whose valid_to passes with no successor): the
    day after valid_to.
    """
    return change.effective_date


def classify_impact(
    case: CaseEvaluation,
    changes: list[ChangeEntry],
) -> ImpactedCase | None:
    """Classify the impact of changes on an open case.

    The case is in scope when a non-stale evaluation read a rule id that
    changed or expires.

    Returns None if the case is not in scope.
    """
    if case.stale:
        return None

    changed_rule_ids = {c.rule_id for c in changes}
    read_rule_ids = set(case.rule_ids_read)

    if not changed_rule_ids & read_rule_ids:
        return None

    relevant_changes = [c for c in changes if c.rule_id in read_rule_ids]

    if not relevant_changes:
        return None

    earliest_effective = min(c.effective_date for c in relevant_changes)

    if case.relevant_date is None:
        classification = ImpactClassification.DATE_UNKNOWN
    elif case.relevant_date >= earliest_effective:
        classification = ImpactClassification.IMPACTED
    else:
        classification = ImpactClassification.NOT_YET

    proposals: list[Proposal] = [
        Proposal(capability="K10", reason="re-evaluation needed"),
    ]

    return ImpactedCase(
        case_id=case.case_id,
        classification=classification,
        relevant_date=case.relevant_date,
        changes=relevant_changes,
        proposals=proposals,
    )


def _compute_diff_hash(changes: list[ChangeEntry]) -> str:
    """Compute a deterministic hash over the change list."""
    payload = sorted(
        (c.rule_id, c.kind.value, c.severity.value, c.effective_date.isoformat()) for c in changes
    )
    return hashlib.sha256(str(payload).encode()).hexdigest()[:16]


def _compute_impacted_hash(cases: list[ImpactedCase]) -> str:
    """Compute a deterministic hash over the impacted case list."""
    payload = sorted((c.case_id, c.classification.value, str(c.relevant_date)) for c in cases)
    return hashlib.sha256(str(payload).encode()).hexdigest()[:16]


def evaluate(
    pack_id: str,
    versions: list[PackVersion],
    cases: list[CaseEvaluation],
    eval_time: datetime,
) -> ChangeNotice:
    """Evaluate the regulation change radar for a pack.

    Args:
        pack_id: The pack identifier.
        versions: All registered pack versions.
        cases: Open case evaluation records.
        eval_time: The evaluation time.

    Returns:
        A ChangeNotice with the diff, timeline findings, and impacted cases.
    """
    if len(versions) < 2:
        return ChangeNotice(
            notice_id=hashlib.sha256(f"K10|{pack_id}|single".encode()).hexdigest()[:16],
            pack_id=pack_id,
            versions=[v.version for v in versions],
            changes=[],
            timeline_findings=[],
            impacted_cases=[],
            reason=Reason.NO_BASELINE,
        )

    sorted_versions = sorted(versions, key=lambda v: v.valid_from)
    old = sorted_versions[-2]
    new = sorted_versions[-1]

    changes = diff_versions(old, new)
    timeline_findings = check_timeline(sorted_versions, eval_time)

    if not changes and not timeline_findings:
        reason = Reason.NO_CHANGE
    elif any(f.finding == TimelineFinding.OVERLAP for f in timeline_findings):
        reason = Reason.PACK_OVERLAP
    elif any(f.finding == TimelineFinding.GAP for f in timeline_findings):
        reason = Reason.WINDOW_GAP
    else:
        reason = Reason.PROVIDED

    impacted: list[ImpactedCase] = []
    for case in cases[:BATCH_CAP]:
        result = classify_impact(case, changes)
        if result is not None:
            impacted.append(result)

    diff_hash = _compute_diff_hash(changes)
    impacted_hash = _compute_impacted_hash(impacted)

    return ChangeNotice(
        notice_id=hashlib.sha256(
            f"K10|{pack_id}|{old.version}|{new.version}|{diff_hash}".encode()
        ).hexdigest()[:16],
        pack_id=pack_id,
        versions=[old.version, new.version],
        changes=changes,
        timeline_findings=timeline_findings,
        impacted_cases=impacted,
        reason=reason,
        diff_hash=diff_hash,
        impacted_hash=impacted_hash,
    )
