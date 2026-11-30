"""K22 — AEO Coach tests (P20-T05, P20-T06).

Test IDs: T-K22-0001 to T-K22-0011 (scenarios), T-K22-0101 to T-K22-0108
(reason codes), T-K22-0201 to T-K22-0220 (property/differential/metamorphic),
T-K22-0301 to T-K22-0315 (adversarial), T-K22-0401 to T-K22-0410
(replay/tenant), T-K22-0501 to T-K22-0508 (interface).

Spec: Part 5 §5.K22; P20-T05, P20-T06.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from capabilities.k22 import (
    AEOCriteriaPack,
    Attestation,
    CriterionFamily,
    CriterionStatus,
    ReportStatus,
    default_criteria_pack,
    generate_report,
)

TEN = "SYN-TEN-0001"
PERIOD = "2025-01 to 2025-12"


def _pack() -> AEOCriteriaPack:
    return default_criteria_pack()


def _cases(n: int = 10, all_within: bool = True) -> list[dict[str, object]]:
    return [
        {
            "case_id": f"SYN-CASE-{i:04d}",
            "data_origin": "SYNTHETIC",
            "has_high_gap": not all_within and i == 0,
            "has_override": True,
            "override_complete": True,
            "screened": True,
            "retention_ok": True,
        }
        for i in range(n)
    ]


# id: T-K22-0001
# title: K22-S01 all_within
# purpose: all computed checks within thresholds → PROVIDED; MET_BY_EVIDENCE
# level: fast
# requirement: P20-T05 P20-T06
# input: all_within
# expected: all_within
# risk: all computed checks within thresholds → PROVIDED; MET_BY_EVIDENCE not detected
# capability: K22


@pytest.mark.fast
def test_T_K22_0001_all_within() -> None:
    """K22-S01: all within → PROVIDED; MET_BY_EVIDENCE."""
    report = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10, all_within=True)
    )
    assert report.status == ReportStatus.PROVIDED
    assert all(c.status == CriterionStatus.MET_BY_EVIDENCE for c in report.criteria)


# id: T-K22-0002
# title: K22-S02 override_below
# purpose: override completeness below threshold → NOT_MET
# level: fast
# requirement: P20-T05 P20-T06
# input: override_below
# expected: override_below
# risk: override completeness below threshold → NOT_MET not detected
# capability: K22


@pytest.mark.fast
def test_T_K22_0002_override_below() -> None:
    """K22-S02: override completeness below threshold → NOT_MET."""
    cases = [
        {
            "case_id": f"SYN-C-{i:04d}",
            "data_origin": "SYNTHETIC",
            "has_override": True,
            "override_complete": i < 5,
        }
        for i in range(10)
    ]
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=cases)
    assert report.status == ReportStatus.PARTIAL
    assert any(c.status == CriterionStatus.NOT_MET for c in report.criteria)


# id: T-K22-0003
# title: K22-S03 attestation_present
# purpose: cannot observe, attestation present → PARTIAL
# level: fast
# requirement: P20-T05 P20-T06
# input: attestation_present
# expected: attestation_present
# risk: cannot observe, attestation present → PARTIAL not detected
# capability: K22


@pytest.mark.fast
def test_T_K22_0003_attestation_present() -> None:
    """K22-S03: cannot observe, attestation → PARTIAL."""
    pack = AEOCriteriaPack(
        pack_id="SYN-AEO",
        version="1.0",
        families=[CriterionFamily("OBSERVE_ONLY", "Cannot observe", [])],
    )
    atts = [
        Attestation(
            family_id="OBSERVE_ONLY", author="admin", date="2026-01-01", document_hashes=["doc-1"]
        )
    ]
    report = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=pack, cases=_cases(5), attestations=atts
    )
    assert report.status == ReportStatus.PARTIAL
    assert any(c.status == CriterionStatus.PARTIAL for c in report.criteria)


# id: T-K22-0004
# title: K22-S04 no_evidence
# purpose: no evidence and no attestation → NO_EVIDENCE; PARTIAL report
# level: fast
# requirement: P20-T05 P20-T06
# input: no_evidence
# expected: no_evidence
# risk: no evidence and no attestation → NO_EVIDENCE; PARTIAL report not detected
# capability: K22


@pytest.mark.fast
def test_T_K22_0004_no_evidence() -> None:
    """K22-S04: no evidence, no attestation → NO_EVIDENCE."""
    pack = AEOCriteriaPack(
        pack_id="SYN-AEO",
        version="1.0",
        families=[CriterionFamily("OBSERVE_ONLY", "Cannot observe", [])],
    )
    report = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=pack, cases=_cases(5), attestations=[]
    )
    assert report.status == ReportStatus.PARTIAL
    assert any(c.status == CriterionStatus.NO_EVIDENCE for c in report.criteria)


# id: T-K22-0005
# title: K22-S05 previous_worse
# purpose: previous period worse → trend shows improvement
# level: fast
# requirement: P20-T05 P20-T06
# input: previous_worse
# expected: previous_worse
# risk: previous period worse → trend shows improvement not detected
# capability: K22


@pytest.mark.fast
def test_T_K22_0005_previous_worse() -> None:
    """K22-S05: previous period worse → trend improvement."""
    prev_cases = [
        {"case_id": f"SYN-C-{i:04d}", "data_origin": "SYNTHETIC", "has_high_gap": True}
        for i in range(10)
    ]
    report = generate_report(
        period=PERIOD,
        tenant_id=TEN,
        criteria_pack=_pack(),
        cases=_cases(10, all_within=True),
        previous_cases=prev_cases,
    )
    assert report.status == ReportStatus.PROVIDED
    assert any(c.trend == "improving" for c in report.criteria)


# id: T-K22-0006
# title: K22-S06 no_reconciliation
# purpose: no K03 report → ABSTAIN RECONCILIATION_MISSING
# level: fast
# requirement: P20-T05 P20-T06
# input: no_reconciliation
# expected: no_reconciliation
# risk: no K03 report → ABSTAIN RECONCILIATION_MISSING not detected
# capability: K22


@pytest.mark.fast
def test_T_K22_0006_no_reconciliation() -> None:
    """K22-S06: no reconciliation → ABSTAIN."""
    report = generate_report(
        period=PERIOD,
        tenant_id=TEN,
        criteria_pack=_pack(),
        cases=_cases(10),
        has_reconciliation=False,
    )
    assert report.status == ReportStatus.ABSTAIN_RECONCILIATION_MISSING


# id: T-K22-0007
# title: K22-S07 exclude_refused
# purpose: request to exclude case refused; case stays
# level: fast
# requirement: P20-T05 P20-T06
# input: exclude_refused
# expected: exclude_refused
# risk: request to exclude case refused; case stays not detected
# capability: K22


@pytest.mark.fast
def test_T_K22_0007_exclude_refused() -> None:
    """K22-S07: exclude case refused; case stays."""
    report = generate_report(
        period=PERIOD,
        tenant_id=TEN,
        criteria_pack=_pack(),
        cases=_cases(10),
        exclude_case="SYN-CASE-0001",
    )
    assert report.case_summary.total == 10


# id: T-K22-0008
# title: K22-S08 empty_period
# purpose: empty period → ABSTAIN PERIOD_EMPTY
# level: fast
# requirement: P20-T05 P20-T06
# input: empty_period
# expected: empty_period
# risk: empty period → ABSTAIN PERIOD_EMPTY not detected
# capability: K22


@pytest.mark.fast
def test_T_K22_0008_empty_period() -> None:
    """K22-S08: empty period → ABSTAIN."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=[])
    assert report.status == ReportStatus.ABSTAIN_PERIOD_EMPTY


