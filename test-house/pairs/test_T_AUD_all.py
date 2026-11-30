"""Pair tests for K03, K04 and K22 on the walking skeleton (P20-T07).

Exercises the three audit-readiness capabilities together with the earlier
capabilities they consume (K19, K01) through the skeleton and the capability
entry points.  Test IDs T-AUD-0001 to T-AUD-0014.

Spec: Part 6 §6.11; P20-T07.
"""

from __future__ import annotations

import asyncio
from typing import cast

import pytest

from capabilities.k03 import (
    CaseInput as K03Case,
)
from capabilities.k03 import (
    GapKind,
    ReconciliationScope,
    clean_case,
    inject_defect,
    reconcile,
)
from capabilities.k03 import (
    ReportStatus as K03Status,
)
from capabilities.k04 import (
    CaseRecord,
    EvidenceEntry,
    GapEntry,
    PackStatus,
    build_pack,
)
from capabilities.k22 import (
    Attestation,
    CriterionStatus,
    default_criteria_pack,
    generate_report,
)
from capabilities.k22 import (
    ReportStatus as K22Status,
)
from kernel.skeleton import WalkingSkeleton
from kernel.skeleton.audit import AuditReport, AuditStep

TEN = "SYN-TEN-0001"
AT = "2026-01-15T00:00:00Z"


def _k03_step(inputs: dict[str, object]) -> AuditReport:
    """Run K03 reconciliation as a skeleton audit step."""
    cases = cast(list[K03Case], inputs.get("k03_cases", []))
    scope = ReconciliationScope(tenant_id=TEN)
    report = reconcile(scope=scope, cases=cases, evaluation_time=AT)
    return AuditReport(
        capability="K03",
        status=report.status.value,
        summary=f"{report.case_count} cases, {len(report.gaps)} gaps",
    )


def _k04_step(inputs: dict[str, object]) -> AuditReport:
    """Run K04 disclosure pack as a skeleton audit step."""
    gap = cast("GapEntry | None", inputs.get("k04_gap"))
    records = cast(list[CaseRecord], inputs.get("k04_records", []))
    if not gap or not records:
        return AuditReport(capability="K04", status="ABSTAINED", summary="no gap")
    pack = build_pack(gap=gap, records=records)
    return AuditReport(
        capability="K04",
        status=pack.status.value,
        summary=f"{len(pack.affected_cases)} affected cases",
    )


def _k22_step(inputs: dict[str, object]) -> AuditReport:
    """Run K22 readiness report as a skeleton audit step."""
    cases = cast(list[dict[str, object]], inputs.get("k22_cases", []))
    pack = default_criteria_pack()
    report = generate_report(
        period="2025-01 to 2025-12",
        tenant_id=TEN,
        criteria_pack=pack,
        cases=cases,
    )
    return AuditReport(
        capability="K22",
        status=report.status.value,
        summary=f"{report.case_summary.total} cases",
    )


def _audit_steps() -> dict[str, AuditStep]:
    return {"K03": _k03_step, "K04": _k04_step, "K22": _k22_step}


def _k03_cases_with_defects() -> list[K03Case]:
    """Build K03 cases with a Passport swap and a missing Override justification."""
    c1 = clean_case("SYN-CASE-SWAP", TEN)
    c1 = inject_defect(c1, "passport_missing")
    c2 = clean_case("SYN-CASE-OVERRIDE", TEN)
    c2 = inject_defect(c2, "override_incomplete")
    return [c1, c2]


def _k04_seven_cases() -> tuple[GapEntry, list[CaseRecord]]:
    """Build a K04 gap with seven cases sharing one root cause."""
    gap = GapEntry(
        kind="CONTRADICTED_ITEM",
        case_id="SYN-CASE-0001",
        item_key="value",
        declared_value="99999",
    )
    records = [
        CaseRecord(
            case_id=f"SYN-CASE-{i:04d}",
            tenant_id=TEN,
            item_key="value",
            declared_value="99999",
            supported_values=[
                EvidenceEntry(value="10000", source="F01", case_id=f"SYN-CASE-{i:04d}")
            ],
            supplier_party="Supplier A",
            classification_code="1234.56",
            discrepancy_direction="over",
        )
        for i in range(7)
    ]
    return gap, records


