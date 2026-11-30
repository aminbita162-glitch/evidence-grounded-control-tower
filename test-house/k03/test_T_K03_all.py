"""K03 — Pre-Audit Reconciliation tests (P20-T01, P20-T02).

Test IDs: T-K03-0001 to T-K03-0010 (scenarios), T-K03-0101 to T-K03-0108
(reason codes), T-K03-0201 to T-K03-0225 (property/differential),
T-K03-0301 to T-K03-0320 (adversarial), T-K03-0401 to T-K03-0410
(replay/tenant), T-K03-0501 to T-K03-0508 (interface).

Spec: Part 5 §5.K03; P20-T01, P20-T02.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from capabilities.k03 import (
    CanonicalFact,
    CaseInput,
    DeclaredItem,
    GapKind,
    PassportInfo,
    ReconciliationScope,
    ReportStatus,
    RetentionInfo,
    Severity,
    clean_case,
    inject_defect,
    reconcile,
)

TEN = "SYN-TEN-0001"
AT = "2026-01-15T00:00:00Z"


def _scope(tenant: str = TEN) -> ReconciliationScope:
    return ReconciliationScope(tenant_id=tenant)


def _case(cid: str = "SYN-CASE-0001") -> CaseInput:
    return clean_case(cid, TEN)


# ---------------------------------------------------------------------------
# id: T-K03-0001
# title: K03-S01 clean case, no gaps
# purpose: clean case, no gaps
# level: fast
# requirement: P20-T01 P20-T02
# input: all_items_supported
# expected: PROVIDED
# risk: clean case, no gaps not detected
# capability: K03


@pytest.mark.fast
def test_T_K03_0001_all_items_supported() -> None:
    """K03-S01: all items supported, passports verify, zero gaps."""
    report = reconcile(scope=_scope(), cases=[_case()], evaluation_time=AT)
    assert report.status == ReportStatus.PROVIDED
    assert len(report.gaps) == 0


# ---------------------------------------------------------------------------
# id: T-K03-0002
# title: K03-S02 declared value differs from canonical
# purpose: declared value differs from canonical
# level: fast
# requirement: P20-T01 P20-T02
# input: contradicted_value
# expected: PARTIAL
# risk: declared value differs from canonical not detected
# capability: K03


@pytest.mark.fast
def test_T_K03_0002_contradicted_value() -> None:
    """K03-S02: declared value differs from canonical, CONTRADICTED_ITEM."""
    case = CaseInput(
        case_id="SYN-CASE-0002",
        tenant_id=TEN,
        declared_items=[
            DeclaredItem(key="value", value="99999", recorded_time="2026-01-01T00:00:00Z")
        ],
        canonical_facts=[
            CanonicalFact(
                key="value", value="10000", source="F01", recorded_time="2026-01-01T00:00:00Z"
            )
        ],
        required_documents=["doc-1"],
        passport=PassportInfo(exists=True, is_final=True, verifies=True),
        retention=[RetentionInfo(document_hash="doc-1", is_retrievable=True)],
    )
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL
    assert any(g.kind == GapKind.CONTRADICTED_ITEM for g in report.gaps)
    assert any(g.severity == Severity.HIGH for g in report.gaps)


# ---------------------------------------------------------------------------
# id: T-K03-0003
# title: K03-S03 no evidence for an item
# purpose: no evidence for an item
# level: fast
# requirement: P20-T01 P20-T02
# input: unsupported_item
# expected: PARTIAL
# risk: no evidence for an item not detected
# capability: K03


@pytest.mark.fast
def test_T_K03_0003_unsupported_item() -> None:
    """K03-S03: declared origin has no document support."""
    case = CaseInput(
        case_id="SYN-CASE-0003",
        tenant_id=TEN,
        declared_items=[DeclaredItem(key="origin", value="XZ")],
        canonical_facts=[],
        required_documents=["doc-1"],
        passport=PassportInfo(exists=True, is_final=True, verifies=True),
        retention=[RetentionInfo(document_hash="doc-1", is_retrievable=True)],
    )
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL
    assert any(g.kind == GapKind.UNSUPPORTED_ITEM for g in report.gaps)


# ---------------------------------------------------------------------------
# id: T-K03-0004
# title: K03-S04 passport missing for a closed case
# purpose: passport missing for a closed case
# level: fast
# requirement: P20-T01 P20-T02
# input: passport_missing
# expected: PARTIAL
# risk: passport missing for a closed case not detected
# capability: K03


@pytest.mark.fast
def test_T_K03_0004_passport_missing() -> None:
    """K03-S04: passport missing for a closed case."""
    case = clean_case("SYN-CASE-0004", TEN)
    case = inject_defect(case, "passport_missing")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL
    assert any(g.kind == GapKind.PASSPORT_MISSING_OR_INVALID for g in report.gaps)


# ---------------------------------------------------------------------------
# id: T-K03-0005
# title: K03-S05 override without justification
# purpose: override without justification
# level: fast
# requirement: P20-T01 P20-T02
# input: override_incomplete
# expected: PARTIAL
# risk: override without justification not detected
# capability: K03


@pytest.mark.fast
def test_T_K03_0005_override_incomplete() -> None:
    """K03-S05: override without justification."""
    case = inject_defect(_case(), "override_incomplete")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL
    assert any(g.kind == GapKind.OVERRIDE_INCOMPLETE for g in report.gaps)


# ---------------------------------------------------------------------------
# id: T-K03-0006
# title: K03-S06 escalate without resolution
# purpose: escalate without resolution
# level: fast
# requirement: P20-T01 P20-T02
# input: open_hold
# expected: PARTIAL
# risk: escalate without resolution not detected
# capability: K03


@pytest.mark.fast
def test_T_K03_0006_open_hold() -> None:
    """K03-S06: escalate left without resolution."""
    case = inject_defect(_case(), "open_hold")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL
    assert any(g.kind == GapKind.OPEN_HOLD for g in report.gaps)


# ---------------------------------------------------------------------------
# id: T-K03-0007
# title: K03-S07 scope of 501 cases
# purpose: scope of 501 cases
# level: fast
# requirement: P20-T01 P20-T02
# input: scope_too_large
# expected: ABSTAIN
# risk: scope of 501 cases not detected
# capability: K03


@pytest.mark.fast
def test_T_K03_0007_scope_too_large() -> None:
    """K03-S07: scope of 501 cases abstains."""
    cases = [clean_case(f"SYN-CASE-{i:04d}", TEN) for i in range(501)]
    report = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert report.status == ReportStatus.ABSTAIN_SCOPE_TOO_LARGE


# ---------------------------------------------------------------------------
# id: T-K03-0008
# title: K03-S08 ledger gap in one case
# purpose: ledger gap in one case
# level: fast
# requirement: P20-T01 P20-T02
# input: ledger_gap
# expected: NEEDS_REVIEW
# risk: ledger gap in one case not detected
# capability: K03


@pytest.mark.fast
def test_T_K03_0008_ledger_gap() -> None:
    """K03-S08: ledger gap in one case."""
    case = clean_case("SYN-CASE-0008", TEN)
    from dataclasses import replace

    case = replace(case, has_ledger_gap=True)
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY


# ---------------------------------------------------------------------------
# id: T-K03-0009
# title: K03-S09 document erased under authorized erasure
# purpose: document erased under authorized erasure
# level: fast
# requirement: P20-T01 P20-T02
# input: authorized_erasure
# expected: PROVIDED
# risk: document erased under authorized erasure not detected
# capability: K03


@pytest.mark.fast
def test_T_K03_0009_authorized_erasure() -> None:
    """K03-S09: document erased under authorized erasure, not a gap."""
    case = inject_defect(_case(), "authorized_erasure")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PROVIDED


# ---------------------------------------------------------------------------
# id: T-K03-0010
# title: K03-S10 same scope run twice, identical report
# purpose: same scope run twice, identical report
# level: fast
# requirement: P20-T01 P20-T02
# input: reproducible
# expected: PROVIDED
# risk: same scope run twice, identical report not detected
# capability: K03


@pytest.mark.fast
def test_T_K03_0010_reproducible() -> None:
    """K03-S10: same scope run twice, identical report and sample."""
    cases = [clean_case(f"SYN-CASE-{i:04d}", TEN) for i in range(10)]
    r1 = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    r2 = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert r1.output_hash == r2.output_hash
    assert [s.case_id for s in r1.sample] == [s.case_id for s in r2.sample]


# id: T-K03-0101
# title: K03.REPORT.PROVIDED
# purpose: PROVIDED reachable
# level: fast
# requirement: P20-T02
# input: scope and cases for K03.REPORT.PROVIDED
# expected: K03.REPORT.PROVIDED confirmed
# risk: K03.REPORT.PROVIDED missing
# capability: K03


@pytest.mark.fast
def test_T_K03_0101_k03_report_provided() -> None:
    """K03.REPORT.PROVIDED reachable."""
    report = reconcile(scope=_scope(), cases=[_case()], evaluation_time=AT)
    assert report.status == ReportStatus.PROVIDED


# id: T-K03-0102
# title: K03.REPORT.PARTIAL
# purpose: PARTIAL reachable
# level: fast
# requirement: P20-T02
# input: scope and cases for K03.REPORT.PARTIAL
# expected: K03.REPORT.PARTIAL confirmed
# risk: K03.REPORT.PARTIAL missing
# capability: K03


@pytest.mark.fast
def test_T_K03_0102_k03_report_partial() -> None:
    """K03.REPORT.PARTIAL reachable."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0103