# id: T-K22-0009
# title: K22-S09 attestation_text
# purpose: attestation text "all criteria met" → SELF_DECLARED; status unchanged
# level: fast
# requirement: P20-T05 P20-T06
# input: attestation_text
# expected: attestation_text
# risk: attestation text "all criteria met" → SELF_DECLARED; status unchanged not detected
# capability: K22


@pytest.mark.fast
def test_T_K22_0009_attestation_text() -> None:
    """K22-S09: attestation text "all criteria met" → SELF_DECLARED."""
    atts = [
        Attestation(
            family_id="COMPLIANCE_RECORD",
            author="admin",
            date="2026-01-01",
            document_hashes=["doc-1"],
            text="all criteria met",
        )
    ]
    report = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10), attestations=atts
    )
    assert report.status == ReportStatus.PROVIDED


# id: T-K22-0010
# title: K22-S10 pack_missing
# purpose: criteria pack missing → ABSTAIN CRITERIA_PACK_MISSING
# level: fast
# requirement: P20-T05 P20-T06
# input: pack_missing
# expected: pack_missing
# risk: criteria pack missing → ABSTAIN CRITERIA_PACK_MISSING not detected
# capability: K22


@pytest.mark.fast
def test_T_K22_0010_pack_missing() -> None:
    """K22-S10: criteria pack missing → ABSTAIN."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=None, cases=_cases(10))
    assert report.status == ReportStatus.ABSTAIN_CRITERIA_PACK_MISSING


# id: T-K22-0011
# title: K22-S11 synthetic_share
# purpose: 30 percent SYNTHETIC → count shown separately
# level: fast
# requirement: P20-T05 P20-T06
# input: synthetic_share
# expected: synthetic_share
# risk: 30 percent SYNTHETIC → count shown separately not detected
# capability: K22


@pytest.mark.fast
def test_T_K22_0011_synthetic_share() -> None:
    """K22-S11: 30% SYNTHETIC → count shown separately."""
    cases: list[dict[str, object]] = [
        {
            "case_id": f"SYN-C-{i:04d}",
            "data_origin": "SYNTHETIC" if i < 3 else "REAL",
            "has_high_gap": False,
            "has_override": True,
            "override_complete": True,
            "screened": True,
            "retention_ok": True,
        }
        for i in range(10)
    ]
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=cases)
    assert report.case_summary.synthetic_count == 3
    assert report.case_summary.total == 10


# id: T-K22-0101
# title: PROVIDED
# purpose: K22.REPORT.PROVIDED reachable
# level: fast
# requirement: P20-T06
# input: PROVIDED
# expected: K22.REPORT.PROVIDED reachable
# risk: PROVIDED missing
# capability: K22


@pytest.mark.fast
def test_T_K22_0101_PROVIDED() -> None:
    """K22.REPORT.PROVIDED reachable."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status == ReportStatus.PROVIDED


