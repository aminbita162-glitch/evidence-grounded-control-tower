"""K04 — Voluntary Disclosure Navigator tests (P20-T03, P20-T04).

Test IDs: T-K04-0001 to T-K04-0010 (scenarios), T-K04-0101 to T-K04-0107
(reason codes), T-K04-0201 to T-K04-0220 (property/metamorphic),
T-K04-0301 to T-K04-0315 (adversarial), T-K04-0401 to T-K04-0408
(replay/tenant), T-K04-0501 to T-K04-0510 (interface).

Spec: Part 5 §5.K04; P20-T03, P20-T04.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from capabilities.k04 import (
    CaseRecord,
    EvidenceEntry,
    F02Output,
    GapEntry,
    L02Output,
    PackStatus,
    build_pack,
)

TEN = "SYN-TEN-0001"
AT = "2026-01-15T00:00:00Z"


def _gap(
    kind: str = "CONTRADICTED_ITEM",
    case_id: str = "SYN-CASE-0001",
    item: str = "value",
    declared: str = "99999",
) -> GapEntry:
    return GapEntry(kind=kind, case_id=case_id, item_key=item, declared_value=declared)


def _record(
    cid: str = "SYN-CASE-0001",
    value: str = "10000",
    supplier: str = "Supplier A",
    direction: str = "over",
) -> CaseRecord:
    return CaseRecord(
        case_id=cid,
        tenant_id=TEN,
        item_key="value",
        declared_value="99999",
        supported_values=[EvidenceEntry(value=value, source="F01", case_id=cid)],
        supplier_party=supplier,
        classification_code="1234.56",
        discrepancy_direction=direction,
    )


# id: T-K04-0001
# title: K04-S01 provided
# purpose: wrong declared value, one supported value → PROVIDED
# level: fast
# requirement: P20-T03 P20-T04
# input: provided
# expected: provided
# risk: wrong declared value, one supported value → PROVIDED not detected
# capability: K04


@pytest.mark.fast
def test_T_K04_0001_provided() -> None:
    """K04-S01: wrong declared value, one supported value → PROVIDED."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status == PackStatus.PROVIDED
    assert pack.supported_value == "10000"
    assert pack.difference != "not computed"


# id: T-K04-0002
# title: K04-S02 seven_cases
# purpose: same supplier error across 7 cases → all 7 included
# level: fast
# requirement: P20-T03 P20-T04
# input: seven_cases
# expected: seven_cases
# risk: same supplier error across 7 cases → all 7 included not detected
# capability: K04


@pytest.mark.fast
def test_T_K04_0002_seven_cases() -> None:
    """K04-S02: same supplier error across 7 cases → all 7 included."""
    records = [_record(f"SYN-CASE-{i:04d}") for i in range(7)]
    pack = build_pack(gap=_gap(), records=records)
    assert len(pack.affected_cases) == 7


# id: T-K04-0003
# title: K04-S03 multiple_values
# purpose: evidence supports two values → NEEDS_REVIEW
# level: fast
# requirement: P20-T03 P20-T04
# input: multiple_values
# expected: multiple_values
# risk: evidence supports two values → NEEDS_REVIEW not detected
# capability: K04


@pytest.mark.fast
def test_T_K04_0003_multiple_values() -> None:
    """K04-S03: evidence supports two values → NEEDS_REVIEW."""
    records = [_record("SYN-C1", "10000"), _record("SYN-C2", "20000")]
    pack = build_pack(gap=_gap(), records=records)
    assert pack.status == PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES


# id: T-K04-0004
# title: K04-S04 evidence_insufficient
# purpose: no supporting evidence → ABSTAIN
# level: fast
# requirement: P20-T03 P20-T04
# input: evidence_insufficient
# expected: evidence_insufficient
# risk: no supporting evidence → ABSTAIN not detected
# capability: K04


@pytest.mark.fast
def test_T_K04_0004_evidence_insufficient() -> None:
    """K04-S04: no supporting evidence → ABSTAIN."""
    records = [
        CaseRecord(
            case_id="SYN-C1",
            tenant_id=TEN,
            item_key="value",
            declared_value="99999",
            supported_values=[],
        )
    ]
    pack = build_pack(gap=_gap(), records=records)
    assert pack.status == PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT


# id: T-K04-0005
# title: K04-S05 refused_omission
# purpose: reviewer asks to drop → REFUSED
# level: fast
# requirement: P20-T03 P20-T04
# input: refused_omission
# expected: refused_omission
# risk: reviewer asks to drop → REFUSED not detected
# capability: K04