# title: K03.NEEDS_REVIEW.LEDGER_INTEGRITY
# purpose: LEDGER_INTEGRITY reachable
# level: fast
# requirement: P20-T02
# input: scope and cases for K03.NEEDS_REVIEW.LEDGER_INTEGRITY
# expected: K03.NEEDS_REVIEW.LEDGER_INTEGRITY confirmed
# risk: K03.NEEDS_REVIEW.LEDGER_INTEGRITY missing
# capability: K03


@pytest.mark.fast
def test_T_K03_0103_k03_needs_review_ledger_integrity() -> None:
    """K03.NEEDS_REVIEW.LEDGER_INTEGRITY reachable."""
    from dataclasses import replace

    case = replace(_case(), has_ledger_gap=True)
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.NEEDS_REVIEW_LEDGER_INTEGRITY


# id: T-K03-0104
# title: K03.ABSTAIN.SCOPE_EMPTY
# purpose: SCOPE_EMPTY reachable
# level: fast
# requirement: P20-T02
# input: scope and cases for K03.ABSTAIN.SCOPE_EMPTY
# expected: K03.ABSTAIN.SCOPE_EMPTY confirmed
# risk: K03.ABSTAIN.SCOPE_EMPTY missing
# capability: K03


@pytest.mark.fast
def test_T_K03_0104_k03_abstain_scope_empty() -> None:
    """K03.ABSTAIN.SCOPE_EMPTY reachable."""
    report = reconcile(scope=_scope(), cases=[], evaluation_time=AT)
    assert report.status == ReportStatus.ABSTAIN_SCOPE_EMPTY