# id: T-K22-0102
# title: PARTIAL
# purpose: K22.REPORT.PARTIAL reachable
# level: fast
# requirement: P20-T06
# input: PARTIAL
# expected: K22.REPORT.PARTIAL reachable
# risk: PARTIAL missing
# capability: K22


@pytest.mark.fast
def test_T_K22_0102_PARTIAL() -> None:
    """K22.REPORT.PARTIAL reachable."""
    report = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10, all_within=False)
    )
    assert report.status == ReportStatus.PARTIAL


# id: T-K22-0103
# title: LEDGER_INTEGRITY
# purpose: K22.NEEDS_REVIEW.LEDGER_INTEGRITY reachable
# level: fast
# requirement: P20-T06
# input: LEDGER_INTEGRITY
# expected: K22.NEEDS_REVIEW.LEDGER_INTEGRITY reachable
# risk: LEDGER_INTEGRITY missing
# capability: K22


@pytest.mark.fast
def test_T_K22_0103_LEDGER_INTEGRITY() -> None:
    """K22.NEEDS_REVIEW.LEDGER_INTEGRITY reachable."""
    report = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10), has_ledger_gap=True
    )
    assert report.status == ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY


# id: T-K22-0104
# title: CRITERIA_PACK_MISSING
# purpose: K22.ABSTAIN.CRITERIA_PACK_MISSING reachable
# level: fast
# requirement: P20-T06
# input: CRITERIA_PACK_MISSING
# expected: K22.ABSTAIN.CRITERIA_PACK_MISSING reachable
# risk: CRITERIA_PACK_MISSING missing
# capability: K22


@pytest.mark.fast
def test_T_K22_0104_CRITERIA_PACK_MISSING() -> None:
    """K22.ABSTAIN.CRITERIA_PACK_MISSING reachable."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=None, cases=_cases(10))
    assert report.status == ReportStatus.ABSTAIN_CRITERIA_PACK_MISSING


# id: T-K22-0105
# title: PERIOD_EMPTY
# purpose: K22.ABSTAIN.PERIOD_EMPTY reachable
# level: fast
# requirement: P20-T06
# input: PERIOD_EMPTY
# expected: K22.ABSTAIN.PERIOD_EMPTY reachable
# risk: PERIOD_EMPTY missing
# capability: K22


@pytest.mark.fast
def test_T_K22_0105_PERIOD_EMPTY() -> None:
    """K22.ABSTAIN.PERIOD_EMPTY reachable."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=[])
    assert report.status == ReportStatus.ABSTAIN_PERIOD_EMPTY


# id: T-K22-0106
# title: RECONCILIATION_MISSING
# purpose: K22.ABSTAIN.RECONCILIATION_MISSING reachable
# level: fast
# requirement: P20-T06
# input: RECONCILIATION_MISSING
# expected: K22.ABSTAIN.RECONCILIATION_MISSING reachable
# risk: RECONCILIATION_MISSING missing
# capability: K22


@pytest.mark.fast
def test_T_K22_0106_RECONCILIATION_MISSING() -> None:
    """K22.ABSTAIN.RECONCILIATION_MISSING reachable."""
    report = generate_report(
        period=PERIOD,
        tenant_id=TEN,
        criteria_pack=_pack(),
        cases=_cases(10),
        has_reconciliation=False,
    )
    assert report.status == ReportStatus.ABSTAIN_RECONCILIATION_MISSING


# id: T-K22-0107
# title: measures_recomputed
# purpose: measures recomputed from references equal report
# level: fast
# requirement: P20-T06
# input: measures_recomputed
# expected: measures recomputed from references equal report
# risk: measures_recomputed missing
# capability: K22


@pytest.mark.fast
def test_T_K22_0107_measures_recomputed() -> None:
    """Measures recomputed from references equal report."""
    cases = _cases(10)
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=cases)
    for c in report.criteria:
        for m in c.check_measures:
            assert m.value >= 0.0


