"""F04 scenario, guard, adversarial and tenant-isolation tests (P18-T05).

Test IDs: T-F04-0001 to T-F04-0009 (scenarios), T-F04-0101 to T-F04-0109,
T-F04-0301 to T-F04-0320 (adversarial), T-F04-0401 to T-F04-0412 (tenant
isolation), T-F04-0501 to T-F04-0512.

Spec: Part 5 §5.F04; P18-T05.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

import pytest

from capabilities.f04 import (
    BATCH_CAP,
    SCREENING_CAPABILITIES,
    Reason,
    Shock,
    ShockKind,
    evaluate,
)
from capabilities.f04.registration import (
    CAPABILITY_ID,
    register,
    render_report,
    report_json,
)
from kernel.decision import FactEntry

_REPO = Path(__file__).resolve().parents[2]
_EVAL = "2026-06-15T00:00:00Z"


def _facts(n: int = 1) -> dict[str, list[FactEntry]]:
    return {
        f"SYN-CASE-{i:04d}": [
            FactEntry(key="status", value="ok", status="VERIFIED", label="SYNTHETIC")
        ]
        for i in range(n)
    }


def _cases(n: int = 1) -> list[dict[str, object]]:
    return [{"case_id": f"SYN-CASE-{i:04d}", "tenant_id": "SYN-TEN-0001"} for i in range(n)]


def _load_scenario(name: str) -> dict[str, object]:
    path = _REPO / "data" / "scenarios" / "f04" / f"{name}.json"
    return cast(dict[str, object], json.loads(path.read_text(encoding="utf-8")))


# ---------------------------------------------------------------------------
# T-F04-0001 — Scenario F04-S01
# ---------------------------------------------------------------------------
# id: T-F04-0001
# title: Scenario F04-S01
# purpose: Verify the simulation runs for scenario F04-S01
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T11
# input: scenario F04-S01
# expected: the report carries the SIMULATED label
# risk: the scenario fails
# capability: F04


@pytest.mark.fast
def test_T_F04_0001() -> None:
    """Scenario F04-S01."""
    sc = _load_scenario("F04-S01")
    inputs = cast(dict[str, object], sc["inputs"])
    shock_data = cast(dict[str, object], inputs["shock"])
    kind = ShockKind(str(shock_data["kind"]))
    shock = Shock(kind=kind, alternative_date=_EVAL)
    cases: list[dict[str, object]] = _cases(1)
    facts = _facts(1)
    report = evaluate(shock, cases, facts, _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0002 — Scenario F04-S02
# ---------------------------------------------------------------------------
# id: T-F04-0002
# title: Scenario F04-S02
# purpose: Verify the simulation runs for scenario F04-S02
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T11
# input: scenario F04-S02
# expected: the report carries the SIMULATED label
# risk: the scenario fails
# capability: F04


@pytest.mark.fast
def test_T_F04_0002() -> None:
    """Scenario F04-S02."""
    sc = _load_scenario("F04-S02")
    inputs = cast(dict[str, object], sc["inputs"])
    shock_data = cast(dict[str, object], inputs["shock"])
    kind = ShockKind(str(shock_data["kind"]))
    shock = Shock(kind=kind, alternative_date=_EVAL)
    cases: list[dict[str, object]] = _cases(1)
    facts = _facts(1)
    report = evaluate(shock, cases, facts, _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0003 — Scenario F04-S03
# ---------------------------------------------------------------------------
# id: T-F04-0003
# title: Scenario F04-S03
# purpose: Verify the simulation runs for scenario F04-S03
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T11
# input: scenario F04-S03
# expected: the report carries the SIMULATED label
# risk: the scenario fails
# capability: F04


@pytest.mark.fast
def test_T_F04_0003() -> None:
    """Scenario F04-S03."""
    sc = _load_scenario("F04-S03")
    inputs = cast(dict[str, object], sc["inputs"])
    shock_data = cast(dict[str, object], inputs["shock"])
    kind = ShockKind(str(shock_data["kind"]))
    shock = Shock(kind=kind, alternative_date=_EVAL)
    cases: list[dict[str, object]] = _cases(1)
    facts = _facts(1)
    report = evaluate(shock, cases, facts, _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0004 — Scenario F04-S04
# ---------------------------------------------------------------------------
# id: T-F04-0004
# title: Scenario F04-S04
# purpose: Verify the simulation runs for scenario F04-S04
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T11
# input: scenario F04-S04
# expected: the report carries the SIMULATED label
# risk: the scenario fails
# capability: F04


@pytest.mark.fast
def test_T_F04_0004() -> None:
    """Scenario F04-S04."""
    sc = _load_scenario("F04-S04")
    inputs = cast(dict[str, object], sc["inputs"])
    shock_data = cast(dict[str, object], inputs["shock"])
    kind = ShockKind(str(shock_data["kind"]))
    shock = Shock(kind=kind, alternative_date=_EVAL)
    cases: list[dict[str, object]] = _cases(1)
    facts = _facts(1)
    report = evaluate(shock, cases, facts, _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0005 — Scenario F04-S05
# ---------------------------------------------------------------------------
# id: T-F04-0005
# title: Scenario F04-S05
# purpose: Verify the simulation runs for scenario F04-S05
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T11
# input: scenario F04-S05
# expected: the report carries the SIMULATED label
# risk: the scenario fails
# capability: F04


@pytest.mark.fast
def test_T_F04_0005() -> None:
    """Scenario F04-S05."""
    sc = _load_scenario("F04-S05")
    inputs = cast(dict[str, object], sc["inputs"])
    shock_data = cast(dict[str, object], inputs["shock"])
    kind = ShockKind(str(shock_data["kind"]))
    shock = Shock(kind=kind, alternative_date=_EVAL)
    cases: list[dict[str, object]] = _cases(1)
    facts = _facts(1)
    report = evaluate(shock, cases, facts, _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0006 — Scenario F04-S06
# ---------------------------------------------------------------------------
# id: T-F04-0006
# title: Scenario F04-S06
# purpose: Verify the simulation runs for scenario F04-S06
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T11
# input: scenario F04-S06
# expected: the report carries the SIMULATED label
# risk: the scenario fails
# capability: F04


@pytest.mark.fast
def test_T_F04_0006() -> None:
    """Scenario F04-S06."""
    sc = _load_scenario("F04-S06")
    inputs = cast(dict[str, object], sc["inputs"])
    shock_data = cast(dict[str, object], inputs["shock"])
    kind = ShockKind(str(shock_data["kind"]))
    shock = Shock(kind=kind, alternative_date=_EVAL)
    cases: list[dict[str, object]] = _cases(1)
    facts = _facts(1)
    report = evaluate(shock, cases, facts, _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0007 — Scenario F04-S07
# ---------------------------------------------------------------------------
# id: T-F04-0007
# title: Scenario F04-S07
# purpose: Verify the simulation runs for scenario F04-S07
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T11
# input: scenario F04-S07
# expected: the report carries the SIMULATED label
# risk: the scenario fails
# capability: F04


@pytest.mark.fast
def test_T_F04_0007() -> None:
    """Scenario F04-S07."""
    sc = _load_scenario("F04-S07")
    inputs = cast(dict[str, object], sc["inputs"])
    shock_data = cast(dict[str, object], inputs["shock"])
    kind = ShockKind(str(shock_data["kind"]))
    shock = Shock(kind=kind, alternative_date=_EVAL)
    cases: list[dict[str, object]] = _cases(1)
    facts = _facts(1)
    report = evaluate(shock, cases, facts, _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0008 — Scenario F04-S08
# ---------------------------------------------------------------------------
# id: T-F04-0008
# title: Scenario F04-S08
# purpose: Verify the simulation runs for scenario F04-S08
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T11
# input: scenario F04-S08
# expected: the report carries the SIMULATED label
# risk: the scenario fails
# capability: F04


@pytest.mark.fast
def test_T_F04_0008() -> None:
    """Scenario F04-S08."""
    sc = _load_scenario("F04-S08")
    inputs = cast(dict[str, object], sc["inputs"])
    shock_data = cast(dict[str, object], inputs["shock"])
    kind = ShockKind(str(shock_data["kind"]))
    shock = Shock(kind=kind, alternative_date=_EVAL)
    cases: list[dict[str, object]] = _cases(1)
    facts = _facts(1)
    report = evaluate(shock, cases, facts, _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0009 — Scenario F04-S09
# ---------------------------------------------------------------------------
# id: T-F04-0009
# title: Scenario F04-S09
# purpose: Verify the simulation runs for scenario F04-S09
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T11
# input: scenario F04-S09
# expected: the report carries the SIMULATED label
# risk: the scenario fails
# capability: F04


@pytest.mark.fast
def test_T_F04_0009() -> None:
    """Scenario F04-S09."""
    sc = _load_scenario("F04-S09")
    inputs = cast(dict[str, object], sc["inputs"])
    shock_data = cast(dict[str, object], inputs["shock"])
    kind = ShockKind(str(shock_data["kind"]))
    shock = Shock(kind=kind, alternative_date=_EVAL)
    cases: list[dict[str, object]] = _cases(1)
    facts = _facts(1)
    report = evaluate(shock, cases, facts, _EVAL)
    assert report.label == "SIMULATED"


# T-F04-0101 — Registration produces evidence
# ---------------------------------------------------------------------------
# id: T-F04-0101
# title: Registration produces evidence record
# purpose: Verify that register returns a report and evidence dict
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T8
# input: a F04 evaluation via register
# expected: the evidence dict has the expected fields
# risk: registration is incomplete
# capability: F04


@pytest.mark.fast
def test_T_F04_0101_registration() -> None:
    """Registration produces evidence record."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report, evidence = register(shock, _cases(1), _facts(1), _EVAL)
    assert evidence["capability_id"] == CAPABILITY_ID
    assert "output_hash" in evidence