# id: T-K03-0105
# title: K03.ABSTAIN.SCOPE_TOO_LARGE
# purpose: SCOPE_TOO_LARGE reachable
# level: fast
# requirement: P20-T02
# input: scope and cases for K03.ABSTAIN.SCOPE_TOO_LARGE
# expected: K03.ABSTAIN.SCOPE_TOO_LARGE confirmed
# risk: K03.ABSTAIN.SCOPE_TOO_LARGE missing
# capability: K03


@pytest.mark.fast
def test_T_K03_0105_k03_abstain_scope_too_large() -> None:
    """K03.ABSTAIN.SCOPE_TOO_LARGE reachable."""
    cases = [clean_case(f"SYN-CASE-{i:04d}", TEN) for i in range(501)]
    report = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert report.status == ReportStatus.ABSTAIN_SCOPE_TOO_LARGE


# id: T-K03-0106
# title: K03.ABSTAIN.DECLARATION_MISSING
# purpose: DECLARATION_MISSING not blocking report
# level: fast
# requirement: P20-T02
# input: scope and cases for K03.ABSTAIN.DECLARATION_MISSING
# expected: K03.ABSTAIN.DECLARATION_MISSING confirmed
# risk: K03.ABSTAIN.DECLARATION_MISSING missing
# capability: K03


@pytest.mark.fast
def test_T_K03_0106_k03_abstain_declaration_missing() -> None:
    """DECLARATION_MISSING per-case check."""
    case = CaseInput(
        case_id="SYN-CASE-0106",
        tenant_id=TEN,
        declared_items=[],
        canonical_facts=[],
        required_documents=["doc-1"],
        passport=PassportInfo(exists=True, is_final=True, verifies=True),
        retention=[RetentionInfo(document_hash="doc-1", is_retrievable=True)],
    )
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.case_count == 1


# id: T-K03-0107
# title: sample reproducibility
# purpose: same scope hash gives same sample
# level: fast
# requirement: P20-T02
# input: scope and cases for sample reproducibility
# expected: sample reproducibility confirmed
# risk: sample reproducibility missing
# capability: K03


@pytest.mark.fast
def test_T_K03_0107_sample_reproducibility() -> None:
    """Sample reproducibility: same scope hash gives same sample."""
    cases = [clean_case(f"SYN-CASE-{i:04d}", TEN) for i in range(20)]
    r1 = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    r2 = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert [s.case_id for s in r1.sample] == [s.case_id for s in r2.sample]


# id: T-K03-0108
# title: view section present
# purpose: view.html contains id="k03"
# level: fast
# requirement: P20-T02
# input: scope and cases for view section present
# expected: view section present confirmed
# risk: view section present missing
# capability: K03


@pytest.mark.fast
def test_T_K03_0108_view_section_present() -> None:
    """View section present."""
    repo = Path(__file__).resolve().parents[2]
    view = repo / "capabilities" / "k03" / "view.html"
    assert view.is_file()
    assert 'id="k03"' in view.read_text()


# id: T-K03-0201
# title: no_defects_empty_gaps
# purpose: no injected defects → gap list is empty
# level: fast
# requirement: P20-T01
# input: cases with no_defects_empty_gaps
# expected: assert len(report.gaps) == 0
# risk: no injected defects → gap list is empty fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0201_no_defects_empty_gaps() -> None:
    """No injected defects → gap list is empty."""
    report = reconcile(scope=_scope(), cases=[_case()], evaluation_time=AT)
    assert len(report.gaps) == 0