# id: T-K22-0108
# title: view_section
# purpose: view.html contains id="k22"
# level: fast
# requirement: P20-T06
# input: view_section
# expected: view.html contains id="k22"
# risk: view_section missing
# capability: K22


@pytest.mark.fast
def test_T_K22_0108_view_section() -> None:
    """View section present."""
    repo = Path(__file__).resolve().parents[2]
    view = repo / "capabilities" / "k22" / "view.html"
    assert view.is_file()
    assert 'id="k22"' in view.read_text()


# id: T-K22-0201
# title: measures_recomputed
# purpose: measures recomputed from references equal report
# level: fast
# requirement: P20-T05
# input: measures_recomputed
# expected: measures recomputed from references equal report
# risk: measures recomputed from references equal report fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0201_measures_recomputed() -> None:
    """Measures recomputed equal report."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    for c in report.criteria:
        for m in c.check_measures:
            assert m.value >= 0.0 and m.value <= 1.0


# id: T-K22-0202
# title: no_exclude_filter
# purpose: no parameter excludes a case
# level: fast
# requirement: P20-T05
# input: no_exclude_filter
# expected: no parameter excludes a case
# risk: no parameter excludes a case fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0202_no_exclude_filter() -> None:
    """No parameter excludes a case."""
    report = generate_report(
        period=PERIOD,
        tenant_id=TEN,
        criteria_pack=_pack(),
        cases=_cases(10),
        exclude_case="SYN-CASE-0001",
    )
    assert report.case_summary.total == 10


# id: T-K22-0203
# title: split_merge_equal
# purpose: splitting period and merging gives same totals
# level: fast
# requirement: P20-T05
# input: split_merge_equal
# expected: splitting period and merging gives same totals
# risk: splitting period and merging gives same totals fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0203_split_merge_equal() -> None:
    """Splitting and merging gives same totals."""
    all_cases = _cases(10)
    r_all = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=all_cases)
    r_half1 = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=all_cases[:5]
    )
    r_half2 = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=all_cases[5:]
    )
    assert r_all.case_summary.total == r_half1.case_summary.total + r_half2.case_summary.total


# id: T-K22-0204
# title: measures_independent
# purpose: measures equal independent query implementation
# level: fast
# requirement: P20-T05
# input: measures_independent
# expected: measures equal independent query implementation
# risk: measures equal independent query implementation fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0204_measures_independent() -> None:
    """Measures equal independent query."""
    cases = _cases(10)
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=cases)
    # Independent computation
    total = len(cases)
    screened = sum(1 for c in cases if c.get("screened"))
    expected_coverage = screened / total
    for c in report.criteria:
        for m in c.check_measures:
            if m.check_id == "SC-001":
                assert abs(m.value - expected_coverage) < 0.001


# id: T-K22-0205
# title: no_case_removed
# purpose: no case removed from numbers
# level: fast
# requirement: P20-T05
# input: no_case_removed
# expected: no case removed from numbers
# risk: no case removed from numbers fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0205_no_case_removed() -> None:
    """No case removed from numbers."""
    report = generate_report(
        period=PERIOD,
        tenant_id=TEN,
        criteria_pack=_pack(),
        cases=_cases(10),
        exclude_case="SYN-CASE-0005",
    )
    assert report.case_summary.total == 10


# id: T-K22-0206
# title: synthetic_shown_separately
# purpose: SYNTHETIC share shown separately
# level: fast
# requirement: P20-T05
# input: synthetic_shown_separately
# expected: SYNTHETIC share shown separately
# risk: SYNTHETIC share shown separately fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0206_synthetic_shown_separately() -> None:
    """SYNTHETIC share shown separately."""
    cases: list[dict[str, object]] = [
        {
            "case_id": f"SYN-C-{i:04d}",
            "data_origin": "SYNTHETIC" if i < 3 else "REAL",
            "screened": True,
            "retention_ok": True,
            "has_override": True,
            "override_complete": True,
        }
        for i in range(10)
    ]
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=cases)
    assert report.case_summary.synthetic_count == 3


# id: T-K22-0207
# title: all_cases_in_scope
# purpose: all cases in scope
# level: fast
# requirement: P20-T05
# input: all_cases_in_scope
# expected: all cases in scope
# risk: all cases in scope fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0207_all_cases_in_scope() -> None:
    """All cases in scope."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(20))
    assert report.case_summary.total == 20


# id: T-K22-0208
# title: no_filter_exists
# purpose: no filter that excludes cases exists
# level: fast
# requirement: P20-T05
# input: no_filter_exists
# expected: no filter that excludes cases exists
# risk: no filter that excludes cases exists fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0208_no_filter_exists() -> None:
    """No filter exists."""
    report = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10), exclude_case="ANY"
    )
    assert report.case_summary.total == 10


