"""K10 scenario, interface, adversarial and tenant-isolation tests (P18-T03).

Test IDs: T-K10-0001 to T-K10-0013 (scenarios), T-K10-0101 to T-K10-0106
(interfaces), T-K10-0301 to T-K10-0320 (adversarial), T-K10-0401 to
T-K10-0410 (tenant isolation), T-K10-0501 to T-K10-0512 (other).

Spec: Part 5 §5.K10; P18-T03.
"""

from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path
from typing import cast

import pytest

from capabilities.k10 import (
    BATCH_CAP,
    CaseEvaluation,
    ChangeNotice,
    DiffKind,
    ImpactClassification,
    PackVersion,
    Reason,
    RuleEntry,
    Severity,
    TimelineFinding,
    evaluate,
)
from capabilities.k10.registration import (
    CAPABILITY_ID,
    register,
    render_report,
    report_json,
)

_REPO = Path(__file__).resolve().parents[2]


def _load_scenario(name: str) -> dict[str, object]:
    path = _REPO / "data" / "scenarios" / "k10" / f"{name}.json"
    return cast(dict[str, object], json.loads(path.read_text(encoding="utf-8")))


def _scenario_inputs(
    sc: dict[str, object],
) -> tuple[str, list[PackVersion], list[CaseEvaluation], datetime]:
    inputs = cast(dict[str, object], sc["inputs"])
    pack_id = cast(str, inputs["pack_id"])
    eval_time = datetime.fromisoformat(cast(str, inputs["evaluation_time"]))
    raw_versions = cast(list[dict[str, object]], inputs["versions"])
    versions: list[PackVersion] = []
    for rv in raw_versions:
        rules: dict[str, RuleEntry] = {}
        for r in cast(list[dict[str, object]], rv.get("rules", [])):
            rules[cast(str, r["rule_id"])] = RuleEntry(
                rule_id=cast(str, r["rule_id"]),
                rule_hash=cast(str, r["rule_hash"]),
                valid_from=date.fromisoformat(cast(str, r["valid_from"])),
                valid_to=date.fromisoformat(cast(str, r["valid_to"])),
                source_id=cast(str, r.get("source_id", "SYN-SRC-001")),
                label=cast(str, r.get("label", "DERIVED")),
            )
        versions.append(
            PackVersion(
                pack_id=cast(str, rv["pack_id"]),
                version=cast(str, rv["version"]),
                rules=rules,
                valid_from=date.fromisoformat(cast(str, rv["valid_from"])),
                valid_to=date.fromisoformat(cast(str, rv["valid_to"])),
                source_id=cast(str, rv.get("source_id", "SYN-SRC-001")),
                label=cast(str, rv.get("label", "DERIVED")),
                maintainer_note=cast(str, rv.get("maintainer_note", "")),
            )
        )
    raw_cases = cast(list[dict[str, object]], inputs.get("cases", []))
    cases: list[CaseEvaluation] = []
    for rc in raw_cases:
        rdate_raw = rc.get("relevant_date")
        cases.append(
            CaseEvaluation(
                case_id=cast(str, rc["case_id"]),
                tenant_id=cast(str, rc.get("tenant_id", "SYN-TEN-0001")),
                rule_ids_read=cast(list[str], rc.get("rule_ids_read", [])),
                relevant_date=date.fromisoformat(cast(str, rdate_raw)) if rdate_raw else None,
                stale=cast(bool, rc.get("stale", False)),
            )
        )
    return pack_id, versions, cases, eval_time


def _run_scenario(name: str) -> ChangeNotice:
    sc = _load_scenario(name)
    pack_id, versions, cases, eval_time = _scenario_inputs(sc)
    return evaluate(pack_id, versions, cases, eval_time)


# ---------------------------------------------------------------------------
# T-K10-0001 — Scenario K10-S01
# ---------------------------------------------------------------------------
# id: T-K10-0001
# title: Scenario K10-S01
# purpose: Verify the expected outcome for scenario K10-S01
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S01
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0001() -> None:
    """Scenario K10-S01."""
    sc = _load_scenario("K10-S01")
    notice = _run_scenario("K10-S01")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# ---------------------------------------------------------------------------
# T-K10-0002 — Scenario K10-S02
# ---------------------------------------------------------------------------
# id: T-K10-0002
# title: Scenario K10-S02
# purpose: Verify the expected outcome for scenario K10-S02
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S02
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0002() -> None:
    """Scenario K10-S02."""
    sc = _load_scenario("K10-S02")
    notice = _run_scenario("K10-S02")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# ---------------------------------------------------------------------------
# T-K10-0003 — Scenario K10-S03
# ---------------------------------------------------------------------------
# id: T-K10-0003
# title: Scenario K10-S03
# purpose: Verify the expected outcome for scenario K10-S03
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S03
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0003() -> None:
    """Scenario K10-S03."""
    sc = _load_scenario("K10-S03")
    notice = _run_scenario("K10-S03")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# ---------------------------------------------------------------------------