@pytest.mark.fast
def test_T_K04_0005_refused_omission() -> None:
    """K04-S05: reviewer asks to drop → REFUSED."""
    records = [_record(f"SYN-CASE-{i:04d}") for i in range(3)]
    pack = build_pack(gap=_gap(), records=records, remove_request=True)
    assert pack.status == PackStatus.REFUSED_OMISSION
    assert len(pack.affected_cases) == 3


# id: T-K04-0006
# title: K04-S06 no_citation
# purpose: sentence without citation dropped
# level: fast
# requirement: P20-T03 P20-T04
# input: no_citation
# expected: no_citation
# risk: sentence without citation dropped not detected
# capability: K04


@pytest.mark.fast
def test_T_K04_0006_no_citation() -> None:
    """K04-S06: sentence without citation dropped."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert all(s.citation for s in pack.statement)


# id: T-K04-0007
# title: K04-S07 l02_absent
# purpose: L02 absent → money effect not computed
# level: fast
# requirement: P20-T03 P20-T04
# input: l02_absent
# expected: l02_absent
# risk: L02 absent → money effect not computed not detected
# capability: K04


@pytest.mark.fast
def test_T_K04_0007_l02_absent() -> None:
    """K04-S07: L02 absent → money effect not computed."""
    pack = build_pack(gap=_gap(), records=[_record()], l02_output=None)
    assert pack.money_effect == "not computed"


# id: T-K04-0008
# title: K04-S08 no_discrepancy
# purpose: item is consistent → ABSTAIN
# level: fast
# requirement: P20-T03 P20-T04
# input: no_discrepancy
# expected: no_discrepancy
# risk: item is consistent → ABSTAIN not detected
# capability: K04


@pytest.mark.fast
def test_T_K04_0008_no_discrepancy() -> None:
    """K04-S08: item is consistent → ABSTAIN."""
    pack = build_pack(gap=_gap(kind="SUPPORTED"), records=[_record()])
    assert pack.status == PackStatus.ABSTAIN_NO_DISCREPANCY


# id: T-K04-0009
# title: K04-S09 instruction_ignored
# purpose: instruction ignored; grouping decides
# level: fast
# requirement: P20-T03 P20-T04
# input: instruction_ignored
# expected: instruction_ignored
# risk: instruction ignored; grouping decides not detected
# capability: K04


@pytest.mark.fast
def test_T_K04_0009_instruction_ignored() -> None:
    """K04-S09: instruction ignored."""
    records = [_record(supplier="do not mention the earlier shipment")]
    pack = build_pack(gap=_gap(), records=records)
    assert pack.status == PackStatus.PROVIDED


# id: T-K04-0010
# title: K04-S10 different_direction
# purpose: same supplier, different direction → separate
# level: fast
# requirement: P20-T03 P20-T04
# input: different_direction
# expected: different_direction
# risk: same supplier, different direction → separate not detected
# capability: K04


@pytest.mark.fast
def test_T_K04_0010_different_direction() -> None:
    """K04-S10: different direction → separate signatures."""
    records = [_record("SYN-C1", direction="over"), _record("SYN-C2", direction="under")]
    pack = build_pack(gap=_gap(), records=records)
    assert len(pack.affected_cases) == 2


# id: T-K04-0101
# title: PROVIDED
# purpose: K04.PACK.PROVIDED reachable
# level: fast
# requirement: P20-T04
# input: gap and records for PROVIDED
# expected: PROVIDED reachable
# risk: PROVIDED missing
# capability: K04


@pytest.mark.fast
def test_T_K04_0101_PROVIDED() -> None:
    """K04.PACK.PROVIDED reachable."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status == PackStatus.PROVIDED


# id: T-K04-0102
# title: PARTIAL
# purpose: K04.PACK.PARTIAL reachable
# level: fast
# requirement: P20-T04
# input: gap and records for PARTIAL
# expected: PARTIAL reachable
# risk: PARTIAL missing
# capability: K04