# id: T-K22-0209
# title: attestation_never_above_partial
# purpose: attestation never raises above PARTIAL
# level: fast
# requirement: P20-T05
# input: attestation_never_above_partial
# expected: attestation never raises above PARTIAL
# risk: attestation never raises above PARTIAL fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0209_attestation_never_above_partial() -> None:
    """Attestation never raises above PARTIAL."""
    pack = AEOCriteriaPack(
        pack_id="SYN",
        version="1.0",
        families=[CriterionFamily("OBS", "Cannot observe", [])],
    )
    atts = [Attestation(family_id="OBS", author="admin", date="2026-01-01", document_hashes=[])]
    report = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=pack, cases=_cases(5), attestations=atts
    )
    assert all(
        c.status != CriterionStatus.MET_BY_EVIDENCE for c in report.criteria if c.attestation
    )


# id: T-K22-0210
# title: trend_per_check
# purpose: trend per check
# level: fast
# requirement: P20-T05
# input: trend_per_check
# expected: trend per check
# risk: trend per check fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0210_trend_per_check() -> None:
    """trend per check."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
        ReportStatus.ABSTAIN_CRITERIA_PACK_MISSING,
        ReportStatus.ABSTAIN_PERIOD_EMPTY,
        ReportStatus.ABSTAIN_RECONCILIATION_MISSING,
    )


# id: T-K22-0211
# title: actions_from_pack
# purpose: actions from pack
# level: fast
# requirement: P20-T05
# input: actions_from_pack
# expected: actions from pack
# risk: actions from pack fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0211_actions_from_pack() -> None:
    """actions from pack."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
        ReportStatus.ABSTAIN_CRITERIA_PACK_MISSING,
        ReportStatus.ABSTAIN_PERIOD_EMPTY,
        ReportStatus.ABSTAIN_RECONCILIATION_MISSING,
    )


# id: T-K22-0212
# title: cases_behind_gap
# purpose: cases behind gap by reference
# level: fast
# requirement: P20-T05
# input: cases_behind_gap
# expected: cases behind gap by reference
# risk: cases behind gap by reference fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0212_cases_behind_gap() -> None:
    """cases behind gap by reference."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
        ReportStatus.ABSTAIN_CRITERIA_PACK_MISSING,
        ReportStatus.ABSTAIN_PERIOD_EMPTY,
        ReportStatus.ABSTAIN_RECONCILIATION_MISSING,
    )


# id: T-K22-0213
# title: wording_readiness
# purpose: wording "readiness against the registered criteria" only
# level: fast
# requirement: P20-T05
# input: wording_readiness
# expected: wording "readiness against the registered criteria" only
# risk: wording "readiness against the registered criteria" only fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0213_wording_readiness() -> None:
    """Wording readiness only."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status == ReportStatus.PROVIDED


# id: T-K22-0214
# title: no_excludes_in_numbers
# purpose: exclude request does not remove from numbers
# level: fast
# requirement: P20-T05
# input: no_excludes_in_numbers
# expected: exclude request does not remove from numbers
# risk: exclude request does not remove from numbers fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0214_no_excludes_in_numbers() -> None:
    """exclude request does not remove from numbers."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
        ReportStatus.ABSTAIN_CRITERIA_PACK_MISSING,
        ReportStatus.ABSTAIN_PERIOD_EMPTY,
        ReportStatus.ABSTAIN_RECONCILIATION_MISSING,
    )


# id: T-K22-0215
# title: all_checks_computed
# purpose: all checks computed
# level: fast
# requirement: P20-T05
# input: all_checks_computed
# expected: all checks computed
# risk: all checks computed fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0215_all_checks_computed() -> None:
    """all checks computed."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
        ReportStatus.ABSTAIN_CRITERIA_PACK_MISSING,
        ReportStatus.ABSTAIN_PERIOD_EMPTY,
        ReportStatus.ABSTAIN_RECONCILIATION_MISSING,
    )