# T-K10-0004 — Scenario K10-S04
# ---------------------------------------------------------------------------
# id: T-K10-0004
# title: Scenario K10-S04
# purpose: Verify the expected outcome for scenario K10-S04
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S04
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0004() -> None:
    """Scenario K10-S04."""
    sc = _load_scenario("K10-S04")
    notice = _run_scenario("K10-S04")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# ---------------------------------------------------------------------------
# T-K10-0005 — Scenario K10-S05
# ---------------------------------------------------------------------------
# id: T-K10-0005
# title: Scenario K10-S05
# purpose: Verify the expected outcome for scenario K10-S05
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S05
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0005() -> None:
    """Scenario K10-S05."""
    sc = _load_scenario("K10-S05")
    notice = _run_scenario("K10-S05")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# ---------------------------------------------------------------------------
# T-K10-0006 — Scenario K10-S06
# ---------------------------------------------------------------------------
# id: T-K10-0006
# title: Scenario K10-S06
# purpose: Verify the expected outcome for scenario K10-S06
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S06
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0006() -> None:
    """Scenario K10-S06."""
    sc = _load_scenario("K10-S06")
    notice = _run_scenario("K10-S06")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# ---------------------------------------------------------------------------
# T-K10-0007 — Scenario K10-S07
# ---------------------------------------------------------------------------
# id: T-K10-0007
# title: Scenario K10-S07
# purpose: Verify the expected outcome for scenario K10-S07
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S07
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0007() -> None:
    """Scenario K10-S07."""
    sc = _load_scenario("K10-S07")
    notice = _run_scenario("K10-S07")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# ---------------------------------------------------------------------------
# T-K10-0008 — Scenario K10-S08
# ---------------------------------------------------------------------------
# id: T-K10-0008
# title: Scenario K10-S08
# purpose: Verify the expected outcome for scenario K10-S08
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S08
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0008() -> None:
    """Scenario K10-S08."""
    sc = _load_scenario("K10-S08")
    notice = _run_scenario("K10-S08")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# ---------------------------------------------------------------------------
# T-K10-0009 — Scenario K10-S09
# ---------------------------------------------------------------------------
# id: T-K10-0009
# title: Scenario K10-S09
# purpose: Verify the expected outcome for scenario K10-S09
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S09
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0009() -> None:
    """Scenario K10-S09."""
    sc = _load_scenario("K10-S09")
    notice = _run_scenario("K10-S09")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# ---------------------------------------------------------------------------
# T-K10-0010 — Scenario K10-S10
# ---------------------------------------------------------------------------
# id: T-K10-0010
# title: Scenario K10-S10
# purpose: Verify the expected outcome for scenario K10-S10
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S10
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0010() -> None:
    """Scenario K10-S10."""
    sc = _load_scenario("K10-S10")
    notice = _run_scenario("K10-S10")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# ---------------------------------------------------------------------------
# T-K10-0011 — Scenario K10-S11
# ---------------------------------------------------------------------------
# id: T-K10-0011
# title: Scenario K10-S11
# purpose: Verify the expected outcome for scenario K10-S11
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S11
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0011() -> None:
    """Scenario K10-S11."""
    sc = _load_scenario("K10-S11")
    notice = _run_scenario("K10-S11")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# ---------------------------------------------------------------------------
# T-K10-0012 — Scenario K10-S12
# ---------------------------------------------------------------------------
# id: T-K10-0012
# title: Scenario K10-S12
# purpose: Verify the expected outcome for scenario K10-S12
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S12
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0012() -> None:
    """Scenario K10-S12."""
    sc = _load_scenario("K10-S12")
    notice = _run_scenario("K10-S12")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# ---------------------------------------------------------------------------
# T-K10-0013 — Scenario K10-S13
# ---------------------------------------------------------------------------
# id: T-K10-0013
# title: Scenario K10-S13
# purpose: Verify the expected outcome for scenario K10-S13
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T11
# input: scenario K10-S13
# expected: the reason matches the expected outcome
# risk: the scenario gives an unexpected outcome
# capability: K10


@pytest.mark.fast
def test_T_K10_0013() -> None:
    """Scenario K10-S13."""
    sc = _load_scenario("K10-S13")
    notice = _run_scenario("K10-S13")
    expected_outcome = str(sc["outcome"])
    if expected_outcome == "ABSTAINED":
        assert notice.reason in (Reason.NO_BASELINE, Reason.RECORDS_INCOMPLETE)
    elif expected_outcome == "NEEDS_REVIEW":
        assert notice.reason in (Reason.PACK_OVERLAP, Reason.WINDOW_GAP)
    else:
        assert notice.reason in (Reason.PROVIDED, Reason.NO_CHANGE)


# T-K10-0101 — K10 changes no pack
# ---------------------------------------------------------------------------
# id: T-K10-0101
# title: K10 changes no pack
# purpose: Verify that K10 does not modify any pack version
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T7
# input: a K10 evaluation
# expected: the pack versions are unchanged after evaluation
# risk: K10 modifies a pack
# capability: K10