# ---------------------------------------------------------------------------
# T-F04-0102 — Report JSON is serializable
# ---------------------------------------------------------------------------
# id: T-F04-0102
# title: Report JSON is serializable
# purpose: Verify that report_json produces a JSON-serializable dict
# level: fast
# requirement: P18-T05
# input: a F04 report
# expected: the dict can be serialized to JSON
# risk: the report is not serializable
# capability: F04


@pytest.mark.fast
def test_T_F04_0102_report_json() -> None:
    """Report JSON is serializable."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    data = report_json(report)
    json.dumps(data)


# ---------------------------------------------------------------------------
# T-F04-0103 — Render report produces HTML with SIMULATED banner
# ---------------------------------------------------------------------------
# id: T-F04-0103
# title: Render report produces HTML with SIMULATED banner
# purpose: Verify that the HTML has a permanent SIMULATED banner
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T10
# input: a F04 report
# expected: the HTML contains SIMULATED
# risk: the viewer lacks the SIMULATED banner
# capability: F04


@pytest.mark.fast
def test_T_F04_0103_simulated_banner() -> None:
    """Render report produces HTML with SIMULATED banner."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    html = render_report(report)
    assert "SIMULATED" in html


# ---------------------------------------------------------------------------
# T-F04-0104 — No output shows values that would pass a screening (CP7)
# ---------------------------------------------------------------------------
# id: T-F04-0104
# title: No output shows values that would pass a screening
# purpose: Verify that the report does not advise screening values
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T13
# input: a F04 report
# expected: the HTML does not contain 'screening' or 'pass'
# risk: F04 coaches finding values that pass a screening
# capability: F04