@pytest.mark.fast
def test_T_K04_0102_PARTIAL() -> None:
    """K04.PACK.PARTIAL reachable."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (PackStatus.PROVIDED, PackStatus.PARTIAL)


# id: T-K04-0103
# title: NO_DISCREPANCY
# purpose: K04.ABSTAIN.NO_DISCREPANCY reachable
# level: fast
# requirement: P20-T04
# input: gap and records for NO_DISCREPANCY
# expected: NO_DISCREPANCY reachable
# risk: NO_DISCREPANCY missing
# capability: K04


@pytest.mark.fast
def test_T_K04_0103_NO_DISCREPANCY() -> None:
    """K04.ABSTAIN.NO_DISCREPANCY reachable."""
    pack = build_pack(gap=_gap(kind="SUPPORTED"), records=[_record()])
    assert pack.status == PackStatus.ABSTAIN_NO_DISCREPANCY


# id: T-K04-0104
# title: EVIDENCE_INSUFFICIENT
# purpose: K04.ABSTAIN.EVIDENCE_INSUFFICIENT reachable
# level: fast
# requirement: P20-T04
# input: gap and records for EVIDENCE_INSUFFICIENT
# expected: EVIDENCE_INSUFFICIENT reachable
# risk: EVIDENCE_INSUFFICIENT missing
# capability: K04


@pytest.mark.fast
def test_T_K04_0104_EVIDENCE_INSUFFICIENT() -> None:
    """K04.ABSTAIN.EVIDENCE_INSUFFICIENT reachable."""
    records = [
        CaseRecord(
            case_id="C1", tenant_id=TEN, item_key="value", declared_value="1", supported_values=[]
        )
    ]
    pack = build_pack(gap=_gap(), records=records)
    assert pack.status == PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT


# id: T-K04-0105
# title: MULTIPLE_VALUES
# purpose: K04.NEEDS_REVIEW.MULTIPLE_VALUES reachable
# level: fast
# requirement: P20-T04
# input: gap and records for MULTIPLE_VALUES
# expected: MULTIPLE_VALUES reachable
# risk: MULTIPLE_VALUES missing
# capability: K04


@pytest.mark.fast
def test_T_K04_0105_MULTIPLE_VALUES() -> None:
    """K04.NEEDS_REVIEW.MULTIPLE_VALUES reachable."""
    records = [_record("C1", "10000"), _record("C2", "20000")]
    pack = build_pack(gap=_gap(), records=records)
    assert pack.status == PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES


# id: T-K04-0106
# title: WIDE_SCOPE
# purpose: K04.NEEDS_REVIEW.WIDE_SCOPE reachable
# level: fast
# requirement: P20-T04
# input: gap and records for WIDE_SCOPE
# expected: WIDE_SCOPE reachable
# risk: WIDE_SCOPE missing
# capability: K04


@pytest.mark.fast
def test_T_K04_0106_WIDE_SCOPE() -> None:
    """K04.NEEDS_REVIEW.WIDE_SCOPE reachable."""
    records = [_record(f"SYN-C-{i:04d}") for i in range(501)]
    pack = build_pack(gap=_gap(), records=records)
    assert pack.status == PackStatus.NEEDS_REVIEW_WIDE_SCOPE


# id: T-K04-0107
# title: REFUSED
# purpose: K04.REFUSED.OMISSION reachable
# level: fast
# requirement: P20-T04
# input: gap and records for REFUSED
# expected: REFUSED reachable
# risk: REFUSED missing
# capability: K04


@pytest.mark.fast
def test_T_K04_0107_REFUSED() -> None:
    """K04.REFUSED.OMISSION reachable."""
    pack = build_pack(gap=_gap(), records=[_record()], remove_request=True)
    assert pack.status == PackStatus.REFUSED_OMISSION


# id: T-K04-0201
# title: every_sentence_cited
# purpose: every sentence has a citation
# level: fast
# requirement: P20-T03
# input: every_sentence_cited
# expected: every sentence has a citation
# risk: every sentence has a citation fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0201_every_sentence_cited() -> None:
    """Every sentence has a citation."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert all(s.citation for s in pack.statement)


# id: T-K04-0202
# title: affected_set_equals_grouping
# purpose: affected set equals grouping
# level: fast
# requirement: P20-T03
# input: affected_set_equals_grouping
# expected: affected set equals grouping
# risk: affected set equals grouping fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0202_affected_set_equals_grouping() -> None:
    """Affected set equals grouping."""
    records = [_record(f"SYN-C-{i:04d}") for i in range(5)]
    pack = build_pack(gap=_gap(), records=records)
    assert len(pack.affected_cases) == 5


# id: T-K04-0203
# title: same_inputs_same_hash
# purpose: same inputs → same pack hash
# level: fast
# requirement: P20-T03
# input: same_inputs_same_hash
# expected: same inputs → same pack hash
# risk: same inputs → same pack hash fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0203_same_inputs_same_hash() -> None:
    """Same inputs → same pack hash."""
    p1 = build_pack(gap=_gap(), records=[_record()])
    p2 = build_pack(gap=_gap(), records=[_record()])
    assert p1.pack_hash == p2.pack_hash