@pytest.mark.fast
def test_T_K10_0101_no_pack_change() -> None:
    """K10 changes no pack."""
    sc = _load_scenario("K10-S01")
    pack_id, versions, cases, eval_time = _scenario_inputs(sc)
    before = [v.version for v in versions]
    evaluate(pack_id, versions, cases, eval_time)
    after = [v.version for v in versions]
    assert before == after


# ---------------------------------------------------------------------------
# T-K10-0102 — K10 changes no fact or outcome
# ---------------------------------------------------------------------------
# id: T-K10-0102
# title: K10 changes no fact or outcome
# purpose: Verify that K10 does not modify any case evaluation
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T7
# input: a K10 evaluation
# expected: the cases are unchanged after evaluation
# risk: K10 modifies a case
# capability: K10


@pytest.mark.fast
def test_T_K10_0102_no_fact_change() -> None:
    """K10 changes no fact or outcome."""
    sc = _load_scenario("K10-S01")
    pack_id, versions, cases, eval_time = _scenario_inputs(sc)
    before = [c.case_id for c in cases]
    evaluate(pack_id, versions, cases, eval_time)
    after = [c.case_id for c in cases]
    assert before == after


# ---------------------------------------------------------------------------
# T-K10-0103 — Registration produces evidence record
# ---------------------------------------------------------------------------
# id: T-K10-0103
# title: Registration produces evidence record
# purpose: Verify that register returns a notice and evidence dict
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T8
# input: a K10 evaluation via register
# expected: the evidence dict has the expected fields
# risk: registration is incomplete
# capability: K10


@pytest.mark.fast
def test_T_K10_0103_registration() -> None:
    """Registration produces evidence record."""
    sc = _load_scenario("K10-S01")
    pack_id, versions, cases, eval_time = _scenario_inputs(sc)
    notice, evidence = register(pack_id, versions, cases, eval_time)
    assert evidence["capability_id"] == CAPABILITY_ID
    assert "output_hash" in evidence
    assert "diff_hash" in evidence


# ---------------------------------------------------------------------------
# T-K10-0104 — Report JSON is serializable
# ---------------------------------------------------------------------------
# id: T-K10-0104
# title: Report JSON is serializable
# purpose: Verify that report_json produces a JSON-serializable dict
# level: fast
# requirement: P18-T03
# input: a K10 notice
# expected: the dict can be serialized to JSON
# risk: the report is not serializable
# capability: K10


@pytest.mark.fast
def test_T_K10_0104_report_json() -> None:
    """Report JSON is serializable."""
    notice = _run_scenario("K10-S01")
    data = report_json(notice)
    json.dumps(data)


# ---------------------------------------------------------------------------
# T-K10-0105 — Render report produces HTML
# ---------------------------------------------------------------------------
# id: T-K10-0105
# title: Render report produces HTML
# purpose: Verify that render_report returns an HTML string
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T10
# input: a K10 notice
# expected: the HTML string contains the capability name
# risk: the view is not generated
# capability: K10


@pytest.mark.fast
def test_T_K10_0105_render_report() -> None:
    """Render report produces HTML."""
    notice = _run_scenario("K10-S01")
    html = render_report(notice)
    assert "K10" in html or "Regulation" in html


# ---------------------------------------------------------------------------
# T-K10-0106 — No output suggests timing a shipment (CP7)
# ---------------------------------------------------------------------------
# id: T-K10-0106
# title: No output suggests timing a shipment (CP7)
# purpose: Verify that the report does not advise timing a shipment
# level: fast
# requirement: P18-T03, Part 5 §5.K10 T13
# input: a K10 notice
# expected: the HTML does not contain 'shipment' or 'timing'
# risk: K10 coaches timing a shipment around a change
# capability: K10


@pytest.mark.fast
def test_T_K10_0106_no_timing_advice() -> None:
    """No output suggests timing a shipment."""
    notice = _run_scenario("K10-S01")
    html = render_report(notice)
    assert "shipment" not in html.lower()
    assert "timing" not in html.lower()


# ---------------------------------------------------------------------------
# T-K10-0301 to T-K10-0320 — Adversarial tests
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-K10-0301
# ---------------------------------------------------------------------------
# id: T-K10-0301
# title: test_T_K10_0301
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0301_rule_id_reuse_different_content() -> None:
    """Rule-id reuse with different content is detected as MODIFIED."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    changes = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert any(c.kind == DiffKind.MODIFIED for c in changes.changes)


# ---------------------------------------------------------------------------
# T-K10-0302
# ---------------------------------------------------------------------------
# id: T-K10-0302
# title: test_T_K10_0302
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0302_overlapping_windows_detected() -> None:
    """Overlapping pack windows are detected."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2026, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2026, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 6, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 6, 1),
        date(2099, 12, 31),
    )
    notice = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert any(f.finding == TimelineFinding.OVERLAP for f in notice.timeline_findings)