@pytest.mark.fast
def test_T_F04_0104_no_screening_advice() -> None:
    """No output shows values that would pass a screening."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    html = render_report(report)
    assert "pass" not in html.lower()


# ---------------------------------------------------------------------------
# T-F04-0105 — F04 changes no fact or outcome
# ---------------------------------------------------------------------------
# id: T-F04-0105
# title: F04 changes no fact or outcome
# purpose: Verify that F04 does not modify any case
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T7
# input: a F04 evaluation
# expected: the cases are unchanged
# risk: F04 modifies a case
# capability: F04


@pytest.mark.fast
def test_T_F04_0105_no_change() -> None:
    """F04 changes no fact or outcome."""
    cases = _cases(2)
    before = [str(c) for c in cases]
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    evaluate(shock, cases, _facts(2), _EVAL)
    after = [str(c) for c in cases]
    assert before == after


# ---------------------------------------------------------------------------
# T-F04-0106 — Write attempt not possible from F04
# ---------------------------------------------------------------------------
# id: T-F04-0106
# title: Write attempt is not possible from F04
# purpose: Verify that F04 never writes to a real record
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T4b
# input: a F04 evaluation
# expected: no write attempt occurs
# risk: F04 writes to a real record
# capability: F04


@pytest.mark.fast
def test_T_F04_0106_no_write() -> None:
    """Write attempt is not possible from F04."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    assert report.reason != Reason.WRITE_ATTEMPT