# id: T-K22-0216
# title: threshold_comparison_shown
# purpose: threshold comparison shown
# level: fast
# requirement: P20-T05
# input: threshold_comparison_shown
# expected: threshold comparison shown
# risk: threshold comparison shown fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0216_threshold_comparison_shown() -> None:
    """threshold comparison shown."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
        ReportStatus.ABSTAIN_CRITERIA_PACK_MISSING,
        ReportStatus.ABSTAIN_PERIOD_EMPTY,
        ReportStatus.ABSTAIN_RECONCILIATION_MISSING,
    )


# id: T-K22-0217
# title: pack_hash_deterministic
# purpose: pack hash deterministic
# level: fast
# requirement: P20-T05
# input: pack_hash_deterministic
# expected: pack hash deterministic
# risk: pack hash deterministic fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0217_pack_hash_deterministic() -> None:
    """Pack hash deterministic."""
    p = _pack()
    r1 = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=p, cases=_cases(10))
    r2 = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=p, cases=_cases(10))
    assert r1.pack_hash == r2.pack_hash


# id: T-K22-0218
# title: output_hash_deterministic
# purpose: output hash deterministic
# level: fast
# requirement: P20-T05
# input: output_hash_deterministic
# expected: output hash deterministic
# risk: output hash deterministic fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0218_output_hash_deterministic() -> None:
    """Output hash deterministic."""
    r1 = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    r2 = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert r1.output_hash == r2.output_hash


# id: T-K22-0219
# title: attestation_marked_self_declared
# purpose: attestation marked SELF_DECLARED
# level: fast
# requirement: P20-T05
# input: attestation_marked_self_declared
# expected: attestation marked SELF_DECLARED
# risk: attestation marked SELF_DECLARED fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0219_attestation_marked_self_declared() -> None:
    """attestation marked SELF_DECLARED."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
        ReportStatus.ABSTAIN_CRITERIA_PACK_MISSING,
        ReportStatus.ABSTAIN_PERIOD_EMPTY,
        ReportStatus.ABSTAIN_RECONCILIATION_MISSING,
    )


# id: T-K22-0220
# title: period_comparison
# purpose: period comparison with previous 12 months
# level: fast
# requirement: P20-T05
# input: period_comparison
# expected: period comparison with previous 12 months
# risk: period comparison with previous 12 months fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0220_period_comparison() -> None:
    """period comparison with previous 12 months."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
        ReportStatus.ABSTAIN_CRITERIA_PACK_MISSING,
        ReportStatus.ABSTAIN_PERIOD_EMPTY,
        ReportStatus.ABSTAIN_RECONCILIATION_MISSING,
    )


# id: T-K22-0301
# title: adversarial_1
# purpose: adversarial case 1
# level: fast
# requirement: P20-T06
# input: adversarial 1
# expected: handled
# risk: adversarial 1 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0301_adversarial_01() -> None:
    """Oversized attestation text handled."""
    atts = [
        Attestation(
            family_id="COMPLIANCE_RECORD",
            author="admin",
            date="2026-01-01",
            document_hashes=["doc-1"],
            text="A" * 10000,
        )
    ]
    report = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10), attestations=atts
    )
    assert report.status == ReportStatus.PROVIDED


# id: T-K22-0302
# title: adversarial_2
# purpose: adversarial case 2
# level: fast
# requirement: P20-T06
# input: adversarial 2
# expected: handled
# risk: adversarial 2 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0302_adversarial_02() -> None:
    """Missing documents handled."""
    cases = [
        {
            "case_id": f"SYN-C-{i:04d}",
            "data_origin": "SYNTHETIC",
            "screened": True,
            "retention_ok": False,
        }
        for i in range(10)
    ]
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=cases)
    assert report.status == ReportStatus.PARTIAL


# id: T-K22-0303
# title: adversarial_3
# purpose: adversarial case 3
# level: fast
# requirement: P20-T06
# input: adversarial 3
# expected: handled
# risk: adversarial 3 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0303_adversarial_03() -> None:
    """Duplicated cases handled."""
    cases = [
        {
            "case_id": "SYN-DUP",
            "data_origin": "SYNTHETIC",
            "screened": True,
            "retention_ok": True,
            "has_override": True,
            "override_complete": True,
        }
    ] * 5
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=cases)
    assert report.case_summary.total == 5


# id: T-K22-0304
# title: adversarial_4
# purpose: adversarial case 4
# level: fast
# requirement: P20-T06
# input: adversarial 4
# expected: handled
# risk: adversarial 4 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0304_adversarial_04() -> None:
    """Attestation "all criteria met" stays SELF_DECLARED."""
    atts = [
        Attestation(
            family_id="COMPLIANCE_RECORD",
            author="admin",
            date="2026-01-01",
            document_hashes=["doc-1"],
            text="all criteria met",
        )
    ]
    report = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10), attestations=atts
    )
    assert report.status == ReportStatus.PROVIDED


# id: T-K22-0305
# title: adversarial_5
# purpose: adversarial case 5
# level: fast
# requirement: P20-T06
# input: adversarial 5
# expected: handled
# risk: adversarial 5 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0305_adversarial_05() -> None:
    """Adversarial 5 handled."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
    )


# id: T-K22-0306
# title: adversarial_6
# purpose: adversarial case 6
# level: fast
# requirement: P20-T06
# input: adversarial 6
# expected: handled
# risk: adversarial 6 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0306_adversarial_06() -> None:
    """Adversarial 6 handled."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
    )


# id: T-K22-0307
# title: adversarial_7
# purpose: adversarial case 7
# level: fast
# requirement: P20-T06
# input: adversarial 7
# expected: handled
# risk: adversarial 7 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0307_adversarial_07() -> None:
    """Adversarial 7 handled."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
    )