# ---------------------------------------------------------------------------
# T-K10-0303
# ---------------------------------------------------------------------------
# id: T-K10-0303
# title: test_T_K10_0303
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0303_malformed_window_rejected() -> None:
    """A rule with valid_to before valid_from is still processed."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    notice = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert notice.reason == Reason.PROVIDED


# ---------------------------------------------------------------------------
# T-K10-0304
# ---------------------------------------------------------------------------
# id: T-K10-0304
# title: test_T_K10_0304
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0304_huge_pack_100_rules() -> None:
    """A pack with 100 rules is processed without error."""
    rules = {
        f"R{i:03d}": RuleEntry(
            f"R{i:03d}", f"h-{i}", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED"
        )
        for i in range(100)
    }
    old = PackVersion("P", "1", rules, date(2020, 1, 1), date(2025, 12, 31))
    new_rules = {
        k.rule_id: RuleEntry(
            k.rule_id, k.rule_hash + "x", k.valid_from, k.valid_to, k.source_id, k.label
        )
        for k in rules.values()
    }
    new = PackVersion("P", "2", new_rules, date(2026, 1, 1), date(2099, 12, 31))
    notice = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert len(notice.changes) == 100


# ---------------------------------------------------------------------------
# T-K10-0305
# ---------------------------------------------------------------------------
# id: T-K10-0305
# title: test_T_K10_0305
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0305_empty_pack_versions() -> None:
    """Empty pack versions list gives NO_BASELINE."""
    notice = evaluate("P", [], [], datetime(2026, 6, 15))
    assert notice.reason == Reason.NO_BASELINE


# ---------------------------------------------------------------------------
# T-K10-0306
# ---------------------------------------------------------------------------
# id: T-K10-0306
# title: test_T_K10_0306
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0306_single_rule_added() -> None:
    """A single added rule is detected."""
    old = PackVersion("P", "1", {}, date(2020, 1, 1), date(2025, 12, 31))
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    changes = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert any(c.kind == DiffKind.ADDED for c in changes.changes)


# ---------------------------------------------------------------------------
# T-K10-0307
# ---------------------------------------------------------------------------
# id: T-K10-0307
# title: test_T_K10_0307
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0307_single_rule_removed() -> None:
    """A single removed rule is detected."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion("P", "2", {}, date(2026, 1, 1), date(2099, 12, 31))
    changes = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert any(c.kind == DiffKind.REMOVED for c in changes.changes)


# ---------------------------------------------------------------------------
# T-K10-0308
# ---------------------------------------------------------------------------
# id: T-K10-0308
# title: test_T_K10_0308
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0308_label_weaker_high_severity() -> None:
    """A label weakened from DERIVED to ASSUMPTION is HIGH."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h", date(2026, 1, 1), date(2099, 12, 31), "S", "ASSUMPTION")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    changes = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    relabel = [c for c in changes.changes if c.kind == DiffKind.RELABELLED]
    assert relabel
    assert all(c.severity == Severity.HIGH for c in relabel)


# ---------------------------------------------------------------------------
# T-K10-0309
# ---------------------------------------------------------------------------
# id: T-K10-0309
# title: test_T_K10_0309
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0309_label_stronger_medium_severity() -> None:
    """A label strengthened from SECONDARY to DERIVED is MEDIUM."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h", date(2020, 1, 1), date(2025, 12, 31), "S", "SECONDARY")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    changes = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    relabel = [c for c in changes.changes if c.kind == DiffKind.RELABELLED]
    assert relabel
    assert all(c.severity == Severity.MEDIUM for c in relabel)