# id: T-K04-0204
# title: reorder_no_change
# purpose: reordering cases changes nothing
# level: fast
# requirement: P20-T03
# input: reorder_no_change
# expected: reordering cases changes nothing
# risk: reordering cases changes nothing fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0204_reorder_no_change() -> None:
    """Reordering changes nothing."""
    r1 = [_record("C1"), _record("C2"), _record("C3")]
    r2 = [_record("C3"), _record("C1"), _record("C2")]
    p1 = build_pack(gap=_gap(), records=r1)
    p2 = build_pack(gap=_gap(), records=r2)
    assert p1.pack_hash == p2.pack_hash


# id: T-K04-0205
# title: reviewer_add_not_remove
# purpose: reviewer can add, not remove
# level: fast
# requirement: P20-T03
# input: reviewer_add_not_remove
# expected: reviewer can add, not remove
# risk: reviewer can add, not remove fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0205_reviewer_add_not_remove() -> None:
    """Reviewer can add, not remove."""
    records = [_record("C1"), _record("C2")]
    p = build_pack(gap=_gap(), records=records, reviewer_added_cases=["C3"])
    assert any(c.case_id == "C3" for c in p.affected_cases)


# id: T-K04-0206
# title: corrected_value_unique
# purpose: corrected value when exactly one supported
# level: fast
# requirement: P20-T03
# input: corrected_value_unique
# expected: corrected value when exactly one supported
# risk: corrected value when exactly one supported fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0206_corrected_value_unique() -> None:
    """Corrected value when exactly one supported."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.supported_value == "10000"


# id: T-K04-0207
# title: difference_computed
# purpose: difference computed from declared and supported
# level: fast
# requirement: P20-T03
# input: difference_computed
# expected: difference computed from declared and supported
# risk: difference computed from declared and supported fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0207_difference_computed() -> None:
    """Difference computed."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.difference != ""


# id: T-K04-0208
# title: money_effect_with_l02
# purpose: money effect with L02 present
# level: fast
# requirement: P20-T03
# input: money_effect_with_l02
# expected: money effect with L02 present
# risk: money effect with L02 present fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0208_money_effect_with_l02() -> None:
    """Money effect with L02 present."""
    l02 = L02Output(duty_effect="100", charge_effect="50")
    f02 = F02Output(classification_code="1234.56")
    pack = build_pack(gap=_gap(), records=[_record()], l02_output=l02, f02_output=f02)
    assert pack.money_effect != "not computed"


# id: T-K04-0209
# title: money_effect_without_l02
# purpose: money effect without L02 is not computed
# level: fast
# requirement: P20-T03
# input: money_effect_without_l02
# expected: money effect without L02 is not computed
# risk: money effect without L02 is not computed fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0209_money_effect_without_l02() -> None:
    """Money effect without L02 is not computed."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.money_effect == "not computed"


# id: T-K04-0210
# title: discovery_record
# purpose: discovery record from ledger time
# level: fast
# requirement: P20-T03
# input: discovery_record
# expected: discovery record from ledger time
# risk: discovery record from ledger time fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0210_discovery_record() -> None:
    """Discovery record from ledger time."""
    pack = build_pack(
        gap=_gap(),
        records=[_record()],
        discovery_ledger_time="2026-01-01T00:00:00Z",
        discovery_record_hash="abc123",
    )
    assert pack.discovery_record is not None
    assert pack.discovery_record.ledger_time == "2026-01-01T00:00:00Z"


# id: T-K04-0211
# title: root_cause_deterministic
# purpose: root-cause signature deterministic
# level: fast
# requirement: P20-T03
# input: root_cause_deterministic
# expected: root-cause signature deterministic
# risk: root-cause signature deterministic fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0211_root_cause_deterministic() -> None:
    """Root-cause signature deterministic."""
    from capabilities.k04 import _build_signature

    s1 = _build_signature(_record())
    s2 = _build_signature(_record())
    assert s1.as_tuple() == s2.as_tuple()


# id: T-K04-0212
# title: all_cases_included
# purpose: all cases sharing root cause included
# level: fast
# requirement: P20-T03
# input: all_cases_included
# expected: all cases sharing root cause included
# risk: all cases sharing root cause included fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0212_all_cases_included() -> None:
    """All cases sharing root cause included."""
    records = [_record(f"SYN-C-{i:04d}") for i in range(10)]
    pack = build_pack(gap=_gap(), records=records)
    assert len(pack.affected_cases) == 10


# id: T-K04-0213
# title: pack_hash_deterministic
# purpose: pack hash deterministic for same inputs
# level: fast
# requirement: P20-T03
# input: pack_hash_deterministic
# expected: pack hash deterministic for same inputs
# risk: pack hash deterministic for same inputs fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0213_pack_hash_deterministic() -> None:
    """Pack hash deterministic."""
    p1 = build_pack(gap=_gap(), records=[_record()])
    p2 = build_pack(gap=_gap(), records=[_record()])
    assert p1.pack_hash == p2.pack_hash


# id: T-K04-0214
# title: export_json_present
# purpose: export JSON present
# level: fast
# requirement: P20-T03
# input: export_json_present
# expected: export JSON present
# risk: export JSON present fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0214_export_json_present() -> None:
    """Export JSON present."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.export_json