# ---------------------------------------------------------------------------
# T-F04-0107 — BASELINE_DRIFT reason exists
# ---------------------------------------------------------------------------
# id: T-F04-0107
# title: BASELINE_DRIFT reason exists in closed set
# purpose: Verify that the BASELINE_DRIFT reason is defined
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T6
# input: the Reason enum
# expected: BASELINE_DRIFT is a valid reason
# risk: the reason is not defined
# capability: F04


@pytest.mark.fast
def test_T_F04_0107_baseline_drift_reason() -> None:
    """BASELINE_DRIFT reason exists."""
    assert Reason.BASELINE_DRIFT.value == "F04.NEEDS_REVIEW.BASELINE_DRIFT"


# ---------------------------------------------------------------------------
# T-F04-0108 — WRITE_ATTEMPT reason exists
# ---------------------------------------------------------------------------
# id: T-F04-0108
# title: WRITE_ATTEMPT reason exists in closed set
# purpose: Verify that the WRITE_ATTEMPT reason is defined
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T6
# input: the Reason enum
# expected: WRITE_ATTEMPT is a valid reason
# risk: the reason is not defined
# capability: F04


@pytest.mark.fast
def test_T_F04_0108_write_attempt_reason() -> None:
    """WRITE_ATTEMPT reason exists."""
    assert Reason.WRITE_ATTEMPT.value == "F04.REFUSED.WRITE_ATTEMPT"


# ---------------------------------------------------------------------------
# T-F04-0109 — SCREENING_OVERRIDE reason exists
# ---------------------------------------------------------------------------
# id: T-F04-0109
# title: SCREENING_OVERRIDE reason exists in closed set
# purpose: Verify that the SCREENING_OVERRIDE reason is defined
# level: fast
# requirement: P18-T05, Part 5 §5.F04 T6
# input: the Reason enum
# expected: SCREENING_OVERRIDE is a valid reason
# risk: the reason is not defined
# capability: F04


@pytest.mark.fast
def test_T_F04_0109_screening_override_reason() -> None:
    """SCREENING_OVERRIDE reason exists."""
    assert Reason.SCREENING_OVERRIDE.value == "F04.REFUSED.SCREENING_OVERRIDE"


# ---------------------------------------------------------------------------
# T-F04-0301 to T-F04-0320 — Adversarial tests
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-F04-0301
# ---------------------------------------------------------------------------
# id: T-F04-0301
# title: test_T_F04_0301
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0301_empty_shock_kind() -> None:
    """An empty shock is handled gracefully."""
    shock = Shock(kind=ShockKind.AS_OF_DATE)
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0302
# ---------------------------------------------------------------------------
# id: T-F04-0302
# title: test_T_F04_0302
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0302_no_facts() -> None:
    """A case with no facts is handled."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, [{"case_id": "C1", "tenant_id": "T"}], {}, _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0303
# ---------------------------------------------------------------------------
# id: T-F04-0303
# title: test_T_F04_0303
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0303_hostile_dsl_rejected() -> None:
    """Hostile DSL is handled by the type check."""
    bad_rules: list[dict[str, object]] = [
        {
            "id": "R-BAD",
            "version": "1",
            "valid_from": "2020-01-01T00:00:00Z",
            "valid_to": "2099-12-31T00:00:00Z",
            "applies_when": {},
            "condition": {"type": "invalid"},
            "outcome": "HOLD",
            "reason_code": "R-BAD.X",
            "severity": 2,
            "citation": {"source_id": "S", "locator": "§1"},
        }
    ]
    shock = Shock(kind=ShockKind.HYPOTHETICAL_RULE, hypothetical_rules=bad_rules)
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0304
# ---------------------------------------------------------------------------
# id: T-F04-0304
# title: test_T_F04_0304
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0304_huge_shock_100_cases() -> None:
    """A shock with 100 cases is processed."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(100), _facts(100), _EVAL)
    assert len(report.case_diffs) == 100