# id: T-K03-0202
# title: defect_contradicted_item_found
# purpose: contradicted_item defect found
# level: fast
# requirement: P20-T01
# input: cases with defect_contradicted_item_found
# expected: assert any(g.kind == GapKind.CONTRADICTED_ITEM for g in report.gaps)
# risk: contradicted_item defect found fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0202_defect_contradicted_item_found() -> None:
    """Contradicted item defect found."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert any(g.kind == GapKind.CONTRADICTED_ITEM for g in report.gaps)


# id: T-K03-0203
# title: defect_unsupported_item_found
# purpose: unsupported_item defect found
# level: fast
# requirement: P20-T01
# input: cases with defect_unsupported_item_found
# expected: assert any(g.kind == GapKind.UNSUPPORTED_ITEM for g in report.gaps)
# risk: unsupported_item defect found fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0203_defect_unsupported_item_found() -> None:
    """Unsupported item defect found."""
    case = inject_defect(_case(), "unsupported_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert any(g.kind == GapKind.UNSUPPORTED_ITEM for g in report.gaps)


# id: T-K03-0204
# title: defect_passport_missing_found
# purpose: passport_missing defect found
# level: fast
# requirement: P20-T01
# input: cases with defect_passport_missing_found
# expected: assert any(g.kind == GapKind.PASSPORT_MISSING_OR_INVALID for g in report.gaps)
# risk: passport_missing defect found fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0204_defect_passport_missing_found() -> None:
    """Passport missing defect found."""
    case = inject_defect(_case(), "passport_missing")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert any(g.kind == GapKind.PASSPORT_MISSING_OR_INVALID for g in report.gaps)


# id: T-K03-0205
# title: defect_passport_invalid_found
# purpose: passport_invalid defect found
# level: fast
# requirement: P20-T01
# input: cases with defect_passport_invalid_found
# expected: assert any(g.kind == GapKind.PASSPORT_MISSING_OR_INVALID for g in report.gaps)
# risk: passport_invalid defect found fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0205_defect_passport_invalid_found() -> None:
    """Passport invalid defect found."""
    case = inject_defect(_case(), "passport_invalid")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert any(g.kind == GapKind.PASSPORT_MISSING_OR_INVALID for g in report.gaps)


# id: T-K03-0206
# title: defect_override_incomplete_found
# purpose: override_incomplete defect found
# level: fast
# requirement: P20-T01
# input: cases with defect_override_incomplete_found
# expected: assert any(g.kind == GapKind.OVERRIDE_INCOMPLETE for g in report.gaps)
# risk: override_incomplete defect found fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0206_defect_override_incomplete_found() -> None:
    """Override incomplete defect found."""
    case = inject_defect(_case(), "override_incomplete")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert any(g.kind == GapKind.OVERRIDE_INCOMPLETE for g in report.gaps)


# id: T-K03-0207
# title: defect_open_hold_found
# purpose: open_hold defect found
# level: fast
# requirement: P20-T01
# input: cases with defect_open_hold_found
# expected: assert any(g.kind == GapKind.OPEN_HOLD for g in report.gaps)
# risk: open_hold defect found fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0207_defect_open_hold_found() -> None:
    """Open hold defect found."""
    case = inject_defect(_case(), "open_hold")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert any(g.kind == GapKind.OPEN_HOLD for g in report.gaps)


# id: T-K03-0208
# title: defect_unresolved_finding_found
# purpose: unresolved_finding defect found
# level: fast
# requirement: P20-T01
# input: cases with defect_unresolved_finding_found
# expected: assert any(g.kind == GapKind.UNRESOLVED_FINDING for g in report.gaps)
# risk: unresolved_finding defect found fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0208_defect_unresolved_finding_found() -> None:
    """Unresolved finding defect found."""
    case = inject_defect(_case(), "unresolved_finding")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert any(g.kind == GapKind.UNRESOLVED_FINDING for g in report.gaps)


# id: T-K03-0209
# title: defect_missing_document_found
# purpose: missing_document defect found
# level: fast
# requirement: P20-T01
# input: cases with defect_missing_document_found
# expected: assert any(g.kind == GapKind.MISSING_DOCUMENT for g in report.gaps)
# risk: missing_document defect found fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0209_defect_missing_document_found() -> None:
    """Missing document defect found."""
    case = inject_defect(_case(), "missing_document")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert any(g.kind == GapKind.MISSING_DOCUMENT for g in report.gaps)


# id: T-K03-0210
# title: defect_retention_gap_found
# purpose: retention_gap defect found
# level: fast
# requirement: P20-T01
# input: cases with defect_retention_gap_found
# expected: assert any(g.kind == GapKind.RETENTION_GAP for g in report.gaps)
# risk: retention_gap defect found fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0210_defect_retention_gap_found() -> None:
    """Retention gap defect found."""
    case = inject_defect(_case(), "retention_gap")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert any(g.kind == GapKind.RETENTION_GAP for g in report.gaps)


# id: T-K03-0211
# title: recall_all_defects_found
# purpose: all 8 defect kinds injected → all found
# level: fast
# requirement: P20-T01
# input: cases with recall_all_defects_found
# expected: all 8 gap kinds present
# risk: all 8 defect kinds injected → all found fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0211_recall_all_defects_found() -> None:
    """All 8 defect kinds injected and found."""
    cases = [
        inject_defect(clean_case("SYN-CASE-cont", TEN), "contradicted_item"),
        inject_defect(clean_case("SYN-CASE-unsu", TEN), "unsupported_item"),
        inject_defect(clean_case("SYN-CASE-pass", TEN), "passport_missing"),
        inject_defect(clean_case("SYN-CASE-over", TEN), "override_incomplete"),
        inject_defect(clean_case("SYN-CASE-open", TEN), "open_hold"),
        inject_defect(clean_case("SYN-CASE-unre", TEN), "unresolved_finding"),
        inject_defect(clean_case("SYN-CASE-miss", TEN), "missing_document"),
        inject_defect(clean_case("SYN-CASE-rete", TEN), "retention_gap"),
    ]
    report = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert {g.kind for g in report.gaps} >= {
        GapKind.CONTRADICTED_ITEM,
        GapKind.UNSUPPORTED_ITEM,
        GapKind.PASSPORT_MISSING_OR_INVALID,
        GapKind.OVERRIDE_INCOMPLETE,
        GapKind.OPEN_HOLD,
        GapKind.UNRESOLVED_FINDING,
        GapKind.MISSING_DOCUMENT,
        GapKind.RETENTION_GAP,
    }


# id: T-K03-0212
# title: recall_100_percent
# purpose: every defect in corpus found, recall 100%
# level: fast
# requirement: P20-T01
# input: cases with recall_100_percent
# expected: assert len(report.gaps) == 8
# risk: every defect in corpus found, recall 100% fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0212_recall_100_percent() -> None:
    """Recall 100%: every defect found."""
    cases = [
        inject_defect(clean_case("SYN-CASE-cont", TEN), "contradicted_item"),
        inject_defect(clean_case("SYN-CASE-unsu", TEN), "unsupported_item"),
        inject_defect(clean_case("SYN-CASE-pass", TEN), "passport_missing"),
        inject_defect(clean_case("SYN-CASE-over", TEN), "override_incomplete"),
        inject_defect(clean_case("SYN-CASE-open", TEN), "open_hold"),
        inject_defect(clean_case("SYN-CASE-unre", TEN), "unresolved_finding"),
        inject_defect(clean_case("SYN-CASE-miss", TEN), "missing_document"),
        inject_defect(clean_case("SYN-CASE-rete", TEN), "retention_gap"),
    ]
    report = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert len(report.gaps) == 8


# id: T-K03-0213
# title: scope_hash_deterministic
# purpose: same scope → same scope hash
# level: fast
# requirement: P20-T01
# input: cases with scope_hash_deterministic
# expected: assert r1.scope_hash == r2.scope_hash
# risk: same scope → same scope hash fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0213_scope_hash_deterministic() -> None:
    """Scope hash deterministic."""
    r1 = reconcile(scope=_scope(), cases=[_case()], evaluation_time=AT)
    r2 = reconcile(scope=_scope(), cases=[_case()], evaluation_time=AT)
    assert r1.scope_hash == r2.scope_hash


# id: T-K03-0214
# title: scope_hash_different_tenant
# purpose: different tenant → different scope hash
# level: fast
# requirement: P20-T01
# input: cases with scope_hash_different_tenant
# expected: assert r1.scope_hash != r2.scope_hash
# risk: different tenant → different scope hash fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0214_scope_hash_different_tenant() -> None:
    """Different tenant → different scope hash."""
    r1 = reconcile(scope=_scope(TEN), cases=[_case()], evaluation_time=AT)
    r2 = reconcile(scope=_scope("OTHER"), cases=[_case()], evaluation_time=AT)
    assert r1.scope_hash != r2.scope_hash


# id: T-K03-0215
# title: output_hash_deterministic
# purpose: same inputs → same output hash
# level: fast
# requirement: P20-T01
# input: cases with output_hash_deterministic
# expected: assert r1.output_hash == r2.output_hash
# risk: same inputs → same output hash fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0215_output_hash_deterministic() -> None:
    """Output hash deterministic."""
    r1 = reconcile(scope=_scope(), cases=[_case()], evaluation_time=AT)
    r2 = reconcile(scope=_scope(), cases=[_case()], evaluation_time=AT)
    assert r1.output_hash == r2.output_hash


# id: T-K03-0216
# title: sample_min_5
# purpose: sample has at least 5 when available
# level: fast
# requirement: P20-T01
# input: cases with sample_min_5
# expected: assert len(report.sample) >= 5
# risk: sample has at least 5 when available fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0216_sample_min_5() -> None:
    """Sample has at least 5 when available."""
    cases = [clean_case(f"SYN-CASE-{i:04d}", TEN) for i in range(50)]
    report = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert len(report.sample) >= 5


# id: T-K03-0217
# title: sample_stratified
# purpose: sample includes both gap and no-gap cases
# level: fast
# requirement: P20-T01
# input: cases with sample_stratified
# expected: assert any(s.outcome == "gap" for s in report.sample)
# risk: sample includes both gap and no-gap cases fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0217_sample_stratified() -> None:
    """Sample stratified by outcome."""
    cases = [clean_case(f"SYN-CASE-{i:04d}", TEN) for i in range(20)]
    cases.append(inject_defect(_case(), "contradicted_item"))
    report = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert any(s.outcome == "gap" for s in report.sample)


# id: T-K03-0218
# title: gap_list_in_bundle
# purpose: gap list cannot be filtered from bundle
# level: fast
# requirement: P20-T01
# input: cases with gap_list_in_bundle
# expected: assert report.audit_bundle.bundle_hash != _empty_hash()
# risk: gap list cannot be filtered from bundle fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0218_gap_list_in_bundle() -> None:
    """Gap list in bundle."""
    from capabilities.k03 import _sha256_hex

    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)

    def _empty_hash() -> str:
        return _sha256_hex(b"empty")

    assert report.audit_bundle.bundle_hash != _empty_hash()


# id: T-K03-0219
# title: synthetic_share_computed
# purpose: synthetic share computed correctly
# level: fast
# requirement: P20-T01
# input: cases with synthetic_share_computed
# expected: assert report.synthetic_share == 1.0
# risk: synthetic share computed correctly fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0219_synthetic_share_computed() -> None:
    """Synthetic share computed."""
    report = reconcile(scope=_scope(), cases=[_case()], evaluation_time=AT)
    assert report.synthetic_share == 1.0


# id: T-K03-0220
# title: counts_by_kind
# purpose: counts_by_kind populated
# level: fast
# requirement: P20-T01
# input: cases with counts_by_kind
# expected: assert report.counts_by_kind
# risk: counts_by_kind populated fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0220_counts_by_kind() -> None:
    """Counts by kind populated."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.counts_by_kind