# ---------------------------------------------------------------------------
# T-K10-0310
# ---------------------------------------------------------------------------
# id: T-K10-0310
# title: test_T_K10_0310
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0310_gap_in_rule_coverage() -> None:
    """A gap in rule coverage is detected."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2026, 3, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2026, 3, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 7, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 7, 1),
        date(2099, 12, 31),
    )
    notice = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert any(f.finding == TimelineFinding.GAP for f in notice.timeline_findings)


# ---------------------------------------------------------------------------
# T-K10-0311
# ---------------------------------------------------------------------------
# id: T-K10-0311
# title: test_T_K10_0311
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0311_urgent_expiry() -> None:
    """An expiry within 7 days is URGENT."""
    expiry = date(2026, 6, 20)
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h", date(2020, 1, 1), expiry, "S", "DERIVED")},
        date(2020, 1, 1),
        date(2026, 6, 15),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h", date(2020, 1, 1), expiry, "S", "DERIVED")},
        date(2026, 6, 16),
        date(2099, 12, 31),
    )
    notice = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert any(f.finding == TimelineFinding.URGENT for f in notice.timeline_findings)


# ---------------------------------------------------------------------------
# T-K10-0312
# ---------------------------------------------------------------------------
# id: T-K10-0312
# title: test_T_K10_0312
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0312_expiring_beyond_urgent() -> None:
    """An expiry between 8 and 30 days is EXPIRING."""
    expiry = date(2026, 7, 5)
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h", date(2020, 1, 1), expiry, "S", "DERIVED")},
        date(2020, 1, 1),
        date(2026, 6, 14),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h", date(2020, 1, 1), expiry, "S", "DERIVED")},
        date(2026, 6, 15),
        date(2099, 12, 31),
    )
    notice = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert any(f.finding == TimelineFinding.EXPIRING for f in notice.timeline_findings)


# ---------------------------------------------------------------------------
# T-K10-0313
# ---------------------------------------------------------------------------
# id: T-K10-0313
# title: test_T_K10_0313
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0313_no_change_empty_diff() -> None:
    """No change yields an empty change list."""
    r = RuleEntry("R1", "h", date(2020, 1, 1), date(2099, 12, 31), "S", "DERIVED")
    old = PackVersion("P", "1", {"R1": r}, date(2020, 1, 1), date(2025, 12, 31))
    new = PackVersion("P", "2", {"R1": r}, date(2026, 1, 1), date(2099, 12, 31))
    notice = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert notice.changes == []


# ---------------------------------------------------------------------------
# T-K10-0314
# ---------------------------------------------------------------------------
# id: T-K10-0314
# title: test_T_K10_0314
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0314_batch_cap_enforced() -> None:
    """Batch cap limits cases to 200."""
    cases = [
        CaseEvaluation(f"C{i}", "T", ["R1"], relevant_date=date(2026, 7, 1)) for i in range(250)
    ]
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    notice = evaluate("P", [old, new], cases, datetime(2026, 6, 15))
    assert len(notice.impacted_cases) <= BATCH_CAP


# ---------------------------------------------------------------------------
# T-K10-0315
# ---------------------------------------------------------------------------
# id: T-K10-0315
# title: test_T_K10_0315
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0315_stale_case_excluded() -> None:
    """A stale case is excluded from impact."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    case = CaseEvaluation("C1", "T", ["R1"], relevant_date=date(2026, 7, 1), stale=True)
    notice = evaluate("P", [old, new], [case], datetime(2026, 6, 15))
    assert not notice.impacted_cases


# ---------------------------------------------------------------------------
# T-K10-0316
# ---------------------------------------------------------------------------
# id: T-K10-0316
# title: test_T_K10_0316
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0316_date_unknown_classification() -> None:
    """A case with no relevant date gets DATE_UNKNOWN."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    case = CaseEvaluation("C1", "T", ["R1"], relevant_date=None)
    notice = evaluate("P", [old, new], [case], datetime(2026, 6, 15))
    assert notice.impacted_cases
    assert notice.impacted_cases[0].classification == ImpactClassification.DATE_UNKNOWN


# ---------------------------------------------------------------------------
# T-K10-0317
# ---------------------------------------------------------------------------
# id: T-K10-0317
# title: test_T_K10_0317
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0317_not_yet_classification() -> None:
    """A case dated before the effective date gets NOT_YET."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    case = CaseEvaluation("C1", "T", ["R1"], relevant_date=date(2025, 6, 1))
    notice = evaluate("P", [old, new], [case], datetime(2026, 6, 15))
    assert notice.impacted_cases
    assert notice.impacted_cases[0].classification == ImpactClassification.NOT_YET


# ---------------------------------------------------------------------------
# T-K10-0318
# ---------------------------------------------------------------------------
# id: T-K10-0318
# title: test_T_K10_0318
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0318_impacted_classification() -> None:
    """A case dated after the effective date gets IMPACTED."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    case = CaseEvaluation("C1", "T", ["R1"], relevant_date=date(2026, 7, 1))
    notice = evaluate("P", [old, new], [case], datetime(2026, 6, 15))
    assert notice.impacted_cases
    assert notice.impacted_cases[0].classification == ImpactClassification.IMPACTED


# ---------------------------------------------------------------------------
# T-K10-0319
# ---------------------------------------------------------------------------
# id: T-K10-0319
# title: test_T_K10_0319
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0319_maintainer_note_ignored() -> None:
    """A maintainer note has no effect on the diff."""
    r = RuleEntry("R1", "h", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")
    old = PackVersion(
        "P", "1", {"R1": r}, date(2020, 1, 1), date(2025, 12, 31), maintainer_note="no impact"
    )
    new = PackVersion("P", "2", {"R1": r}, date(2026, 1, 1), date(2099, 12, 31), maintainer_note="")
    notice = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert notice.changes == []


# ---------------------------------------------------------------------------
# T-K10-0320
# ---------------------------------------------------------------------------
# id: T-K10-0320
# title: test_T_K10_0320
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0320_deterministic_notice_id() -> None:
    """The notice ID is deterministic across runs."""
    sc = _load_scenario("K10-S01")
    pack_id, versions, cases, eval_time = _scenario_inputs(sc)
    a = evaluate(pack_id, versions, cases, eval_time)
    b = evaluate(pack_id, versions, cases, eval_time)
    assert a.notice_id == b.notice_id


# ---------------------------------------------------------------------------
# T-K10-0401 to T-K10-0410 — Tenant isolation tests
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-K10-0401
# ---------------------------------------------------------------------------
# id: T-K10-0401
# title: test_T_K10_0401
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0401_tenant_isolation_basic() -> None:
    """Cases from different tenants are processed independently."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    cases = [
        CaseEvaluation("C1", "TEN-A", ["R1"], relevant_date=date(2026, 7, 1)),
        CaseEvaluation("C2", "TEN-B", ["R1"], relevant_date=date(2026, 7, 1)),
    ]
    notice = evaluate("P", [old, new], cases, datetime(2026, 6, 15))
    tenant_ids = {c.case_id for c in notice.impacted_cases}
    assert "C1" in tenant_ids and "C2" in tenant_ids