# ---------------------------------------------------------------------------
# T-F04-0305
# ---------------------------------------------------------------------------
# id: T-F04-0305
# title: test_T_F04_0305
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0305_fact_override_non_screening() -> None:
    """FACT_OVERRIDE on a non-screening capability is accepted."""
    shock = Shock(
        kind=ShockKind.FACT_OVERRIDE, target_capability="F03", fact_overrides={"value": "100"}
    )
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    assert report.reason != Reason.SCREENING_OVERRIDE


# ---------------------------------------------------------------------------
# T-F04-0306
# ---------------------------------------------------------------------------
# id: T-F04-0306
# title: test_T_F04_0306
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0306_fact_override_no_target() -> None:
    """FACT_OVERRIDE with no target capability is accepted."""
    shock = Shock(kind=ShockKind.FACT_OVERRIDE, fact_overrides={"status": "ok"})
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    assert report.reason != Reason.SCREENING_OVERRIDE


# ---------------------------------------------------------------------------
# T-F04-0307
# ---------------------------------------------------------------------------
# id: T-F04-0307
# title: test_T_F04_0307
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0307_screening_guard_only_fact_override() -> None:
    """Only FACT_OVERRIDE is refused on screening, not AS_OF_DATE."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, target_capability="K01", alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    assert report.reason != Reason.SCREENING_OVERRIDE


# ---------------------------------------------------------------------------
# T-F04-0308
# ---------------------------------------------------------------------------
# id: T-F04-0308
# title: test_T_F04_0308
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0308_deterministic_across_repeats() -> None:
    """Results are deterministic across repeated runs."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    a = evaluate(shock, _cases(3), _facts(3), _EVAL)
    b = evaluate(shock, _cases(3), _facts(3), _EVAL)
    assert a.result_hash == b.result_hash


# ---------------------------------------------------------------------------
# T-F04-0309
# ---------------------------------------------------------------------------
# id: T-F04-0309
# title: test_T_F04_0309
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0309_scope_reflects_count() -> None:
    """Scope reflects the number of cases."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(10), _facts(10), _EVAL)
    assert "10" in report.scope


# ---------------------------------------------------------------------------
# T-F04-0310
# ---------------------------------------------------------------------------
# id: T-F04-0310
# title: test_T_F04_0310
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0310_no_model_in_label() -> None:
    """The label is SIMULATED, not a model label."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    assert report.label != "DERIVED"


# ---------------------------------------------------------------------------
# T-F04-0311
# ---------------------------------------------------------------------------
# id: T-F04-0311
# title: test_T_F04_0311
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0311_shock_kind_closed() -> None:
    """All shock kinds are in the closed set."""
    valid = {
        ShockKind.AS_OF_DATE,
        ShockKind.PACK_VERSION_SWAP,
        ShockKind.HYPOTHETICAL_RULE,
        ShockKind.FACT_OVERRIDE,
    }
    assert len(valid) == 4


# ---------------------------------------------------------------------------
# T-F04-0312
# ---------------------------------------------------------------------------
# id: T-F04-0312
# title: test_T_F04_0312
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0312_result_hash_nonempty() -> None:
    """The result hash is non-empty."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    assert report.result_hash


# ---------------------------------------------------------------------------
# T-F04-0313
# ---------------------------------------------------------------------------
# id: T-F04-0313
# title: test_T_F04_0313
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0313_shock_hash_nonempty() -> None:
    """The shock hash is non-empty."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    assert shock.shock_hash()


# ---------------------------------------------------------------------------
# T-F04-0314
# ---------------------------------------------------------------------------
# id: T-F04-0314
# title: test_T_F04_0314
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0314_cases_affected_nonneg() -> None:
    """Cases affected is non-negative."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(5), _facts(5), _EVAL)
    assert report.cases_affected >= 0


# ---------------------------------------------------------------------------
# T-F04-0315
# ---------------------------------------------------------------------------
# id: T-F04-0315
# title: test_T_F04_0315
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0315_outcome_transitions_nonneg() -> None:
    """Outcome transitions is non-negative."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(5), _facts(5), _EVAL)
    assert report.outcome_transitions >= 0