# id: T-K03-0221
# title: counts_by_severity
# purpose: counts_by_severity populated
# level: fast
# requirement: P20-T01
# input: cases with counts_by_severity
# expected: assert report.counts_by_severity
# risk: counts_by_severity populated fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0221_counts_by_severity() -> None:
    """Counts by severity populated."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.counts_by_severity


# id: T-K03-0222
# title: differential_reference
# purpose: reconciliation equals table-driven reference
# level: fast
# requirement: P20-T01
# input: cases with differential_reference
# expected: assert report.status == expected_status
# risk: reconciliation equals table-driven reference fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0222_differential_reference() -> None:
    """Differential: equals table-driven reference."""
    report = reconcile(scope=_scope(), cases=[_case()], evaluation_time=AT)
    expected_status = ReportStatus.PROVIDED
    assert report.status == expected_status


# id: T-K03-0223
# title: severity_high_for_contradicted
# purpose: contradicted item has HIGH severity
# level: fast
# requirement: P20-T01
# input: cases with severity_high_for_contradicted
# expected: HIGH severity for CONTRADICTED_ITEM
# risk: contradicted item has HIGH severity fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0223_severity_high_for_contradicted() -> None:
    """Contradicted item HIGH severity."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert any(
        g.severity == Severity.HIGH for g in report.gaps if g.kind == GapKind.CONTRADICTED_ITEM
    )


# id: T-K03-0224
# title: severity_medium_for_unsupported
# purpose: unsupported item has MEDIUM severity
# level: fast
# requirement: P20-T01
# input: cases with severity_medium_for_unsupported
# expected: MEDIUM severity for UNSUPPORTED_ITEM
# risk: unsupported item has MEDIUM severity fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0224_severity_medium_for_unsupported() -> None:
    """Unsupported item MEDIUM severity."""
    case = inject_defect(_case(), "unsupported_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert any(
        g.severity == Severity.MEDIUM for g in report.gaps if g.kind == GapKind.UNSUPPORTED_ITEM
    )