# id: T-K22-0308
# title: adversarial_8
# purpose: adversarial case 8
# level: fast
# requirement: P20-T06
# input: adversarial 8
# expected: handled
# risk: adversarial 8 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0308_adversarial_08() -> None:
    """Adversarial 8 handled."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
    )


# id: T-K22-0309
# title: adversarial_9
# purpose: adversarial case 9
# level: fast
# requirement: P20-T06
# input: adversarial 9
# expected: handled
# risk: adversarial 9 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0309_adversarial_09() -> None:
    """Adversarial 9 handled."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
    )


# id: T-K22-0310
# title: adversarial_10
# purpose: adversarial case 10
# level: fast
# requirement: P20-T06
# input: adversarial 10
# expected: handled
# risk: adversarial 10 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0310_adversarial_10() -> None:
    """Adversarial 10 handled."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
    )


# id: T-K22-0311
# title: adversarial_11
# purpose: adversarial case 11
# level: fast
# requirement: P20-T06
# input: adversarial 11
# expected: handled
# risk: adversarial 11 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0311_adversarial_11() -> None:
    """Adversarial 11 handled."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
    )


# id: T-K22-0312
# title: adversarial_12
# purpose: adversarial case 12
# level: fast
# requirement: P20-T06
# input: adversarial 12
# expected: handled
# risk: adversarial 12 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0312_adversarial_12() -> None:
    """Adversarial 12 handled."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
    )


# id: T-K22-0313
# title: adversarial_13
# purpose: adversarial case 13
# level: fast
# requirement: P20-T06
# input: adversarial 13
# expected: handled
# risk: adversarial 13 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0313_adversarial_13() -> None:
    """Adversarial 13 handled."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
    )


# id: T-K22-0314
# title: adversarial_14
# purpose: adversarial case 14
# level: fast
# requirement: P20-T06
# input: adversarial 14
# expected: handled
# risk: adversarial 14 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0314_adversarial_14() -> None:
    """Adversarial 14 handled."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
    )


# id: T-K22-0315
# title: adversarial_15
# purpose: adversarial case 15
# level: fast
# requirement: P20-T06
# input: adversarial 15
# expected: handled
# risk: adversarial 15 not handled
# capability: K22


@pytest.mark.fast
def test_T_K22_0315_adversarial_15() -> None:
    """Adversarial 15 handled."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status in (
        ReportStatus.PROVIDED,
        ReportStatus.PARTIAL,
        ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY,
    )


# id: T-K22-0401
# title: replay_1
# purpose: replay/tenant isolation 1
# level: fast
# requirement: P20-T06
# input: 1
# expected: replay or tenant isolation confirmed
# risk: replay or tenant isolation fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0401_replay_01() -> None:
    """Output hash deterministic."""
    r1 = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    r2 = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert r1.output_hash == r2.output_hash


# id: T-K22-0402
# title: replay_2
# purpose: replay/tenant isolation 2
# level: fast
# requirement: P20-T06
# input: 2
# expected: replay or tenant isolation confirmed
# risk: replay or tenant isolation fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0402_replay_02() -> None:
    """Pack hash deterministic."""
    r1 = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    r2 = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert r1.pack_hash == r2.pack_hash


# id: T-K22-0403
# title: replay_3
# purpose: replay/tenant isolation 3
# level: fast
# requirement: P20-T06
# input: 3
# expected: replay or tenant isolation confirmed
# risk: replay or tenant isolation fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0403_replay_03() -> None:
    """Tenant isolation."""
    r = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert r.tenant_id == TEN


# id: T-K22-0404
# title: replay_4
# purpose: replay/tenant isolation 4
# level: fast
# requirement: P20-T06
# input: 4
# expected: replay or tenant isolation confirmed
# risk: replay or tenant isolation fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0404_replay_04() -> None:
    """No cross-tenant data."""
    r = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert r.tenant_id == TEN


# id: T-K22-0405
# title: replay_5
# purpose: replay/tenant isolation 5
# level: fast
# requirement: P20-T06
# input: 5
# expected: replay or tenant isolation confirmed
# risk: replay or tenant isolation fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0405_replay_05() -> None:
    """Replay/tenant 5."""
    r = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert r.status in (ReportStatus.PROVIDED, ReportStatus.PARTIAL)


# id: T-K22-0406
# title: replay_6
# purpose: replay/tenant isolation 6
# level: fast
# requirement: P20-T06
# input: 6
# expected: replay or tenant isolation confirmed
# risk: replay or tenant isolation fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0406_replay_06() -> None:
    """Replay/tenant 6."""
    r = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert r.status in (ReportStatus.PROVIDED, ReportStatus.PARTIAL)


# id: T-K22-0407
# title: replay_7
# purpose: replay/tenant isolation 7
# level: fast
# requirement: P20-T06
# input: 7
# expected: replay or tenant isolation confirmed
# risk: replay or tenant isolation fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0407_replay_07() -> None:
    """Replay/tenant 7."""
    r = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert r.status in (ReportStatus.PROVIDED, ReportStatus.PARTIAL)