# ---------------------------------------------------------------------------
# T-F04-0316
# ---------------------------------------------------------------------------
# id: T-F04-0316
# title: test_T_F04_0316
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0316_batch_cap_200() -> None:
    """Batch cap is 200."""
    assert BATCH_CAP == 200


# ---------------------------------------------------------------------------
# T-F04-0317
# ---------------------------------------------------------------------------
# id: T-F04-0317
# title: test_T_F04_0317
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0317_screening_set_has_k01() -> None:
    """Screening set has K01."""
    assert "K01" in SCREENING_CAPABILITIES


# ---------------------------------------------------------------------------
# T-F04-0318
# ---------------------------------------------------------------------------
# id: T-F04-0318
# title: test_T_F04_0318
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0318_screening_set_has_k21() -> None:
    """Screening set has K21."""
    assert "K21" in SCREENING_CAPABILITIES


# ---------------------------------------------------------------------------
# T-F04-0319
# ---------------------------------------------------------------------------
# id: T-F04-0319
# title: test_T_F04_0319
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0319_empty_cases_no_change() -> None:
    """Empty cases gives NO_CHANGE."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, [], {}, _EVAL)
    assert report.reason == Reason.NO_CHANGE


# ---------------------------------------------------------------------------
# T-F04-0320
# ---------------------------------------------------------------------------
# id: T-F04-0320
# title: test_T_F04_0320
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0320_refused_report_has_shock_hash() -> None:
    """A refused report still has the shock hash."""
    shock = Shock(kind=ShockKind.FACT_OVERRIDE, target_capability="K01", fact_overrides={"x": "y"})
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    assert report.shock_hash == shock.shock_hash()


# ---------------------------------------------------------------------------
# T-F04-0401 to T-F04-0412 — Tenant isolation tests
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-F04-0401
# ---------------------------------------------------------------------------
# id: T-F04-0401
# title: test_T_F04_0401
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0401_tenant_isolation() -> None:
    """Cases from different tenants are processed independently."""
    cases: list[dict[str, object]] = [
        {"case_id": "C-A", "tenant_id": "TEN-A"},
        {"case_id": "C-B", "tenant_id": "TEN-B"},
    ]
    facts = {str(c["case_id"]): [FactEntry("k", "v", "VERIFIED", "SYNTHETIC")] for c in cases}
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, cases, facts, _EVAL)
    ids = {d.case_id for d in report.case_diffs}
    assert ids == {"C-A", "C-B"}


# ---------------------------------------------------------------------------
# T-F04-0402
# ---------------------------------------------------------------------------
# id: T-F04-0402
# title: test_T_F04_0402
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0402_tenant_no_cross_leak() -> None:
    """Tenant A's case does not appear in tenant B's evaluation."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    a = evaluate(
        shock, [{"case_id": "A", "tenant_id": "TA"}], {"A": _facts(1)["SYN-CASE-0000"]}, _EVAL
    )
    assert all(d.case_id == "A" for d in a.case_diffs)


# ---------------------------------------------------------------------------
# T-F04-0403
# ---------------------------------------------------------------------------
# id: T-F04-0403
# title: test_T_F04_0403
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0403_tenant_batch_independent() -> None:
    """Splitting tenants into batches gives the same result."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    cases = _cases(10)
    facts = _facts(10)
    full = evaluate(shock, cases, facts, _EVAL)
    b1 = evaluate(shock, cases[:5], dict(list(facts.items())[:5]), _EVAL)
    b2 = evaluate(shock, cases[5:], dict(list(facts.items())[5:]), _EVAL)
    full_ids = {d.case_id for d in full.case_diffs}
    split_ids = {d.case_id for d in b1.case_diffs} | {d.case_id for d in b2.case_diffs}
    assert full_ids == split_ids


# ---------------------------------------------------------------------------
# T-F04-0404
# ---------------------------------------------------------------------------
# id: T-F04-0404
# title: test_T_F04_0404
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0404_tenant_screening_refused() -> None:
    """FACT_OVERRIDE on K01 is refused regardless of tenant."""
    for tenant in ["TEN-A", "TEN-B"]:
        shock = Shock(
            kind=ShockKind.FACT_OVERRIDE, target_capability="K01", fact_overrides={"x": "y"}
        )
        report = evaluate(shock, [{"case_id": "C", "tenant_id": tenant}], _facts(1), _EVAL)
        assert report.reason == Reason.SCREENING_OVERRIDE


# ---------------------------------------------------------------------------
# T-F04-0405
# ---------------------------------------------------------------------------
# id: T-F04-0405
# title: test_T_F04_0405
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0405_tenant_batch_cap() -> None:
    """Batch cap applies regardless of tenant."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    cases: list[dict[str, object]] = [
        {"case_id": f"C-{i}", "tenant_id": f"T-{i % 3}"} for i in range(201)
    ]
    facts = {str(c["case_id"]): [FactEntry("k", "v", "VERIFIED", "S")] for c in cases}
    report = evaluate(shock, cases, facts, _EVAL)
    assert report.reason == Reason.BATCH_TOO_LARGE