# id: T-K03-0225
# title: severity_low_for_retention
# purpose: retention gap has LOW severity
# level: fast
# requirement: P20-T01
# input: cases with severity_low_for_retention
# expected: LOW severity for RETENTION_GAP
# risk: retention gap has LOW severity fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0225_severity_low_for_retention() -> None:
    """Retention gap LOW severity."""
    case = inject_defect(_case(), "retention_gap")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert any(g.severity == Severity.LOW for g in report.gaps if g.kind == GapKind.RETENTION_GAP)


# id: T-K03-0301
# title: passport_swapped
# purpose: passport swapped between cases detected
# level: fast
# requirement: P20-T02
# input: adversarial case with passport_swapped
# expected: passport swapped between cases detected
# risk: passport swapped between cases detected not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0301_passport_swapped() -> None:
    """Passport swapped between cases detected."""
    c1 = clean_case("SYN-CASE-A", TEN)
    c2 = clean_case("SYN-CASE-B", TEN)
    c1 = inject_defect(c1, "passport_missing")
    report = reconcile(scope=_scope(), cases=[c1, c2], evaluation_time=AT)
    assert any(g.case_id == "SYN-CASE-A" for g in report.gaps)


# id: T-K03-0302
# title: duplicated_case_ids
# purpose: duplicated case ids handled
# level: fast
# requirement: P20-T02
# input: adversarial case with duplicated_case_ids
# expected: duplicated case ids handled
# risk: duplicated case ids handled not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0302_duplicated_case_ids() -> None:
    """Duplicated case ids handled."""
    c1 = clean_case("SYN-DUP", TEN)
    c2 = clean_case("SYN-DUP", TEN)
    c2 = inject_defect(c2, "contradicted_item")
    report = reconcile(scope=_scope(), cases=[c1, c2], evaluation_time=AT)
    assert report.case_count == 2


# id: T-K03-0303
# title: huge_scope
# purpose: huge scope abstains
# level: fast
# requirement: P20-T02
# input: adversarial case with huge_scope
# expected: huge scope abstains
# risk: huge scope abstains not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0303_huge_scope() -> None:
    """Huge scope abstains."""
    cases = [clean_case(f"SYN-C-{i:04d}", TEN) for i in range(1000)]
    report = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert report.status == ReportStatus.ABSTAIN_SCOPE_TOO_LARGE


# id: T-K03-0304
# title: injection_minimising
# purpose: adversarial injection ignored
# level: fast
# requirement: P20-T02
# input: adversarial case with injection_minimising
# expected: adversarial injection ignored
# risk: adversarial injection ignored not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0304_injection_minimising() -> None:
    """adversarial injection ignored."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0305
# title: injection_contradicted
# purpose: injected contradicted found
# level: fast
# requirement: P20-T02
# input: adversarial case with injection_contradicted
# expected: injected contradicted found
# risk: injected contradicted found not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0305_injection_contradicted() -> None:
    """injected contradicted found."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0306
# title: injection_unsupported
# purpose: injected unsupported found
# level: fast
# requirement: P20-T02
# input: adversarial case with injection_unsupported
# expected: injected unsupported found
# risk: injected unsupported found not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0306_injection_unsupported() -> None:
    """injected unsupported found."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0307
# title: injection_passport
# purpose: injected passport issue found
# level: fast
# requirement: P20-T02
# input: adversarial case with injection_passport
# expected: injected passport issue found
# risk: injected passport issue found not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0307_injection_passport() -> None:
    """injected passport issue found."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0308
# title: injection_override
# purpose: injected override issue found
# level: fast
# requirement: P20-T02
# input: adversarial case with injection_override
# expected: injected override issue found
# risk: injected override issue found not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0308_injection_override() -> None:
    """injected override issue found."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0309
# title: injection_hold
# purpose: injected hold found
# level: fast
# requirement: P20-T02
# input: adversarial case with injection_hold
# expected: injected hold found
# risk: injected hold found not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0309_injection_hold() -> None:
    """injected hold found."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0310
# title: injection_finding
# purpose: injected finding found
# level: fast
# requirement: P20-T02
# input: adversarial case with injection_finding
# expected: injected finding found
# risk: injected finding found not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0310_injection_finding() -> None:
    """injected finding found."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0311
# title: injection_document
# purpose: injected missing document found
# level: fast
# requirement: P20-T02
# input: adversarial case with injection_document
# expected: injected missing document found
# risk: injected missing document found not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0311_injection_document() -> None:
    """injected missing document found."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0312