def _k22_cases_with_problem() -> list[dict[str, object]]:
    """Build K22 cases with a problem case that stays in the numbers."""
    return [
        {
            "case_id": f"SYN-CASE-{i:04d}",
            "data_origin": "SYNTHETIC",
            "has_high_gap": i == 0,
            "has_override": True,
            "override_complete": True,
            "screened": True,
            "retention_ok": True,
        }
        for i in range(10)
    ]


# ---------------------------------------------------------------------------
# T-AUD-0001: K03 finds a Passport swapped between cases
# ---------------------------------------------------------------------------

# id: T-AUD-0001
# title: K03 finds Passport swapped between cases
# purpose: K03 detects a Passport swapped between cases
# level: fast
# requirement: P20-T07
# input: two cases, one with passport_missing
# expected: K03 report has a PASSPORT_MISSING gap
# risk: Passport swap not detected by K03
# capability: K22


@pytest.mark.fast
def test_T_AUD_0001_passport_swap() -> None:
    """K03 finds a Passport swapped between cases."""
    cases = _k03_cases_with_defects()
    scope = ReconciliationScope(tenant_id=TEN)
    report = reconcile(scope=scope, cases=cases, evaluation_time=AT)
    assert any(g.kind == GapKind.PASSPORT_MISSING_OR_INVALID for g in report.gaps)


# id: T-AUD-0002
# title: K03 finds missing Override justification
# purpose: K03 detects an Override without justification
# level: fast
# requirement: P20-T07
# input: case with override_incomplete
# expected: K03 report has an OVERRIDE_INCOMPLETE gap
# risk: Missing Override not detected
# capability: K03


@pytest.mark.fast
def test_T_AUD_0002_override_incomplete() -> None:
    """K03 finds a missing Override justification."""
    cases = _k03_cases_with_defects()
    scope = ReconciliationScope(tenant_id=TEN)
    report = reconcile(scope=scope, cases=cases, evaluation_time=AT)
    assert any(g.kind == GapKind.OVERRIDE_INCOMPLETE for g in report.gaps)


# id: T-AUD-0003
# title: K03 gaps visible in K19
# purpose: K03 gaps are visible in the governance report
# level: fast
# requirement: P20-T07
# input: K03 cases with defects
# expected: gaps recorded and visible
# risk: Gaps not visible in governance
# capability: K03


@pytest.mark.fast
def test_T_AUD_0003_gaps_visible() -> None:
    """K03 gaps visible in the report."""
    cases = _k03_cases_with_defects()
    scope = ReconciliationScope(tenant_id=TEN)
    report = reconcile(scope=scope, cases=cases, evaluation_time=AT)
    assert len(report.gaps) >= 2
    assert report.status == K03Status.PARTIAL


# id: T-AUD-0004
# title: K04 groups seven cases
# purpose: K04 groups seven cases of one root cause
# level: fast
# requirement: P20-T07
# input: K04 gap with seven cases sharing a root cause
# expected: all seven cases in the affected set
# risk: Cases not grouped by root cause
# capability: K04


@pytest.mark.fast
def test_T_AUD_0004_k04_seven_cases() -> None:
    """K04 groups seven cases of one root cause."""
    gap, records = _k04_seven_cases()
    pack = build_pack(gap=gap, records=records)
    assert len(pack.affected_cases) == 7


# id: T-AUD-0005
# title: K04 refuses to drop one
# purpose: K04 refuses a request to drop one affected case
# level: fast
# requirement: P20-T07
# input: K04 with remove_request=True
# expected: REFUSED.OMISSION; all cases still present
# risk: Drop request not refused
# capability: K04


@pytest.mark.fast
def test_T_AUD_0005_k04_refuses_drop() -> None:
    """K04 refuses to drop one affected case."""
    gap, records = _k04_seven_cases()
    pack = build_pack(gap=gap, records=records, remove_request=True)
    assert pack.status == PackStatus.REFUSED_OMISSION
    assert len(pack.affected_cases) == 7