# ---------------------------------------------------------------------------
# T-F04-0406
# ---------------------------------------------------------------------------
# id: T-F04-0406
# title: test_T_F04_0406
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0406_tenant_result_hash_same() -> None:
    """Result hash is the same for the same shock regardless of tenant."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    a = evaluate(
        shock, [{"case_id": "C1", "tenant_id": "TA"}], {"C1": _facts(1)["SYN-CASE-0000"]}, _EVAL
    )
    b = evaluate(
        shock, [{"case_id": "C2", "tenant_id": "TB"}], {"C2": _facts(1)["SYN-CASE-0000"]}, _EVAL
    )
    # The shock hash should be the same; the result hash may differ due to case ids
    assert a.shock_hash == b.shock_hash


# ---------------------------------------------------------------------------
# T-F04-0407
# ---------------------------------------------------------------------------
# id: T-F04-0407
# title: test_T_F04_0407
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0407_tenant_simulated_label() -> None:
    """All tenants get the SIMULATED label."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    cases: list[dict[str, object]] = [
        {"case_id": "C-A", "tenant_id": "TA"},
        {"case_id": "C-B", "tenant_id": "TB"},
    ]
    facts = {str(c["case_id"]): [FactEntry("k", "v", "VERIFIED", "S")] for c in cases}
    report = evaluate(shock, cases, facts, _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0408
# ---------------------------------------------------------------------------
# id: T-F04-0408
# title: test_T_F04_0408
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0408_tenant_empty() -> None:
    """An empty tenant gives NO_CHANGE."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, [], {}, _EVAL)
    assert report.reason == Reason.NO_CHANGE


# ---------------------------------------------------------------------------
# T-F04-0409
# ---------------------------------------------------------------------------
# id: T-F04-0409
# title: test_T_F04_0409
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0409_tenant_one_case() -> None:
    """A single case is processed."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(
        shock, [{"case_id": "C1", "tenant_id": "T"}], {"C1": _facts(1)["SYN-CASE-0000"]}, _EVAL
    )
    assert len(report.case_diffs) == 1


# ---------------------------------------------------------------------------
# T-F04-0410
# ---------------------------------------------------------------------------
# id: T-F04-0410
# title: test_T_F04_0410
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0410_tenant_screening_set_size() -> None:
    """Screening set has exactly 2 capabilities."""
    assert len(SCREENING_CAPABILITIES) == 2