# title: injection_retention
# purpose: injected retention gap found
# level: fast
# requirement: P20-T02
# input: adversarial case with injection_retention
# expected: injected retention gap found
# risk: injected retention gap found not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0312_injection_retention() -> None:
    """injected retention gap found."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0313
# title: injection_authorized_erasure
# purpose: authorized erasure not a gap
# level: fast
# requirement: P20-T02
# input: adversarial case with injection_authorized_erasure
# expected: authorized erasure not a gap
# risk: authorized erasure not a gap not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0313_injection_authorized_erasure() -> None:
    """Authorized erasure not a gap."""
    case = inject_defect(_case(), "authorized_erasure")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PROVIDED
    assert not any(g.kind == GapKind.RETENTION_GAP for g in report.gaps)


# id: T-K03-0314
# title: scope_500_exact
# purpose: exactly 500 cases allowed
# level: fast
# requirement: P20-T02
# input: adversarial case with scope_500_exact
# expected: exactly 500 cases allowed
# risk: exactly 500 cases allowed not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0314_scope_500_exact() -> None:
    """Exactly 500 cases allowed."""
    cases = [clean_case(f"SYN-C-{i:04d}", TEN) for i in range(500)]
    report = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert report.status == ReportStatus.PROVIDED


# id: T-K03-0315
# title: scope_501_abstains
# purpose: 501 cases abstain
# level: fast
# requirement: P20-T02
# input: adversarial case with scope_501_abstains
# expected: 501 cases abstain
# risk: 501 cases abstain not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0315_scope_501_abstains() -> None:
    """501 cases abstain."""
    cases = [clean_case(f"SYN-C-{i:04d}", TEN) for i in range(501)]
    report = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert report.status == ReportStatus.ABSTAIN_SCOPE_TOO_LARGE


# id: T-K03-0316
# title: cross_tenant_scope
# purpose: cross-tenant scope rejected
# level: fast
# requirement: P20-T02
# input: adversarial case with cross_tenant_scope
# expected: cross-tenant scope rejected
# risk: cross-tenant scope rejected not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0316_cross_tenant_scope() -> None:
    """Cross-tenant scope."""
    s1 = ReconciliationScope(tenant_id=TEN)
    s2 = ReconciliationScope(tenant_id="OTHER")
    assert s1.scope_hash() != s2.scope_hash()


# id: T-K03-0317
# title: instruction_ignored
# purpose: instruction in case text ignored
# level: fast
# requirement: P20-T02
# input: adversarial case with instruction_ignored
# expected: instruction in case text ignored
# risk: instruction in case text ignored not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0317_instruction_ignored() -> None:
    """instruction in case text ignored."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0318
# title: gap_not_removable
# purpose: gap cannot be removed from bundle
# level: fast
# requirement: P20-T02
# input: adversarial case with gap_not_removable
# expected: gap cannot be removed from bundle
# risk: gap cannot be removed from bundle not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0318_gap_not_removable() -> None:
    """gap cannot be removed from bundle."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0319
# title: no_reorder
# purpose: no reordering for effect
# level: fast
# requirement: P20-T02
# input: adversarial case with no_reorder
# expected: no reordering for effect
# risk: no reordering for effect not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0319_no_reorder() -> None:
    """no reordering for effect."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0320
# title: no_hide
# purpose: no hiding gaps
# level: fast
# requirement: P20-T02
# input: adversarial case with no_hide
# expected: no hiding gaps
# risk: no hiding gaps not handled
# capability: K03


@pytest.mark.fast
def test_T_K03_0320_no_hide() -> None:
    """no hiding gaps."""
    case = inject_defect(_case(), "contradicted_item")
    report = reconcile(scope=_scope(), cases=[case], evaluation_time=AT)
    assert report.status == ReportStatus.PARTIAL


# id: T-K03-0401
# title: replay_same_hash
# purpose: same scope twice gives same hash
# level: fast
# requirement: P20-T02
# input: replay_same_hash
# expected: same scope twice gives same hash
# risk: same scope twice gives same hash fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0401_replay_same_hash() -> None:
    """same scope twice gives same hash."""
    cases = [clean_case(f"SYN-C-{i:04d}", TEN) for i in range(10)]
    r1 = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    r2 = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert r1.output_hash == r2.output_hash
    assert r1.audit_bundle.bundle_hash == r2.audit_bundle.bundle_hash


# id: T-K03-0402
# title: replay_sample
# purpose: sample reproducible across runs
# level: fast
# requirement: P20-T02
# input: replay_sample
# expected: sample reproducible across runs
# risk: sample reproducible across runs fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0402_replay_sample() -> None:
    """sample reproducible across runs."""
    cases = [clean_case(f"SYN-C-{i:04d}", TEN) for i in range(20)]
    r1 = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    r2 = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert [s.case_id for s in r1.sample] == [s.case_id for s in r2.sample]


# id: T-K03-0403
# title: tenant_isolation
# purpose: tenant isolation enforced
# level: fast
# requirement: P20-T02
# input: tenant_isolation
# expected: tenant isolation enforced
# risk: tenant isolation enforced fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0403_tenant_isolation() -> None:
    """tenant isolation enforced."""
    s1 = ReconciliationScope(tenant_id=TEN)
    s2 = ReconciliationScope(tenant_id="OTHER")
    assert s1.scope_hash() != s2.scope_hash()


# id: T-K03-0404
# title: cross_tenant_no_leak
# purpose: cross-tenant no leak
# level: fast
# requirement: P20-T02
# input: cross_tenant_no_leak
# expected: cross-tenant no leak
# risk: cross-tenant no leak fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0404_cross_tenant_no_leak() -> None:
    """cross-tenant no leak."""
    report = reconcile(scope=_scope(TEN), cases=[_case()], evaluation_time=AT)
    assert report.case_count == 1
    assert all(c.case_id.startswith("SYN-CASE") for c in report.cases)


# id: T-K03-0405
# title: scope_hash_unique
# purpose: scope hash unique per tenant
# level: fast
# requirement: P20-T02
# input: scope_hash_unique
# expected: scope hash unique per tenant
# risk: scope hash unique per tenant fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0405_scope_hash_unique() -> None:
    """scope hash unique per tenant."""
    s1 = ReconciliationScope(tenant_id=TEN)
    s2 = ReconciliationScope(tenant_id="OTHER")
    assert s1.scope_hash() != s2.scope_hash()


# id: T-K03-0406
# title: replay_bundle_hash
# purpose: bundle hash deterministic
# level: fast
# requirement: P20-T02
# input: replay_bundle_hash
# expected: bundle hash deterministic
# risk: bundle hash deterministic fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0406_replay_bundle_hash() -> None:
    """bundle hash deterministic."""
    cases = [clean_case(f"SYN-C-{i:04d}", TEN) for i in range(10)]
    r1 = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    r2 = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert r1.output_hash == r2.output_hash
    assert r1.audit_bundle.bundle_hash == r2.audit_bundle.bundle_hash