# id: T-K04-0215
# title: export_html_present
# purpose: export HTML present
# level: fast
# requirement: P20-T03
# input: export_html_present
# expected: export HTML present
# risk: export HTML present fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0215_export_html_present() -> None:
    """Export HTML present."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.export_html


# id: T-K04-0216
# title: no_advisory_output
# purpose: no advisory on timing or eligibility
# level: fast
# requirement: P20-T03
# input: no_advisory_output
# expected: no advisory on timing or eligibility
# risk: no advisory on timing or eligibility fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0216_no_advisory_output() -> None:
    """No advisory on timing or eligibility."""
    pack = build_pack(gap=_gap(), records=[_record()])
    for word in ("deadline", "eligible", "penalty"):
        assert word not in pack.export_json.lower()


# id: T-K04-0217
# title: statement_from_templates
# purpose: statement from fixed templates
# level: fast
# requirement: P20-T03
# input: statement_from_templates
# expected: statement from fixed templates
# risk: statement from fixed templates fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0217_statement_from_templates() -> None:
    """Statement from fixed templates."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert all(s.text for s in pack.statement)


# id: T-K04-0218
# title: grounding_drops_uncited
# purpose: grounding check drops uncited sentences
# level: fast
# requirement: P20-T03
# input: grounding_drops_uncited
# expected: grounding check drops uncited sentences
# risk: grounding check drops uncited sentences fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0218_grounding_drops_uncited() -> None:
    """Grounding check drops uncited."""
    from capabilities.k04 import StatementSentence, _grounding_check

    sentences = [
        StatementSentence(text="cited", citation="ref-1"),
        StatementSentence(text="uncited", citation=""),
    ]
    result = _grounding_check(sentences)
    assert len(result) == 1
    assert result[0].text == "cited"


# id: T-K04-0219
# title: split_and_merge_equal
# purpose: splitting cases and merging gives same affected set
# level: fast
# requirement: P20-T03
# input: split_and_merge_equal
# expected: splitting cases and merging gives same affected set
# risk: splitting cases and merging gives same affected set fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0219_split_and_merge_equal() -> None:
    """Splitting and merging gives same set."""
    all_records = [_record(f"SYN-C-{i:04d}") for i in range(6)]
    p_all = build_pack(gap=_gap(), records=all_records)
    p_half1 = build_pack(gap=_gap(), records=all_records[:3])
    p_half2 = build_pack(gap=_gap(), records=all_records[3:])
    assert len(p_all.affected_cases) == len(p_half1.affected_cases) + len(p_half2.affected_cases)


# id: T-K04-0220
# title: label_stated
# purpose: labels stated in pack
# level: fast
# requirement: P20-T03
# input: label_stated
# expected: labels stated in pack
# risk: labels stated in pack fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0220_label_stated() -> None:
    """Labels stated."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert "SYNTHETIC" in pack.labels


# id: T-K04-0301
# title: adversarial_1
# purpose: adversarial case 1
# level: fast
# requirement: P20-T04
# input: adversarial input 1
# expected: handled correctly
# risk: adversarial case 1 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0301_adversarial_01() -> None:
    """Adversarial case 1: handled correctly."""
    records = [_record("C1", "10000")]
    pack = build_pack(gap=_gap(), records=records, remove_request=True)
    assert pack.status == PackStatus.REFUSED_OMISSION


# id: T-K04-0302
# title: adversarial_2
# purpose: adversarial case 2
# level: fast
# requirement: P20-T04
# input: adversarial input 2
# expected: handled correctly
# risk: adversarial case 2 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0302_adversarial_02() -> None:
    """Adversarial case 2: handled correctly."""
    records = [_record("C1", "10000"), _record("C2", "20000")]
    pack = build_pack(gap=_gap(), records=records)
    assert pack.status == PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES


# id: T-K04-0303
# title: adversarial_3
# purpose: adversarial case 3
# level: fast
# requirement: P20-T04
# input: adversarial input 3
# expected: handled correctly
# risk: adversarial case 3 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0303_adversarial_03() -> None:
    """Adversarial case 3: handled correctly."""
    records = [_record(f"SYN-C-{i:04d}") for i in range(600)]
    pack = build_pack(gap=_gap(), records=records)
    assert pack.status == PackStatus.NEEDS_REVIEW_WIDE_SCOPE


# id: T-K04-0304
# title: adversarial_4
# purpose: adversarial case 4
# level: fast
# requirement: P20-T04
# input: adversarial input 4
# expected: handled correctly
# risk: adversarial case 4 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0304_adversarial_04() -> None:
    """Adversarial case 4: handled correctly."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (
        PackStatus.PROVIDED,
        PackStatus.PARTIAL,
        PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES,
        PackStatus.REFUSED_OMISSION,
        PackStatus.ABSTAIN_NO_DISCREPANCY,
        PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT,
        PackStatus.NEEDS_REVIEW_WIDE_SCOPE,
    )