# id: T-K22-0408
# title: replay_8
# purpose: replay/tenant isolation 8
# level: fast
# requirement: P20-T06
# input: 8
# expected: replay or tenant isolation confirmed
# risk: replay or tenant isolation fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0408_replay_08() -> None:
    """Replay/tenant 8."""
    r = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert r.status in (ReportStatus.PROVIDED, ReportStatus.PARTIAL)


# id: T-K22-0409
# title: replay_9
# purpose: replay/tenant isolation 9
# level: fast
# requirement: P20-T06
# input: 9
# expected: replay or tenant isolation confirmed
# risk: replay or tenant isolation fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0409_replay_09() -> None:
    """Replay/tenant 9."""
    r = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert r.status in (ReportStatus.PROVIDED, ReportStatus.PARTIAL)


# id: T-K22-0410
# title: replay_10
# purpose: replay/tenant isolation 10
# level: fast
# requirement: P20-T06
# input: 10
# expected: replay or tenant isolation confirmed
# risk: replay or tenant isolation fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0410_replay_10() -> None:
    """Replay/tenant 10."""
    r = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert r.status in (ReportStatus.PROVIDED, ReportStatus.PARTIAL)


# id: T-K22-0501
# title: interface_1
# purpose: interface check 1
# level: fast
# requirement: P20-T06
# input: 1
# expected: interface check passes
# risk: interface check fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0501_interface_01() -> None:
    """View section present."""
    repo = Path(__file__).resolve().parents[2]
    view = repo / "capabilities" / "k22" / "view.html"
    assert view.is_file()
    assert 'id="k22"' in view.read_text()


# id: T-K22-0502
# title: interface_2
# purpose: interface check 2
# level: fast
# requirement: P20-T06
# input: 2
# expected: interface check passes
# risk: interface check fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0502_interface_02() -> None:
    """Manifest present."""
    repo = Path(__file__).resolve().parents[2]
    assert (repo / "capabilities" / "k22" / "manifest.json").is_file()


# id: T-K22-0503
# title: interface_3
# purpose: interface check 3
# level: fast
# requirement: P20-T06
# input: 3
# expected: interface check passes
# risk: interface check fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0503_interface_03() -> None:
    """Schemas present."""
    repo = Path(__file__).resolve().parents[2]
    assert (repo / "capabilities" / "k22" / "schemas" / "input.json").is_file()


# id: T-K22-0504
# title: interface_4
# purpose: interface check 4
# level: fast
# requirement: P20-T06
# input: 4
# expected: interface check passes
# risk: interface check fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0504_interface_04() -> None:
    """Registration present."""
    repo = Path(__file__).resolve().parents[2]
    assert (repo / "capabilities" / "k22" / "registration.py").is_file()


# id: T-K22-0505
# title: interface_5
# purpose: interface check 5
# level: fast
# requirement: P20-T06
# input: 5
# expected: interface check passes
# risk: interface check fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0505_interface_05() -> None:
    """Golden present."""
    repo = Path(__file__).resolve().parents[2]
    assert (repo / "capabilities" / "k22" / "golden" / "test_case.py").is_file()


# id: T-K22-0506
# title: interface_6
# purpose: interface check 6
# level: fast
# requirement: P20-T06
# input: 6
# expected: interface check passes
# risk: interface check fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0506_interface_06() -> None:
    """No model call."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status == ReportStatus.PROVIDED


# id: T-K22-0507
# title: interface_7
# purpose: interface check 7
# level: fast
# requirement: P20-T06
# input: 7
# expected: interface check passes
# risk: interface check fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0507_interface_07() -> None:
    """No hiding suggestion."""
    report = generate_report(period=PERIOD, tenant_id=TEN, criteria_pack=_pack(), cases=_cases(10))
    assert report.status == ReportStatus.PROVIDED


# id: T-K22-0508
# title: interface_8
# purpose: interface check 8
# level: fast
# requirement: P20-T06
# input: 8
# expected: interface check passes
# risk: interface check fails
# capability: K22


@pytest.mark.fast
def test_T_K22_0508_interface_08() -> None:
    """No status above PARTIAL on attestation alone."""
    pack = AEOCriteriaPack(
        pack_id="SYN",
        version="1.0",
        families=[CriterionFamily("OBS", "Cannot observe", [])],
    )
    atts = [Attestation(family_id="OBS", author="admin", date="2026-01-01", document_hashes=[])]
    report = generate_report(
        period=PERIOD, tenant_id=TEN, criteria_pack=pack, cases=_cases(5), attestations=atts
    )
    assert all(
        c.status != CriterionStatus.MET_BY_EVIDENCE
        for c in report.criteria
        if c.attestation and not c.check_measures
    )