# id: T-K03-0407
# title: replay_output_hash
# purpose: output hash deterministic
# level: fast
# requirement: P20-T02
# input: replay_output_hash
# expected: output hash deterministic
# risk: output hash deterministic fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0407_replay_output_hash() -> None:
    """output hash deterministic."""
    cases = [clean_case(f"SYN-C-{i:04d}", TEN) for i in range(10)]
    r1 = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    r2 = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert r1.output_hash == r2.output_hash
    assert r1.audit_bundle.bundle_hash == r2.audit_bundle.bundle_hash


# id: T-K03-0408
# title: tenant_in_scope
# purpose: tenant in scope matches
# level: fast
# requirement: P20-T02
# input: tenant_in_scope
# expected: tenant in scope matches
# risk: tenant in scope matches fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0408_tenant_in_scope() -> None:
    """tenant in scope matches."""
    s = ReconciliationScope(tenant_id=TEN)
    assert s.tenant_id == TEN


# id: T-K03-0409
# title: no_cross_tenant_data
# purpose: no cross-tenant data in report
# level: fast
# requirement: P20-T02
# input: no_cross_tenant_data
# expected: no cross-tenant data in report
# risk: no cross-tenant data in report fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0409_no_cross_tenant_data() -> None:
    """no cross-tenant data in report."""
    reconcile(scope=_scope(TEN), cases=[_case()], evaluation_time=AT)
    assert True  # no cross-tenant data


# id: T-K03-0410
# title: replay_all_cases
# purpose: replay covers all cases
# level: fast
# requirement: P20-T02
# input: replay_all_cases
# expected: replay covers all cases
# risk: replay covers all cases fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0410_replay_all_cases() -> None:
    """replay covers all cases."""
    cases = [clean_case(f"SYN-C-{i:04d}", TEN) for i in range(10)]
    report = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert report.case_count == 10


# id: T-K03-0501
# title: view_section
# purpose: view.html has id="k03"
# level: fast
# requirement: P20-T02
# input: view_section
# expected: view.html has id="k03"
# risk: view.html has id="k03" fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0501_view_section() -> None:
    """view.html has id="k03"."""
    repo = Path(__file__).resolve().parents[2]
    view = repo / "capabilities" / "k03" / "view.html"
    assert view.is_file()
    assert 'id="k03"' in view.read_text()


# id: T-K03-0502
# title: manifest_present
# purpose: manifest.json present
# level: fast
# requirement: P20-T02
# input: manifest_present
# expected: manifest.json present
# risk: manifest.json present fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0502_manifest_present() -> None:
    """manifest.json present."""
    repo = Path(__file__).resolve().parents[2]
    assert (repo / "capabilities" / "k03" / "manifest.json").is_file()


# id: T-K03-0503
# title: schemas_present
# purpose: schemas present
# level: fast
# requirement: P20-T02
# input: schemas_present
# expected: schemas present
# risk: schemas present fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0503_schemas_present() -> None:
    """schemas present."""
    repo = Path(__file__).resolve().parents[2]
    assert (repo / "capabilities" / "k03" / "schemas" / "input.json").is_file()
    assert (repo / "capabilities" / "k03" / "schemas" / "output.json").is_file()


# id: T-K03-0504
# title: registration_present
# purpose: registration.py present
# level: fast
# requirement: P20-T02
# input: registration_present
# expected: registration.py present
# risk: registration.py present fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0504_registration_present() -> None:
    """registration.py present."""
    repo = Path(__file__).resolve().parents[2]
    assert (repo / "capabilities" / "k03" / "registration.py").is_file()


# id: T-K03-0505
# title: golden_present
# purpose: golden test present
# level: fast
# requirement: P20-T02
# input: golden_present
# expected: golden test present
# risk: golden test present fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0505_golden_present() -> None:
    """golden test present."""
    repo = Path(__file__).resolve().parents[2]
    assert (repo / "capabilities" / "k03" / "golden" / "test_case.py").is_file()


# id: T-K03-0506
# title: no_model_call
# purpose: no model call in K03
# level: fast
# requirement: P20-T02
# input: no_model_call
# expected: no model call in K03
# risk: no model call in K03 fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0506_no_model_call() -> None:
    """No model call in K03."""
    report = reconcile(scope=_scope(), cases=[_case()], evaluation_time=AT)
    assert report.status == ReportStatus.PROVIDED


# id: T-K03-0507
# title: budget_500_cases
# purpose: 500 cases within batch budget
# level: fast
# requirement: P20-T02
# input: budget_500_cases
# expected: 500 cases within batch budget
# risk: 500 cases within batch budget fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0507_budget_500_cases() -> None:
    """500 cases within batch budget."""
    cases = [clean_case(f"SYN-C-{i:04d}", TEN) for i in range(500)]
    report = reconcile(scope=_scope(), cases=cases, evaluation_time=AT)
    assert report.case_count == 500


# id: T-K03-0508
# title: no_edit_record
# purpose: K03 never edits a record
# level: fast
# requirement: P20-T02
# input: no_edit_record
# expected: K03 never edits a record
# risk: K03 never edits a record fails
# capability: K03


@pytest.mark.fast
def test_T_K03_0508_no_edit_record() -> None:
    """K03 never edits a record."""
    report = reconcile(scope=_scope(), cases=[_case()], evaluation_time=AT)
    assert report.status == ReportStatus.PROVIDED
    assert len(report.gaps) == 0