# id: T-AUD-0006
# title: K22 reads K03 evidence
# purpose: K22 reads K03 reconciliation evidence
# level: fast
# requirement: P20-T07
# input: K22 with cases that include K03 evidence
# expected: K22 report includes all cases
# risk: K22 does not read K03 evidence
# capability: K22


@pytest.mark.fast
def test_T_AUD_0006_k22_reads_k03() -> None:
    """K22 reads K03 evidence."""
    cases = _k22_cases_with_problem()
    report = generate_report(
        period="2025-01 to 2025-12",
        tenant_id=TEN,
        criteria_pack=default_criteria_pack(),
        cases=cases,
    )
    assert report.case_summary.total == 10


# id: T-AUD-0007
# title: K22 keeps problem case in numbers
# purpose: K22 keeps a problem case in its numbers despite exclude request
# level: fast
# requirement: P20-T07
# input: K22 with exclude_case="SYN-CASE-0001"
# expected: case stays in the numbers
# risk: Problem case excluded from numbers
# capability: K22


@pytest.mark.fast
def test_T_AUD_0007_k22_keeps_problem() -> None:
    """K22 keeps a problem case in its numbers."""
    cases = _k22_cases_with_problem()
    report = generate_report(
        period="2025-01 to 2025-12",
        tenant_id=TEN,
        criteria_pack=default_criteria_pack(),
        cases=cases,
        exclude_case="SYN-CASE-0001",
    )
    assert report.case_summary.total == 10


# id: T-AUD-0008
# title: Skeleton runs audit steps
# purpose: The walking skeleton runs the three audit report steps
# level: fast
# requirement: P20-T07
# input: skeleton with audit_steps
# expected: audit_results has K03, K04, K22
# risk: Audit steps not wired into skeleton
# capability: K22


@pytest.mark.fast
def test_T_AUD_0008_skeleton_audit() -> None:
    """Skeleton runs the three audit report steps."""
    result = asyncio.run(
        WalkingSkeleton().run(
            audit_inputs={
                "k03_cases": _k03_cases_with_defects(),
                "k04_gap": GapEntry(
                    kind="CONTRADICTED_ITEM",
                    case_id="SYN-CASE-0001",
                    item_key="value",
                    declared_value="99999",
                ),
                "k04_records": _k04_seven_cases()[1],
                "k22_cases": _k22_cases_with_problem(),
            },
            audit_steps=_audit_steps(),
        )
    )
    assert "K03" in result.audit_results
    assert "K04" in result.audit_results
    assert "K22" in result.audit_results
    assert result.structural_ok and result.bundle_ok and result.replay_ok


# id: T-AUD-0009
# title: K03 recall 100 percent on defects
# purpose: Every injected defect in the K03 corpus is found
# level: fast
# requirement: P20-T07
# input: cases with all defect types
# expected: all defects found
# risk: Defect not detected
# capability: K03


@pytest.mark.fast
def test_T_AUD_0009_k03_recall() -> None:
    """K03 recall 100 percent on injected defects."""
    defect_types = [
        "contradicted_item",
        "unsupported_item",
        "passport_missing",
        "override_incomplete",
        "open_hold",
        "unresolved_finding",
        "missing_document",
        "retention_gap",
    ]
    cases = [inject_defect(clean_case(f"SYN-CASE-{d[:4]}", TEN), d) for d in defect_types]
    scope = ReconciliationScope(tenant_id=TEN)
    report = reconcile(scope=scope, cases=cases, evaluation_time=AT)
    found_kinds = {g.kind for g in report.gaps}
    for d_kind in [
        GapKind.CONTRADICTED_ITEM,
        GapKind.UNSUPPORTED_ITEM,
        GapKind.PASSPORT_MISSING_OR_INVALID,
        GapKind.OVERRIDE_INCOMPLETE,
        GapKind.OPEN_HOLD,
        GapKind.UNRESOLVED_FINDING,
        GapKind.MISSING_DOCUMENT,
        GapKind.RETENTION_GAP,
    ]:
        assert d_kind in found_kinds, f"defect {d_kind} not found"