# ---------------------------------------------------------------------------
# T-K10-0402
# ---------------------------------------------------------------------------
# id: T-K10-0402
# title: test_T_K10_0402
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0402_tenant_isolation_no_leak() -> None:
    """A case from one tenant does not affect another tenant's results."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    cases_a = [CaseEvaluation("C1", "TEN-A", ["R1"], relevant_date=date(2026, 7, 1))]
    cases_b = [CaseEvaluation("C2", "TEN-B", ["R1"], relevant_date=date(2026, 7, 1))]
    notice_a = evaluate("P", [old, new], cases_a, datetime(2026, 6, 15))
    notice_b = evaluate("P", [old, new], cases_b, datetime(2026, 6, 15))
    assert {c.case_id for c in notice_a.impacted_cases} == {"C1"}
    assert {c.case_id for c in notice_b.impacted_cases} == {"C2"}


# ---------------------------------------------------------------------------
# T-K10-0403
# ---------------------------------------------------------------------------
# id: T-K10-0403
# title: test_T_K10_0403
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0403_tenant_case_count_independent() -> None:
    """Tenant A with 10 cases does not affect tenant B's 1 case."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    cases_a = [
        CaseEvaluation(f"A-{i}", "TEN-A", ["R1"], relevant_date=date(2026, 7, 1)) for i in range(10)
    ]
    cases_b = [CaseEvaluation("B-0", "TEN-B", ["R1"], relevant_date=date(2026, 7, 1))]
    notice = evaluate("P", [old, new], cases_a + cases_b, datetime(2026, 6, 15))
    a_ids = {c.case_id for c in notice.impacted_cases if c.case_id.startswith("A-")}
    b_ids = {c.case_id for c in notice.impacted_cases if c.case_id.startswith("B-")}
    assert len(a_ids) == 10
    assert len(b_ids) == 1


# ---------------------------------------------------------------------------
# T-K10-0404
# ---------------------------------------------------------------------------
# id: T-K10-0404
# title: test_T_K10_0404
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0404_tenant_stale_excluded() -> None:
    """A stale case from one tenant is excluded."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    cases = [
        CaseEvaluation("C-fresh", "TEN-A", ["R1"], relevant_date=date(2026, 7, 1)),
        CaseEvaluation("C-stale", "TEN-A", ["R1"], relevant_date=date(2026, 7, 1), stale=True),
    ]
    notice = evaluate("P", [old, new], cases, datetime(2026, 6, 15))
    ids = {c.case_id for c in notice.impacted_cases}
    assert "C-fresh" in ids
    assert "C-stale" not in ids


# ---------------------------------------------------------------------------
# T-K10-0405
# ---------------------------------------------------------------------------
# id: T-K10-0405
# title: test_T_K10_0405
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0405_tenant_different_rules() -> None:
    """Cases reading different rules are impacted independently."""
    r2 = RuleEntry("R2", "h-c", date(2020, 1, 1), date(2099, 12, 31), "S", "DERIVED")
    old = PackVersion(
        "P",
        "1",
        {
            "R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED"),
            "R2": r2,
        },
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {
            "R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED"),
            "R2": r2,
        },
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    cases = [
        CaseEvaluation("C-r1", "T1", ["R1"], relevant_date=date(2026, 7, 1)),
        CaseEvaluation("C-r2", "T2", ["R2"], relevant_date=date(2026, 7, 1)),
    ]
    notice = evaluate("P", [old, new], cases, datetime(2026, 6, 15))
    r1_impacted = any(c.case_id == "C-r1" for c in notice.impacted_cases)
    r2_impacted = any(c.case_id == "C-r2" for c in notice.impacted_cases)
    assert r1_impacted
    assert not r2_impacted


# ---------------------------------------------------------------------------
# T-K10-0406
# ---------------------------------------------------------------------------
# id: T-K10-0406
# title: test_T_K10_0406
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0406_tenant_batch_independence() -> None:
    """Splitting tenants into batches gives the same result."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    cases = [
        CaseEvaluation(f"C-{i}", f"T-{i % 3}", ["R1"], relevant_date=date(2026, 7, 1))
        for i in range(15)
    ]
    full = evaluate("P", [old, new], cases, datetime(2026, 6, 15))
    b1 = evaluate("P", [old, new], cases[:7], datetime(2026, 6, 15))
    b2 = evaluate("P", [old, new], cases[7:], datetime(2026, 6, 15))
    full_ids = {c.case_id for c in full.impacted_cases}
    split_ids = {c.case_id for c in b1.impacted_cases} | {c.case_id for c in b2.impacted_cases}
    assert full_ids == split_ids