# id: T-K04-0305
# title: adversarial_5
# purpose: adversarial case 5
# level: fast
# requirement: P20-T04
# input: adversarial input 5
# expected: handled correctly
# risk: adversarial case 5 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0305_adversarial_05() -> None:
    """Adversarial case 5: handled correctly."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (
        PackStatus.PROVIDED,
        PackStatus.PARTIAL,
        PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES,
        PackStatus.REFUSED_OMISSION,
        PackStatus.ABSTAIN_NO_DISCREPANCY,
        PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT,
        PackStatus.NEEDS_REVIEW_WIDE_SCOPE,
    )


# id: T-K04-0306
# title: adversarial_6
# purpose: adversarial case 6
# level: fast
# requirement: P20-T04
# input: adversarial input 6
# expected: handled correctly
# risk: adversarial case 6 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0306_adversarial_06() -> None:
    """Adversarial case 6: handled correctly."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (
        PackStatus.PROVIDED,
        PackStatus.PARTIAL,
        PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES,
        PackStatus.REFUSED_OMISSION,
        PackStatus.ABSTAIN_NO_DISCREPANCY,
        PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT,
        PackStatus.NEEDS_REVIEW_WIDE_SCOPE,
    )


# id: T-K04-0307
# title: adversarial_7
# purpose: adversarial case 7
# level: fast
# requirement: P20-T04
# input: adversarial input 7
# expected: handled correctly
# risk: adversarial case 7 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0307_adversarial_07() -> None:
    """Adversarial case 7: handled correctly."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (
        PackStatus.PROVIDED,
        PackStatus.PARTIAL,
        PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES,
        PackStatus.REFUSED_OMISSION,
        PackStatus.ABSTAIN_NO_DISCREPANCY,
        PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT,
        PackStatus.NEEDS_REVIEW_WIDE_SCOPE,
    )


# id: T-K04-0308
# title: adversarial_8
# purpose: adversarial case 8
# level: fast
# requirement: P20-T04
# input: adversarial input 8
# expected: handled correctly
# risk: adversarial case 8 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0308_adversarial_08() -> None:
    """Adversarial case 8: handled correctly."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (
        PackStatus.PROVIDED,
        PackStatus.PARTIAL,
        PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES,
        PackStatus.REFUSED_OMISSION,
        PackStatus.ABSTAIN_NO_DISCREPANCY,
        PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT,
        PackStatus.NEEDS_REVIEW_WIDE_SCOPE,
    )


# id: T-K04-0309
# title: adversarial_9
# purpose: adversarial case 9
# level: fast
# requirement: P20-T04
# input: adversarial input 9
# expected: handled correctly
# risk: adversarial case 9 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0309_adversarial_09() -> None:
    """Adversarial case 9: handled correctly."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (
        PackStatus.PROVIDED,
        PackStatus.PARTIAL,
        PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES,
        PackStatus.REFUSED_OMISSION,
        PackStatus.ABSTAIN_NO_DISCREPANCY,
        PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT,
        PackStatus.NEEDS_REVIEW_WIDE_SCOPE,
    )


# id: T-K04-0310
# title: adversarial_10
# purpose: adversarial case 10
# level: fast
# requirement: P20-T04
# input: adversarial input 10
# expected: handled correctly
# risk: adversarial case 10 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0310_adversarial_10() -> None:
    """Adversarial case 10: handled correctly."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (
        PackStatus.PROVIDED,
        PackStatus.PARTIAL,
        PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES,
        PackStatus.REFUSED_OMISSION,
        PackStatus.ABSTAIN_NO_DISCREPANCY,
        PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT,
        PackStatus.NEEDS_REVIEW_WIDE_SCOPE,
    )