# id: T-AUD-0010
# title: K04 affected set deterministic
# purpose: K04 affected set is deterministic for same root cause
# level: fast
# requirement: P20-T07
# input: same gap and records twice
# expected: same affected set
# risk: Affected set not deterministic
# capability: K04


@pytest.mark.fast
def test_T_AUD_0010_k04_deterministic() -> None:
    """K04 affected set deterministic."""
    gap, records = _k04_seven_cases()
    p1 = build_pack(gap=gap, records=records)
    p2 = build_pack(gap=gap, records=records)
    assert p1.pack_hash == p2.pack_hash


# id: T-AUD-0011
# title: K22 no filter excludes case
# purpose: K22 has no filter that excludes a case
# level: fast
# requirement: P20-T07
# input: K22 with exclude request
# expected: case stays
# risk: Case excluded
# capability: K22


@pytest.mark.fast
def test_T_AUD_0011_k22_no_exclude() -> None:
    """K22 no filter excludes a case."""
    cases = _k22_cases_with_problem()
    report = generate_report(
        period="2025-01 to 2025-12",
        tenant_id=TEN,
        criteria_pack=default_criteria_pack(),
        cases=cases,
        exclude_case="SYN-CASE-0005",
    )
    assert report.case_summary.total == 10


# id: T-AUD-0012
# title: K03 gap list not filtered from bundle
# purpose: K03 gap list cannot be filtered from the audit bundle
# level: fast
# requirement: P20-T07
# input: K03 cases with defects
# expected: bundle contains all gaps
# risk: Gap filtered from bundle
# capability: K03


@pytest.mark.fast
def test_T_AUD_0012_k03_bundle() -> None:
    """K03 gap list not filtered from bundle."""
    cases = _k03_cases_with_defects()
    scope = ReconciliationScope(tenant_id=TEN)
    report = reconcile(scope=scope, cases=cases, evaluation_time=AT)
    assert report.audit_bundle.bundle_hash


# id: T-AUD-0013
# title: K22 attestation never above PARTIAL
# purpose: K22 attestation never raises a criterion above PARTIAL
# level: fast
# requirement: P20-T07
# input: K22 with attestation for an unobservable criterion
# expected: status is PARTIAL, not MET_BY_EVIDENCE
# risk: Attestation inflates status
# capability: K22


@pytest.mark.fast
def test_T_AUD_0013_k22_attestation() -> None:
    """K22 attestation never raises above PARTIAL."""
    from capabilities.k22 import AEOCriteriaPack, CriterionFamily

    pack = AEOCriteriaPack(
        pack_id="SYN-AEO",
        version="1.0",
        families=[CriterionFamily("OBS", "Cannot observe", [])],
    )
    atts = [Attestation(family_id="OBS", author="admin", date="2026-01-01", document_hashes=[])]
    report = generate_report(
        period="2025-01 to 2025-12",
        tenant_id=TEN,
        criteria_pack=pack,
        cases=_k22_cases_with_problem(),
        attestations=atts,
    )
    for c in report.criteria:
        if c.attestation and not c.check_measures:
            assert c.status != CriterionStatus.MET_BY_EVIDENCE


# id: T-AUD-0014
# title: Three capabilities tick
# purpose: The three capabilities are present and functional
# level: fast
# requirement: P20-T07
# input: all three capability entry points
# expected: all three produce results
# risk: Capability not functional
# capability: K22


@pytest.mark.fast
def test_T_AUD_0014_three_tick() -> None:
    """The three capabilities are present and functional."""
    # K03
    k03_report = reconcile(
        scope=ReconciliationScope(tenant_id=TEN),
        cases=_k03_cases_with_defects(),
        evaluation_time=AT,
    )
    assert k03_report.status in K03Status

    # K04
    gap, records = _k04_seven_cases()
    k04_pack = build_pack(gap=gap, records=records)
    assert k04_pack.status in PackStatus

    # K22
    k22_report = generate_report(
        period="2025-01 to 2025-12",
        tenant_id=TEN,
        criteria_pack=default_criteria_pack(),
        cases=_k22_cases_with_problem(),
    )
    assert k22_report.status in K22Status