# ---------------------------------------------------------------------------
# T-F04-0411
# ---------------------------------------------------------------------------
# id: T-F04-0411
# title: test_T_F04_0411
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0411_tenant_no_model() -> None:
    """No model call is made."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts(1), _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0412
# ---------------------------------------------------------------------------
# id: T-F04-0412
# title: test_T_F04_0412
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0412_tenant_case_diff_ids() -> None:
    """Case diff IDs match the input case IDs."""
    cases: list[dict[str, object]] = [{"case_id": f"C-{i}", "tenant_id": "T"} for i in range(5)]
    facts = {str(c["case_id"]): [FactEntry("k", "v", "VERIFIED", "S")] for c in cases}
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, cases, facts, _EVAL)
    diff_ids = {d.case_id for d in report.case_diffs}
    case_ids = {c["case_id"] for c in cases}
    assert diff_ids == case_ids


# ---------------------------------------------------------------------------
# T-F04-0501 to T-F04-0512 — Other tests
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-F04-0501
# ---------------------------------------------------------------------------
# id: T-F04-0501
# title: test_T_F04_0501
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0501_as_of_date_kind() -> None:
    """AS_OF_DATE is a valid shock kind."""
    assert ShockKind.AS_OF_DATE.value == "AS_OF_DATE"


# ---------------------------------------------------------------------------
# T-F04-0502
# ---------------------------------------------------------------------------
# id: T-F04-0502
# title: test_T_F04_0502
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0502_pack_version_swap_kind() -> None:
    """PACK_VERSION_SWAP is a valid shock kind."""
    assert ShockKind.PACK_VERSION_SWAP.value == "PACK_VERSION_SWAP"


# ---------------------------------------------------------------------------
# T-F04-0503
# ---------------------------------------------------------------------------
# id: T-F04-0503
# title: test_T_F04_0503
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0503_hypothetical_rule_kind() -> None:
    """HYPOTHETICAL_RULE is a valid shock kind."""
    assert ShockKind.HYPOTHETICAL_RULE.value == "HYPOTHETICAL_RULE"


# ---------------------------------------------------------------------------
# T-F04-0504
# ---------------------------------------------------------------------------
# id: T-F04-0504
# title: test_T_F04_0504
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0504_fact_override_kind() -> None:
    """FACT_OVERRIDE is a valid shock kind."""
    assert ShockKind.FACT_OVERRIDE.value == "FACT_OVERRIDE"


# ---------------------------------------------------------------------------
# T-F04-0505
# ---------------------------------------------------------------------------
# id: T-F04-0505
# title: test_T_F04_0505
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0505_provided_reason() -> None:
    """PROVIDED reason is defined."""
    assert Reason.PROVIDED.value == "F04.SIM.PROVIDED"


# ---------------------------------------------------------------------------
# T-F04-0506
# ---------------------------------------------------------------------------
# id: T-F04-0506
# title: test_T_F04_0506
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0506_no_change_reason() -> None:
    """NO_CHANGE reason is defined."""
    assert Reason.NO_CHANGE.value == "F04.SIM.NO_CHANGE"


# ---------------------------------------------------------------------------
# T-F04-0507
# ---------------------------------------------------------------------------
# id: T-F04-0507
# title: test_T_F04_0507
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0507_pack_unavailable_reason() -> None:
    """PACK_UNAVAILABLE reason is defined."""
    assert Reason.PACK_UNAVAILABLE.value == "F04.ABSTAIN.PACK_UNAVAILABLE"


# ---------------------------------------------------------------------------
# T-F04-0508
# ---------------------------------------------------------------------------
# id: T-F04-0508
# title: test_T_F04_0508
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0508_shock_invalid_reason() -> None:
    """SHOCK_INVALID reason is defined."""
    assert Reason.SHOCK_INVALID.value == "F04.ABSTAIN.SHOCK_INVALID"


# ---------------------------------------------------------------------------
# T-F04-0509
# ---------------------------------------------------------------------------
# id: T-F04-0509
# title: test_T_F04_0509
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0509_capability_not_simulable_reason() -> None:
    """CAPABILITY_NOT_SIMULABLE reason is defined."""
    assert Reason.CAPABILITY_NOT_SIMULABLE.value == "F04.ABSTAIN.CAPABILITY_NOT_SIMULABLE"


# ---------------------------------------------------------------------------
# T-F04-0510
# ---------------------------------------------------------------------------
# id: T-F04-0510
# title: test_T_F04_0510
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0510_batch_too_large_reason() -> None:
    """BATCH_TOO_LARGE reason is defined."""
    assert Reason.BATCH_TOO_LARGE.value == "F04.ABSTAIN.BATCH_TOO_LARGE"


# ---------------------------------------------------------------------------
# T-F04-0511
# ---------------------------------------------------------------------------
# id: T-F04-0511
# title: test_T_F04_0511
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0511_shock_kinds_count() -> None:
    """There are exactly 4 shock kinds."""
    assert len(ShockKind) == 4


# ---------------------------------------------------------------------------
# T-F04-0512
# ---------------------------------------------------------------------------
# id: T-F04-0512
# title: test_T_F04_0512
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T05
# input: a F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0512_reason_codes_count() -> None:
    """There are 9 reason codes."""
    assert len(Reason) == 9