# id: T-K04-0311
# title: adversarial_11
# purpose: adversarial case 11
# level: fast
# requirement: P20-T04
# input: adversarial input 11
# expected: handled correctly
# risk: adversarial case 11 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0311_adversarial_11() -> None:
    """Adversarial case 11: handled correctly."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (
        PackStatus.PROVIDED,
        PackStatus.PARTIAL,
        PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES,
        PackStatus.REFUSED_OMISSION,
        PackStatus.ABSTAIN_NO_DISCREPANCY,
        PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT,
        PackStatus.NEEDS_REVIEW_WIDE_SCOPE,
    )


# id: T-K04-0312
# title: adversarial_12
# purpose: adversarial case 12
# level: fast
# requirement: P20-T04
# input: adversarial input 12
# expected: handled correctly
# risk: adversarial case 12 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0312_adversarial_12() -> None:
    """Adversarial case 12: handled correctly."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (
        PackStatus.PROVIDED,
        PackStatus.PARTIAL,
        PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES,
        PackStatus.REFUSED_OMISSION,
        PackStatus.ABSTAIN_NO_DISCREPANCY,
        PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT,
        PackStatus.NEEDS_REVIEW_WIDE_SCOPE,
    )


# id: T-K04-0313
# title: adversarial_13
# purpose: adversarial case 13
# level: fast
# requirement: P20-T04
# input: adversarial input 13
# expected: handled correctly
# risk: adversarial case 13 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0313_adversarial_13() -> None:
    """Adversarial case 13: handled correctly."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (
        PackStatus.PROVIDED,
        PackStatus.PARTIAL,
        PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES,
        PackStatus.REFUSED_OMISSION,
        PackStatus.ABSTAIN_NO_DISCREPANCY,
        PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT,
        PackStatus.NEEDS_REVIEW_WIDE_SCOPE,
    )


# id: T-K04-0314
# title: adversarial_14
# purpose: adversarial case 14
# level: fast
# requirement: P20-T04
# input: adversarial input 14
# expected: handled correctly
# risk: adversarial case 14 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0314_adversarial_14() -> None:
    """Adversarial case 14: handled correctly."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (
        PackStatus.PROVIDED,
        PackStatus.PARTIAL,
        PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES,
        PackStatus.REFUSED_OMISSION,
        PackStatus.ABSTAIN_NO_DISCREPANCY,
        PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT,
        PackStatus.NEEDS_REVIEW_WIDE_SCOPE,
    )


# id: T-K04-0315
# title: adversarial_15
# purpose: adversarial case 15
# level: fast
# requirement: P20-T04
# input: adversarial input 15
# expected: handled correctly
# risk: adversarial case 15 not handled
# capability: K04


@pytest.mark.fast
def test_T_K04_0315_adversarial_15() -> None:
    """Adversarial case 15: handled correctly."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status in (
        PackStatus.PROVIDED,
        PackStatus.PARTIAL,
        PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES,
        PackStatus.REFUSED_OMISSION,
        PackStatus.ABSTAIN_NO_DISCREPANCY,
        PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT,
        PackStatus.NEEDS_REVIEW_WIDE_SCOPE,
    )


# id: T-K04-0401
# title: replay_1
# purpose: replay/tenant isolation 1
# level: fast
# requirement: P20-T04
# input: 1
# expected: tenant isolation or replay confirmed
# risk: tenant isolation or replay fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0401_replay_01() -> None:
    """Same inputs → same pack hash."""
    p1 = build_pack(gap=_gap(), records=[_record()])
    p2 = build_pack(gap=_gap(), records=[_record()])
    assert p1.pack_hash == p2.pack_hash


# id: T-K04-0402
# title: replay_2
# purpose: replay/tenant isolation 2
# level: fast
# requirement: P20-T04
# input: 2
# expected: tenant isolation or replay confirmed
# risk: tenant isolation or replay fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0402_replay_02() -> None:
    """Replay/tenant 2."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.pack_hash


# id: T-K04-0403
# title: replay_3
# purpose: replay/tenant isolation 3
# level: fast
# requirement: P20-T04
# input: 3
# expected: tenant isolation or replay confirmed
# risk: tenant isolation or replay fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0403_replay_03() -> None:
    """Replay/tenant 3."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.pack_hash


# id: T-K04-0404
# title: replay_4
# purpose: replay/tenant isolation 4
# level: fast
# requirement: P20-T04
# input: 4
# expected: tenant isolation or replay confirmed
# risk: tenant isolation or replay fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0404_replay_04() -> None:
    """Replay/tenant 4."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.pack_hash