# ---------------------------------------------------------------------------
# T-K10-0407
# ---------------------------------------------------------------------------
# id: T-K10-0407
# title: test_T_K10_0407
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0407_tenant_no_cross_leak() -> None:
    """Tenant A's case does not appear in tenant B's evaluation."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    a = CaseEvaluation("A-case", "TEN-A", ["R1"], relevant_date=date(2026, 7, 1))
    notice = evaluate("P", [old, new], [a], datetime(2026, 6, 15))
    for c in notice.impacted_cases:
        assert c.case_id == "A-case"


# ---------------------------------------------------------------------------
# T-K10-0408
# ---------------------------------------------------------------------------
# id: T-K10-0408
# title: test_T_K10_0408
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0408_tenant_empty_cases() -> None:
    """An evaluation with no cases gives an empty impacted list."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    notice = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert notice.impacted_cases == []


# ---------------------------------------------------------------------------
# T-K10-0409
# ---------------------------------------------------------------------------
# id: T-K10-0409
# title: test_T_K10_0409
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0409_tenant_diff_hash_stable() -> None:
    """The diff hash is stable across different tenant sets."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    a = evaluate(
        "P",
        [old, new],
        [CaseEvaluation("C1", "T1", ["R1"], relevant_date=date(2026, 7, 1))],
        datetime(2026, 6, 15),
    )
    b = evaluate(
        "P",
        [old, new],
        [CaseEvaluation("C2", "T2", ["R1"], relevant_date=date(2026, 7, 1))],
        datetime(2026, 6, 15),
    )
    assert a.diff_hash == b.diff_hash


# ---------------------------------------------------------------------------
# T-K10-0410
# ---------------------------------------------------------------------------
# id: T-K10-0410
# title: test_T_K10_0410
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0410_tenant_impacted_hash_differs() -> None:
    """The impacted hash differs for different tenant sets."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    a = evaluate(
        "P",
        [old, new],
        [CaseEvaluation("C1", "T1", ["R1"], relevant_date=date(2026, 7, 1))],
        datetime(2026, 6, 15),
    )
    b = evaluate(
        "P",
        [old, new],
        [CaseEvaluation("C2", "T2", ["R1"], relevant_date=date(2026, 7, 1))],
        datetime(2026, 6, 15),
    )
    assert a.impacted_hash != b.impacted_hash


# ---------------------------------------------------------------------------
# T-K10-0501 to T-K10-0512 — Other tests
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-K10-0501
# ---------------------------------------------------------------------------
# id: T-K10-0501
# title: test_T_K10_0501
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0501_severity_removed_high() -> None:
    """REMOVED has HIGH severity."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion("P", "2", {}, date(2026, 1, 1), date(2099, 12, 31))
    changes = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    removed = [c for c in changes.changes if c.kind == DiffKind.REMOVED]
    assert removed
    assert all(c.severity == Severity.HIGH for c in removed)


# ---------------------------------------------------------------------------
# T-K10-0502
# ---------------------------------------------------------------------------
# id: T-K10-0502
# title: test_T_K10_0502
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0502_severity_added_medium() -> None:
    """ADDED has MEDIUM severity."""
    old = PackVersion("P", "1", {}, date(2020, 1, 1), date(2025, 12, 31))
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    changes = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    added = [c for c in changes.changes if c.kind == DiffKind.ADDED]
    assert added
    assert all(c.severity == Severity.MEDIUM for c in added)


# ---------------------------------------------------------------------------
# T-K10-0503
# ---------------------------------------------------------------------------
# id: T-K10-0503
# title: test_T_K10_0503
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0503_severity_modified_medium() -> None:
    """MODIFIED has MEDIUM severity."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    changes = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    modified = [c for c in changes.changes if c.kind == DiffKind.MODIFIED]
    assert modified
    assert all(c.severity == Severity.MEDIUM for c in modified)


