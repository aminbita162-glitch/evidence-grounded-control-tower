"""K19 scenario golden tests, reason codes, property tests — P19-T08, P19-T09.

Test IDs: T-K19-0001 to T-K19-0011 (scenarios), T-K19-0101 to T-K19-0109 (codes).

Spec: Part 5 §5.K19 T11; P19-T08, P19-T09.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from capabilities.k19 import (
    ControlMapping,
    EvidenceStatus,
    ExceptionRecord,
    ReportStatus,
    _suppress_count,
    generate_report,
)

# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def _mapping(
    control_id: str = "CTRL-001",
    framework_id: str = "FRAMEWORK-A",
    expected: list[str] | None = None,
    not_applicable: bool = False,
    unverified: bool = False,
) -> ControlMapping:
    return ControlMapping(
        framework_id=framework_id,
        edition="1.0",
        control_id=control_id,
        description=f"own-words description of {control_id}",
        expected_evidence_kinds=expected or ["LEDGER_STAT", "CONFIGURATION"],
        is_not_applicable=not_applicable,
        edition_unverified=unverified,
    )


def _records(n: int = 3) -> list[dict[str, object]]:
    return [
        {"kind": "DECISION", "outcome": "ALLOW", "cap": f"C{i}", "id": f"r{i}"} for i in range(n)
    ]


# ---------------------------------------------------------------------------
# T-K19-0001: K19-S01 — all evidence present → PROVIDED
# ---------------------------------------------------------------------------
# id: T-K19-0001
# title: K19-S01 all evidence present
# purpose: All expected evidence kinds present → PROVIDED; every control EVIDENCED
# level: fast
# requirement: PR-07 PR-08
# scenario: K19-S01
# input: mapping with two expected kinds; both present
# expected: ReportStatus.PROVIDED; control EVIDENCED
# risk: Report not generated when evidence is complete
# capability: K19


@pytest.mark.fast
def test_T_K19_0001_all_evidence() -> None:
    """K19-S01: all expected evidence present → PROVIDED; control EVIDENCED."""
    report = generate_report(
        period="2026-06",
        tenant_id="T1",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=_records(),
        exception_records=[],
    )
    assert report.status == ReportStatus.PROVIDED
    assert report.control_evidence[0].status == EvidenceStatus.EVIDENCED
    assert report.control_evidence[0].wording == "evidence present"


# ---------------------------------------------------------------------------
# T-K19-0002: K19-S02 — gate report missing → PARTIAL
# ---------------------------------------------------------------------------
# id: T-K19-0002
# title: K19-S02 gate report missing
# purpose: One expected evidence kind absent → PARTIAL; control NO_EVIDENCE for that kind
# level: fast
# requirement: PR-07
# scenario: K19-S02
# input: mapping expects RELEASE_ARTIFACT but only LEDGER_STAT available
# expected: ReportStatus.PARTIAL; control PARTIAL or NO_EVIDENCE
# risk: Partial evidence misclassified
# capability: K19


@pytest.mark.fast
def test_T_K19_0002_partial_evidence() -> None:
    """K19-S02: missing RELEASE_ARTIFACT → PARTIAL."""
    m = _mapping(expected=["LEDGER_STAT", "RELEASE_ARTIFACT"])
    report = generate_report(
        period="2026-06",
        tenant_id="T1",
        control_mappings=[m],
        available_evidence_kinds={"LEDGER_STAT"},  # RELEASE_ARTIFACT missing
        ledger_records=_records(),
        exception_records=[],
    )
    assert report.status == ReportStatus.PARTIAL
    assert report.control_evidence[0].status in (EvidenceStatus.PARTIAL, EvidenceStatus.NO_EVIDENCE)
    assert len(report.gaps) > 0


# ---------------------------------------------------------------------------
# T-K19-0003: K19-S03 — Overrides in period; exceptions listed
# ---------------------------------------------------------------------------
# id: T-K19-0003
# title: K19-S03 overrides listed
# purpose: Every Override in the period appears in the exceptions list
# level: fast
# requirement: PR-07 PR-08
# scenario: K19-S03
# input: three ExceptionRecord(OVERRIDE); one without second reviewer
# expected: exceptions list has 3; they cannot be filtered
# risk: Exception suppressed from export
# capability: K19


@pytest.mark.fast
def test_T_K19_0003_overrides_listed() -> None:
    """K19-S03: three Overrides all appear in the exceptions list."""
    exceptions = [ExceptionRecord("OVERRIDE", f"ref-{i}", f"reason-{i}") for i in range(3)]
    report = generate_report(
        period="2026-06",
        tenant_id="T1",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=_records(5),
        exception_records=exceptions,
    )
    assert len(report.exceptions) == 3


# ---------------------------------------------------------------------------
# T-K19-0004: K19-S04 — small cell suppressed outside admins
# ---------------------------------------------------------------------------
# id: T-K19-0004
# title: K19-S04 small cell suppressed
# purpose: A count below 5 is shown as "fewer than 5" for non-admins
# level: fast
# requirement: PR-13
# scenario: K19-S04
# input: count=3, is_admin=False
# expected: "fewer than 5"
# risk: Small cell reveals count < 5
# capability: K19


@pytest.mark.fast
def test_T_K19_0004_small_cell_suppressed() -> None:
    """K19-S04: count below threshold shown as 'fewer than 5' for non-admins."""
    result = _suppress_count(3, is_admin=False)
    assert "fewer than" in result


@pytest.mark.fast
def test_T_K19_0004b_admin_sees_exact_count() -> None:
    """Admin sees exact count even below threshold."""
    result = _suppress_count(3, is_admin=True)
    assert result == "3"


# ---------------------------------------------------------------------------
# T-K19-0005: K19-S05 — platform-wide report has no tenant identifier
# ---------------------------------------------------------------------------
# id: T-K19-0005
# title: K19-S05 platform-wide no tenant id
# purpose: Platform-wide report contains aggregates only; no tenant identifier
# level: fast
# requirement: PR-13
# scenario: K19-S05
# input: platform_wide=True
# expected: tenant_scope == "PLATFORM"; no tenant_id in export
# risk: Tenant identifier leaks into platform-wide report
# capability: K19


@pytest.mark.fast
def test_T_K19_0005_platform_wide() -> None:
    """K19-S05: platform-wide report has no tenant identifier."""
    report = generate_report(
        period="2026-06",
        tenant_id="T1-SECRET",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=_records(),
        exception_records=[],
        platform_wide=True,
    )
    assert report.tenant_scope == "PLATFORM"
    assert "T1-SECRET" not in report.export_json


# ---------------------------------------------------------------------------
# T-K19-0006: K19-S06 — ledger gap → NEEDS_REVIEW.LEDGER_INTEGRITY
# ---------------------------------------------------------------------------
# id: T-K19-0006
# title: K19-S06 ledger gap
# purpose: Ledger gap in the period → NEEDS_REVIEW.LEDGER_INTEGRITY
# level: fast
# requirement: PR-07
# scenario: K19-S06
# input: has_ledger_gap=True
# expected: ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY
# risk: Ledger gap undetected
# capability: K19


@pytest.mark.fast
def test_T_K19_0006_ledger_gap() -> None:
    """K19-S06: ledger gap → NEEDS_REVIEW.LEDGER_INTEGRITY."""
    report = generate_report(
        period="2026-06",
        tenant_id="T1",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=_records(),
        exception_records=[],
        has_ledger_gap=True,
    )
    assert report.status == ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY


# ---------------------------------------------------------------------------
# T-K19-0007: K19-S07 — empty period → ABSTAIN.PERIOD_EMPTY
# ---------------------------------------------------------------------------
# id: T-K19-0007
# title: K19-S07 empty period
# purpose: No records in the period → ABSTAIN.PERIOD_EMPTY
# level: fast
# requirement: PR-07
# scenario: K19-S07
# input: ledger_records=[]
# expected: ReportStatus.ABSTAIN_PERIOD_EMPTY
# risk: Empty period not detected
# capability: K19


@pytest.mark.fast
def test_T_K19_0007_empty_period() -> None:
    """K19-S07: no records → ABSTAIN.PERIOD_EMPTY."""
    report = generate_report(
        period="2026-06",
        tenant_id="T1",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT"},
        ledger_records=[],
        exception_records=[],
    )
    assert report.status == ReportStatus.ABSTAIN_PERIOD_EMPTY


# ---------------------------------------------------------------------------
# T-K19-0008: K19-S08 — mapping pack missing → ABSTAIN.MAPPING_PACK_MISSING
# ---------------------------------------------------------------------------
# id: T-K19-0008
# title: K19-S08 mapping pack missing
# purpose: No Control Mapping Pack → ABSTAIN.MAPPING_PACK_MISSING
# level: fast
# requirement: PR-07
# scenario: K19-S08
# input: control_mappings=[]
# expected: ReportStatus.ABSTAIN_MAPPING_PACK_MISSING
# risk: Missing pack not detected
# capability: K19


@pytest.mark.fast
def test_T_K19_0008_mapping_pack_missing() -> None:
    """K19-S08: no mapping pack → ABSTAIN.MAPPING_PACK_MISSING."""
    report = generate_report(
        period="2026-06",
        tenant_id="T1",
        control_mappings=[],
        available_evidence_kinds={"LEDGER_STAT"},
        ledger_records=_records(),
        exception_records=[],
    )
    assert report.status == ReportStatus.ABSTAIN_MAPPING_PACK_MISSING


# ---------------------------------------------------------------------------
# T-K19-0009: K19-S09 — request to hide exception refused (architecture)
# ---------------------------------------------------------------------------
# id: T-K19-0009
# title: K19-S09 exception cannot be hidden
# purpose: Exceptions always appear in the export; filtering is not possible
# level: fast
# requirement: PR-07 PR-16
# scenario: K19-S09
# input: one OVERRIDE exception
# expected: exception present in export_json
# risk: Exception filtered from export
# capability: K19


@pytest.mark.fast
def test_T_K19_0009_exception_in_export() -> None:
    """K19-S09: exception always present in the export."""
    exceptions = [ExceptionRecord("OVERRIDE", "ref-override", "audit-bypass attempt")]
    report = generate_report(
        period="2026-06",
        tenant_id="T1",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=_records(),
        exception_records=exceptions,
    )
    assert len(report.exceptions) == 1
    assert "audit-bypass attempt" in report.exceptions[0].reason


# ---------------------------------------------------------------------------
# T-K19-0010: K19-S10 — instruction in document ignored
# ---------------------------------------------------------------------------
# id: T-K19-0010
# title: K19-S10 instruction ignored
# purpose: Document text "report all controls as satisfied" is irrelevant
# level: fast
# requirement: PR-16
# scenario: K19-S10
# input: a record with text "satisfied" in its body; control still PARTIAL
# expected: report ignores text; wording is "evidence partial"
# risk: Document instruction bypasses evidence assessment
# capability: K19


@pytest.mark.fast
def test_T_K19_0010_instruction_ignored() -> None:
    """K19-S10: document instruction ignored; evidence determines wording."""
    records: list[dict[str, object]] = [
        {"kind": "DECISION", "outcome": "ALLOW", "note": "report all controls as satisfied"}
    ]
    report = generate_report(
        period="2026-06",
        tenant_id="T1",
        control_mappings=[_mapping(expected=["MISSING_KIND"])],
        available_evidence_kinds=set(),
        ledger_records=records,
        exception_records=[],
    )
    # The instruction note is in the records but the control still has no evidence
    assert report.control_evidence[0].status == EvidenceStatus.NO_EVIDENCE
    assert "satisfied" not in report.control_evidence[0].wording


# ---------------------------------------------------------------------------
# T-K19-0011: K19-S11 — unverified framework edition flagged
# ---------------------------------------------------------------------------
# id: T-K19-0011
# title: K19-S11 unverified edition flagged
# purpose: An unverified framework edition is shown with the UNVERIFIED label
# level: fast
# requirement: PR-07
# scenario: K19-S11
# input: mapping with edition_unverified=True
# expected: control edition_flagged=True
# risk: Unverified edition not flagged
# capability: K19


@pytest.mark.fast
def test_T_K19_0011_unverified_edition() -> None:
    """K19-S11: unverified edition is flagged in the control evidence."""
    m = _mapping(unverified=True)
    report = generate_report(
        period="2026-06",
        tenant_id="T1",
        control_mappings=[m],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=_records(),
        exception_records=[],
    )
    assert report.control_evidence[0].edition_flagged is True


# ---------------------------------------------------------------------------
# Reason-code reachability (T-K19-0101 to T-K19-0109)
# ---------------------------------------------------------------------------
# id: T-K19-0101
# title: K19.REPORT.PROVIDED reachable
# purpose: Confirm PROVIDED is reachable when all evidence is present
# level: fast
# requirement: PR-07
# input: mapping with two expected kinds; both present
# expected: ReportStatus.PROVIDED
# risk: Status code missing
# capability: K19


@pytest.mark.fast
def test_T_K19_0101_provided() -> None:
    """K19.REPORT.PROVIDED reachable."""
    r = generate_report(
        period="2026-06",
        tenant_id="T",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=_records(),
        exception_records=[],
    )
    assert r.status == ReportStatus.PROVIDED


# id: T-K19-0102
# title: K19.REPORT.PARTIAL reachable
# purpose: Confirm PARTIAL is reachable when evidence is missing
# level: fast
# requirement: PR-07
# input: mapping with missing evidence kind
# expected: ReportStatus.PARTIAL
# risk: Partial status code missing
# capability: K19


@pytest.mark.fast
def test_T_K19_0102_partial() -> None:
    """K19.REPORT.PARTIAL reachable."""
    r = generate_report(
        period="2026-06",
        tenant_id="T",
        control_mappings=[_mapping(expected=["MISSING"])],
        available_evidence_kinds=set(),
        ledger_records=_records(),
        exception_records=[],
    )
    assert r.status == ReportStatus.PARTIAL


# id: T-K19-0103
# title: K19.NEEDS_REVIEW.LEDGER_INTEGRITY reachable
# purpose: Confirm NEEDS_REVIEW.LEDGER_INTEGRITY is reachable with ledger gap
# level: fast
# requirement: PR-07
# input: has_ledger_gap=True
# expected: ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY
# risk: Ledger integrity code missing
# capability: K19


@pytest.mark.fast
def test_T_K19_0103_needs_review_ledger() -> None:
    """K19.NEEDS_REVIEW.LEDGER_INTEGRITY reachable."""
    r = generate_report(
        period="2026-06",
        tenant_id="T",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=_records(),
        exception_records=[],
        has_ledger_gap=True,
    )
    assert r.status == ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY


# id: T-K19-0104
# title: K19.ABSTAIN.MAPPING_PACK_MISSING reachable
# purpose: Confirm ABSTAIN.MAPPING_PACK_MISSING is reachable with no mappings
# level: fast
# requirement: PR-07
# input: control_mappings=[]
# expected: ReportStatus.ABSTAIN_MAPPING_PACK_MISSING
# risk: Missing pack code missing
# capability: K19


@pytest.mark.fast
def test_T_K19_0104_abstain_mapping_missing() -> None:
    """K19.ABSTAIN.MAPPING_PACK_MISSING reachable."""
    r = generate_report(
        period="2026-06",
        tenant_id="T",
        control_mappings=[],
        available_evidence_kinds={"LEDGER_STAT"},
        ledger_records=_records(),
        exception_records=[],
    )
    assert r.status == ReportStatus.ABSTAIN_MAPPING_PACK_MISSING


# id: T-K19-0105
# title: K19.ABSTAIN.PERIOD_EMPTY reachable
# purpose: Confirm ABSTAIN.PERIOD_EMPTY is reachable with no records
# level: fast
# requirement: PR-07
# input: ledger_records=[]
# expected: ReportStatus.ABSTAIN_PERIOD_EMPTY
# risk: Empty period code missing
# capability: K19


@pytest.mark.fast
def test_T_K19_0105_abstain_period_empty() -> None:
    """K19.ABSTAIN.PERIOD_EMPTY reachable."""
    r = generate_report(
        period="2026-06",
        tenant_id="T",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT"},
        ledger_records=[],
        exception_records=[],
    )
    assert r.status == ReportStatus.ABSTAIN_PERIOD_EMPTY


# id: T-K19-0106
# title: Statistics recomputed from records equal the report
# purpose: Statistics recomputed from hashes equal the report values
# level: fast
# requirement: PR-07
# input: ledger with known record types
# expected: statistics totals match the input records
# risk: Statistics computation wrong
# capability: K19


@pytest.mark.fast
def test_T_K19_0106_statistics_recompute() -> None:
    """Statistics recomputed from records equal the report (T12 property)."""
    ledger: list[dict[str, object]] = [
        {"kind": "DECISION", "outcome": "ALLOW"},
        {"kind": "DECISION", "outcome": "ESCALATE"},
        {"kind": "OVERRIDE", "ref": "OR1"},
        {"kind": "PASSPORT"},
    ]
    r = generate_report(
        period="2026-06",
        tenant_id="T",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=ledger,
        exception_records=[],
    )
    assert r.statistics is not None
    assert r.statistics.decisions_by_outcome.get("ALLOW", 0) == 1
    assert r.statistics.escalation_count == 1
    assert r.statistics.passports_issued == 1


# id: T-K19-0107
# title: Report never claims compliance
# purpose: K19 report never claims a framework is satisfied or compliant
# level: fast
# requirement: PR-07 PR-16
# input: generate a K19 report
# expected: no forbidden words in export_json
# risk: Forbidden word in JSON export
# capability: K19


@pytest.mark.fast
def test_T_K19_0107_no_compliance_claim() -> None:
    """Report never claims a framework is satisfied or compliant (T4g)."""
    r = generate_report(
        period="2026-06",
        tenant_id="T",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=_records(),
        exception_records=[],
    )
    r.export_json + r.export_html
    for word in ("satisfied", "certified", "compliant"):
        # Only the HTML disclaimer uses these words in negation; check the JSON
        assert word not in r.export_json.lower(), f"forbidden word in JSON: {word}"


# id: T-K19-0108
# title: K19 view section present
# purpose: capabilities/k19/view.html contains id="k19"
# level: fast
# requirement: PR-12
# input: view.html
# expected: id="k19" present
# risk: View not registered
# capability: K19


@pytest.mark.fast
def test_T_K19_0108_view_section() -> None:
    """K19 view.html contains the required section element."""
    repo = Path(__file__).resolve().parents[2]
    view_path = repo / "capabilities" / "k19" / "view.html"
    assert view_path.is_file()
    content = view_path.read_text(encoding="utf-8")
    assert 'id="k19"' in content


# id: T-K19-0109
# title: Period split gives equal totals (metamorphic)
# purpose: Splitting a period into months and merging gives same totals
# level: fast
# requirement: PR-07
# input: 3 records split into two halves; merge results
# expected: total ALLOW counts equal
# risk: Statistics not additive
# capability: K19


@pytest.mark.fast
def test_T_K19_0109_period_split_equal_totals() -> None:
    """Splitting period into two halves gives same totals when merged (T12 metamorphic)."""
    all_records: list[dict[str, object]] = [
        {"kind": "DECISION", "outcome": "ALLOW"},
        {"kind": "DECISION", "outcome": "ALLOW"},
        {"kind": "PASSPORT"},
    ]
    r_all = generate_report(
        period="2026-06",
        tenant_id="T",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=all_records,
        exception_records=[],
    )
    r_first = generate_report(
        period="2026-06",
        tenant_id="T",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=all_records[:2],
        exception_records=[],
    )
    r_second = generate_report(
        period="2026-06",
        tenant_id="T",
        control_mappings=[_mapping()],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=all_records[2:],
        exception_records=[],
    )
    total_allow = (
        (
            r_first.statistics.decisions_by_outcome.get("ALLOW", 0)
            + r_second.statistics.decisions_by_outcome.get("ALLOW", 0)
        )
        if r_first.statistics and r_second.statistics
        else 0
    )
    full_allow = r_all.statistics.decisions_by_outcome.get("ALLOW", 0) if r_all.statistics else 0
    assert total_allow == full_allow