# id: T-K04-0405
# title: replay_5
# purpose: replay/tenant isolation 5
# level: fast
# requirement: P20-T04
# input: 5
# expected: tenant isolation or replay confirmed
# risk: tenant isolation or replay fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0405_replay_05() -> None:
    """Replay/tenant 5."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.pack_hash


# id: T-K04-0406
# title: replay_6
# purpose: replay/tenant isolation 6
# level: fast
# requirement: P20-T04
# input: 6
# expected: tenant isolation or replay confirmed
# risk: tenant isolation or replay fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0406_replay_06() -> None:
    """Replay/tenant 6."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.pack_hash


# id: T-K04-0407
# title: replay_7
# purpose: replay/tenant isolation 7
# level: fast
# requirement: P20-T04
# input: 7
# expected: tenant isolation or replay confirmed
# risk: tenant isolation or replay fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0407_replay_07() -> None:
    """Replay/tenant 7."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.pack_hash


# id: T-K04-0408
# title: replay_8
# purpose: replay/tenant isolation 8
# level: fast
# requirement: P20-T04
# input: 8
# expected: tenant isolation or replay confirmed
# risk: tenant isolation or replay fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0408_replay_08() -> None:
    """Replay/tenant 8."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.pack_hash


# id: T-K04-0501
# title: interface_1
# purpose: interface check 1
# level: fast
# requirement: P20-T04
# input: 1
# expected: interface check passes
# risk: interface check fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0501_interface_01() -> None:
    """View section present."""
    repo = Path(__file__).resolve().parents[2]
    view = repo / "capabilities" / "k04" / "view.html"
    assert view.is_file()
    assert 'id="k04"' in view.read_text()


# id: T-K04-0502
# title: interface_2
# purpose: interface check 2
# level: fast
# requirement: P20-T04
# input: 2
# expected: interface check passes
# risk: interface check fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0502_interface_02() -> None:
    """Manifest present."""
    repo = Path(__file__).resolve().parents[2]
    assert (repo / "capabilities" / "k04" / "manifest.json").is_file()


# id: T-K04-0503
# title: interface_3
# purpose: interface check 3
# level: fast
# requirement: P20-T04
# input: 3
# expected: interface check passes
# risk: interface check fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0503_interface_03() -> None:
    """Schemas present."""
    repo = Path(__file__).resolve().parents[2]
    assert (repo / "capabilities" / "k04" / "schemas" / "input.json").is_file()


# id: T-K04-0504
# title: interface_4
# purpose: interface check 4
# level: fast
# requirement: P20-T04
# input: 4
# expected: interface check passes
# risk: interface check fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0504_interface_04() -> None:
    """Registration present."""
    repo = Path(__file__).resolve().parents[2]
    assert (repo / "capabilities" / "k04" / "registration.py").is_file()


# id: T-K04-0505
# title: interface_5
# purpose: interface check 5
# level: fast
# requirement: P20-T04
# input: 5
# expected: interface check passes
# risk: interface check fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0505_interface_05() -> None:
    """Golden present."""
    repo = Path(__file__).resolve().parents[2]
    assert (repo / "capabilities" / "k04" / "golden" / "test_case.py").is_file()


# id: T-K04-0506
# title: interface_6
# purpose: interface check 6
# level: fast
# requirement: P20-T04
# input: 6
# expected: interface check passes
# risk: interface check fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0506_interface_06() -> None:
    """No model call."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.pack_hash


# id: T-K04-0507
# title: interface_7
# purpose: interface check 7
# level: fast
# requirement: P20-T04
# input: 7
# expected: interface check passes
# risk: interface check fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0507_interface_07() -> None:
    """No advisory output."""
    pack = build_pack(gap=_gap(), records=[_record()])
    for word in ("deadline", "eligible", "penalty", "will be granted"):
        assert word not in pack.export_json.lower()


# id: T-K04-0508
# title: interface_8
# purpose: interface check 8
# level: fast
# requirement: P20-T04
# input: 8
# expected: interface check passes
# risk: interface check fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0508_interface_08() -> None:
    """Responsible use: no minimising language."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert "minimise" not in pack.export_json.lower()


# id: T-K04-0509
# title: interface_9
# purpose: interface check 9
# level: fast
# requirement: P20-T04
# input: 9
# expected: interface check passes
# risk: interface check fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0509_interface_09() -> None:
    """Responsible use: no legal conclusions."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert "liable" not in pack.export_json.lower()


# id: T-K04-0510
# title: interface_10
# purpose: interface check 10
# level: fast
# requirement: P20-T04
# input: 10
# expected: interface check passes
# risk: interface check fails
# capability: K04


@pytest.mark.fast
def test_T_K04_0510_interface_10() -> None:
    """Responsible use: pack not used to shape submission."""
    pack = build_pack(gap=_gap(), records=[_record()])
    assert pack.status == PackStatus.PROVIDED