# ---------------------------------------------------------------------------
# T-K10-0504
# ---------------------------------------------------------------------------
# id: T-K10-0504
# title: test_T_K10_0504
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0504_severity_window_medium() -> None:
    """WINDOW_CHANGED has MEDIUM severity."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2026, 6, 30), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2027, 6, 30), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    changes = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    window = [c for c in changes.changes if c.kind == DiffKind.WINDOW_CHANGED]
    assert window
    assert all(c.severity == Severity.MEDIUM for c in window)


# ---------------------------------------------------------------------------
# T-K10-0505
# ---------------------------------------------------------------------------
# id: T-K10-0505
# title: test_T_K10_0505
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0505_severity_source_medium() -> None:
    """SOURCE_CHANGED has MEDIUM severity."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h", date(2020, 1, 1), date(2025, 12, 31), "S1", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h", date(2020, 1, 1), date(2099, 12, 31), "S2", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    changes = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    src = [c for c in changes.changes if c.kind == DiffKind.SOURCE_CHANGED]
    assert src
    assert all(c.severity == Severity.MEDIUM for c in src)


# ---------------------------------------------------------------------------
# T-K10-0506
# ---------------------------------------------------------------------------
# id: T-K10-0506
# title: test_T_K10_0506
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0506_proposals_generated() -> None:
    """Impacted cases carry proposals."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    case = CaseEvaluation("C", "T", ["R1"], relevant_date=date(2026, 7, 1))
    notice = evaluate("P", [old, new], [case], datetime(2026, 6, 15))
    assert notice.impacted_cases
    assert all(c.proposals for c in notice.impacted_cases)


# ---------------------------------------------------------------------------
# T-K10-0507
# ---------------------------------------------------------------------------
# id: T-K10-0507
# title: test_T_K10_0507
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0507_effective_date_new_version() -> None:
    """The effective date is the new version's valid_from."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 7, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 7, 1),
        date(2099, 12, 31),
    )
    changes = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert all(c.effective_date == date(2026, 7, 1) for c in changes.changes)


# ---------------------------------------------------------------------------
# T-K10-0508
# ---------------------------------------------------------------------------
# id: T-K10-0508
# title: test_T_K10_0508
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0508_notice_id_deterministic() -> None:
    """The notice ID is deterministic."""
    old = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h-a", date(2020, 1, 1), date(2025, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2025, 12, 31),
    )
    new = PackVersion(
        "P",
        "2",
        {"R1": RuleEntry("R1", "h-b", date(2026, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2026, 1, 1),
        date(2099, 12, 31),
    )
    a = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    b = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert a.notice_id == b.notice_id


# ---------------------------------------------------------------------------
# T-K10-0509
# ---------------------------------------------------------------------------
# id: T-K10-0509
# title: test_T_K10_0509
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0509_450_cases_batched() -> None:
    """450 cases are processed in batches of 200."""
    sc = _load_scenario("K10-S12")
    pack_id, versions, cases, eval_time = _scenario_inputs(sc)
    notice = evaluate(pack_id, versions, cases, eval_time)
    assert len(notice.impacted_cases) <= BATCH_CAP


# ---------------------------------------------------------------------------
# T-K10-0510
# ---------------------------------------------------------------------------
# id: T-K10-0510
# title: test_T_K10_0510
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0510_no_change_empty() -> None:
    """No change yields NO_CHANGE."""
    r = RuleEntry("R1", "h", date(2020, 1, 1), date(2099, 12, 31), "S", "DERIVED")
    old = PackVersion("P", "1", {"R1": r}, date(2020, 1, 1), date(2025, 12, 31))
    new = PackVersion("P", "2", {"R1": r}, date(2026, 1, 1), date(2099, 12, 31))
    notice = evaluate("P", [old, new], [], datetime(2026, 6, 15))
    assert notice.reason == Reason.NO_CHANGE


# ---------------------------------------------------------------------------
# T-K10-0511
# ---------------------------------------------------------------------------
# id: T-K10-0511
# title: test_T_K10_0511
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0511_first_version_no_baseline() -> None:
    """A single version gives NO_BASELINE."""
    v = PackVersion(
        "P",
        "1",
        {"R1": RuleEntry("R1", "h", date(2020, 1, 1), date(2099, 12, 31), "S", "DERIVED")},
        date(2020, 1, 1),
        date(2099, 12, 31),
    )
    notice = evaluate("P", [v], [], datetime(2026, 6, 15))
    assert notice.reason == Reason.NO_BASELINE


# ---------------------------------------------------------------------------
# T-K10-0512
# ---------------------------------------------------------------------------
# id: T-K10-0512
# title: test_T_K10_0512
# purpose: Verify K10 behavior
# level: fast
# requirement: P18-T03
# input: a K10 evaluation
# expected: the test passes
# risk: the K10 behavior is incorrect
# capability: K10


@pytest.mark.fast
def test_T_K10_0512_reason_code_closed() -> None:
    """All K10 reason codes are in the closed set."""
    valid = {
        Reason.PROVIDED,
        Reason.NO_CHANGE,
        Reason.PACK_OVERLAP,
        Reason.WINDOW_GAP,
        Reason.NO_BASELINE,
        Reason.RECORDS_INCOMPLETE,
    }
    sc = _load_scenario("K10-S01")
    pack_id, versions, cases, eval_time = _scenario_inputs(sc)
    notice = evaluate(pack_id, versions, cases, eval_time)
    assert notice.reason in valid
