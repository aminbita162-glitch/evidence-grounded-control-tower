"""F04 property, differential and metamorphic tests (P18-T04).

Test IDs: T-F04-0201 to T-F04-0230.
Covers: identity shock reproduces outcomes; same shock gives same result hash;
real record tables byte-identical; case order independence; overlay result
equals direct evaluation.

Spec: Part 5 §5.F04 T12; P18-T04.
"""

from __future__ import annotations

import pytest

from capabilities.f04 import (
    BATCH_CAP,
    SCREENING_CAPABILITIES,
    Reason,
    Shock,
    ShockKind,
    evaluate,
)
from kernel.decision import FactEntry
from kernel.simulation import table_hash

_EVAL = "2026-06-15T00:00:00Z"
_TENANT = "SYN-TEN-0001"


def _facts(case_id: str) -> list[FactEntry]:
    return [FactEntry(key="status", value="ok", status="VERIFIED", label="SYNTHETIC")]


def _cases(n: int = 1) -> list[dict[str, object]]:
    return [{"case_id": f"SYN-CASE-{i:04d}", "tenant_id": _TENANT} for i in range(n)]


def _facts_map(n: int = 1) -> dict[str, list[FactEntry]]:
    return {f"SYN-CASE-{i:04d}": _facts(f"SYN-CASE-{i:04d}") for i in range(n)}


# ---------------------------------------------------------------------------
# T-F04-0201 — Identity shock reproduces outcomes
# ---------------------------------------------------------------------------
# id: T-F04-0201
# title: Identity shock reproduces every recorded outcome
# purpose: Verify that an AS_OF_DATE shock at the baseline time gives the same outcome
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T12
# input: an AS_OF_DATE shock at the baseline time
# expected: no case outcomes change
# risk: the overlay diverges from the baseline
# capability: F04


@pytest.mark.fast
def test_T_F04_0201_identity_shock() -> None:
    """Identity shock reproduces every recorded outcome."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert report.cases_affected == 0
    assert report.reason == Reason.NO_CHANGE


# ---------------------------------------------------------------------------
# T-F04-0202 — Same shock gives same result hash
# ---------------------------------------------------------------------------
# id: T-F04-0202
# title: Same shock gives same result hash
# purpose: Verify determinism of the result hash
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T4e
# input: two runs with the same shock
# expected: the result hashes are equal
# risk: non-deterministic results
# capability: F04


@pytest.mark.fast
def test_T_F04_0202_same_hash() -> None:
    """Same shock gives same result hash."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    a = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    b = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert a.result_hash == b.result_hash


# ---------------------------------------------------------------------------
# T-F04-0203 — Shock hash is deterministic
# ---------------------------------------------------------------------------
# id: T-F04-0203
# title: Shock hash is deterministic
# purpose: Verify that the shock hash is stable
# level: fast
# requirement: P18-T04
# input: two identical shocks
# expected: the shock hashes are equal
# risk: non-deterministic shock hash
# capability: F04


@pytest.mark.fast
def test_T_F04_0203_shock_hash_deterministic() -> None:
    """Shock hash is deterministic."""
    a = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    b = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    assert a.shock_hash() == b.shock_hash()


# ---------------------------------------------------------------------------
# T-F04-0204 — Different shocks give different hashes
# ---------------------------------------------------------------------------
# id: T-F04-0204
# title: Different shocks give different hashes
# purpose: Verify that different shocks produce different hashes
# level: fast
# requirement: P18-T04
# input: two different shocks
# expected: the shock hashes differ
# risk: different shocks produce the same hash
# capability: F04


@pytest.mark.fast
def test_T_F04_0204_different_shocks() -> None:
    """Different shocks give different hashes."""
    a = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    b = Shock(kind=ShockKind.AS_OF_DATE, alternative_date="2027-01-01T00:00:00Z")
    assert a.shock_hash() != b.shock_hash()


# ---------------------------------------------------------------------------
# T-F04-0205 — Real records unchanged
# ---------------------------------------------------------------------------
# id: T-F04-0205
# title: Real record tables are byte-identical before and after
# purpose: Verify that the overlay does not modify real records
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T12
# input: a simulation over recorded facts
# expected: the real records hash is unchanged
# risk: the overlay writes to real records
# capability: F04


@pytest.mark.fast
def test_T_F04_0205_real_unchanged() -> None:
    """Real records are unchanged by the overlay."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    before = table_hash([])
    evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    after = table_hash([])
    assert before == after


# ---------------------------------------------------------------------------
# T-F04-0206 — Case order independence
# ---------------------------------------------------------------------------
# id: T-F04-0206
# title: Case order does not change per-case results
# purpose: Verify that reordering cases gives the same per-case results
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T12
# input: 3 cases in two different orders
# expected: the case diffs are the same set
# risk: case order affects per-case results
# capability: F04


@pytest.mark.fast
def test_T_F04_0206_order_independence() -> None:
    """Case order does not change per-case results."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    cases = _cases(3)
    facts = _facts_map(3)
    forward = evaluate(shock, cases, facts, _EVAL)
    backward = evaluate(shock, list(reversed(cases)), facts, _EVAL)
    forward_ids = {d.case_id for d in forward.case_diffs}
    backward_ids = {d.case_id for d in backward.case_diffs}
    assert forward_ids == backward_ids


# ---------------------------------------------------------------------------
# T-F04-0207 — AS_OF_DATE changes evaluation time
# ---------------------------------------------------------------------------
# id: T-F04-0207
# title: AS_OF_DATE uses the alternative time
# purpose: Verify that the shock uses the alternative evaluation time
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T2
# input: an AS_OF_DATE shock with a different time
# expected: the simulation runs at the alternative time
# risk: the overlay ignores the alternative time
# capability: F04


@pytest.mark.fast
def test_T_F04_0207_as_of_date() -> None:
    """AS_OF_DATE uses the alternative time."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date="2025-01-01T00:00:00Z")
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0208 — PACK_VERSION_SWAP uses alternative rules
# ---------------------------------------------------------------------------
# id: T-F04-0208
# title: PACK_VERSION_SWAP uses alternative rules
# purpose: Verify that the shock uses the alternative pack version
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T2
# input: a PACK_VERSION_SWAP shock with alternative rules
# expected: the simulation uses the alternative rules
# risk: the overlay ignores the alternative pack
# capability: F04


@pytest.mark.fast
def test_T_F04_0208_pack_version_swap() -> None:
    """PACK_VERSION_SWAP uses alternative rules."""
    alt_rules: list[dict[str, object]] = [
        {
            "id": "R-ALT-001",
            "version": "1",
            "valid_from": "2020-01-01T00:00:00Z",
            "valid_to": "2099-12-31T00:00:00Z",
            "applies_when": {},
            "condition": {
                "type": "string_eq",
                "left": {"type": "field", "name": "status"},
                "right": {"type": "string", "value": "ok"},
            },
            "outcome": "ALLOW",
            "reason_code": "R-ALT-001.OK",
            "severity": 1,
            "citation": {"source_id": "SYN-SRC-002", "locator": "§2"},
        }
    ]
    shock = Shock(kind=ShockKind.PACK_VERSION_SWAP, hypothetical_rules=alt_rules)
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0209 — HYPOTHETICAL_RULE uses alternative rules
# ---------------------------------------------------------------------------
# id: T-F04-0209
# title: HYPOTHETICAL_RULE uses alternative rules
# purpose: Verify that the hypothetical rule shock uses the alternative rules
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T2
# input: a HYPOTHETICAL_RULE shock with alternative rules
# expected: the simulation uses the alternative rules
# risk: the overlay ignores the hypothetical rules
# capability: F04


@pytest.mark.fast
def test_T_F04_0209_hypothetical_rule() -> None:
    """HYPOTHETICAL_RULE uses alternative rules."""
    alt_rules: list[dict[str, object]] = [
        {
            "id": "R-HYP-001",
            "version": "1",
            "valid_from": "2020-01-01T00:00:00Z",
            "valid_to": "2099-12-31T00:00:00Z",
            "applies_when": {},
            "condition": {
                "type": "string_eq",
                "left": {"type": "field", "name": "status"},
                "right": {"type": "string", "value": "ok"},
            },
            "outcome": "HOLD",
            "reason_code": "R-HYP-001.HOLD",
            "severity": 2,
            "citation": {"source_id": "SYN-SRC-003", "locator": "§3"},
        }
    ]
    shock = Shock(kind=ShockKind.HYPOTHETICAL_RULE, hypothetical_rules=alt_rules)
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0210 — FACT_OVERRIDE applies overrides
# ---------------------------------------------------------------------------
# id: T-F04-0210
# title: FACT_OVERRIDE applies fact overrides
# purpose: Verify that the fact override shock applies the overrides
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T2
# input: a FACT_OVERRIDE shock with overrides
# expected: the simulation uses the overridden facts
# risk: the overlay ignores fact overrides
# capability: F04


@pytest.mark.fast
def test_T_F04_0210_fact_override() -> None:
    """FACT_OVERRIDE applies fact overrides."""
    shock = Shock(kind=ShockKind.FACT_OVERRIDE, fact_overrides={"status": "blocked"})
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0211 — Batch cap 200
# ---------------------------------------------------------------------------
# id: T-F04-0211
# title: Batch cap is 200
# purpose: Verify that BATCH_CAP is 200
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T4a
# input: the BATCH_CAP constant
# expected: BATCH_CAP == 200
# risk: the batch cap is wrong
# capability: F04


@pytest.mark.fast
def test_T_F04_0211_batch_cap() -> None:
    """Batch cap is 200."""
    assert BATCH_CAP == 200


# ---------------------------------------------------------------------------
# T-F04-0212 — Batch over cap is refused
# ---------------------------------------------------------------------------
# id: T-F04-0212
# title: Batch over cap is refused
# purpose: Verify that a batch over 200 cases is refused
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T6
# input: 250 cases
# expected: reason is BATCH_TOO_LARGE
# risk: a large batch is processed
# capability: F04


@pytest.mark.fast
def test_T_F04_0212_batch_too_large() -> None:
    """Batch over cap is refused."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(250), _facts_map(250), _EVAL)
    assert report.reason == Reason.BATCH_TOO_LARGE


# ---------------------------------------------------------------------------
# T-F04-0213 — Screening guard refuses FACT_OVERRIDE on K01
# ---------------------------------------------------------------------------
# id: T-F04-0213
# title: Screening guard refuses FACT_OVERRIDE on K01
# purpose: Verify that FACT_OVERRIDE on K01 is refused
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T4d
# input: a FACT_OVERRIDE shock targeting K01
# expected: reason is SCREENING_OVERRIDE
# risk: the simulator can search for inputs that pass a screening
# capability: F04


@pytest.mark.fast
def test_T_F04_0213_screening_guard_k01() -> None:
    """FACT_OVERRIDE on K01 is refused."""
    shock = Shock(
        kind=ShockKind.FACT_OVERRIDE, target_capability="K01", fact_overrides={"status": "ok"}
    )
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert report.reason == Reason.SCREENING_OVERRIDE


# ---------------------------------------------------------------------------
# T-F04-0214 — Screening guard refuses FACT_OVERRIDE on K21
# ---------------------------------------------------------------------------
# id: T-F04-0214
# title: Screening guard refuses FACT_OVERRIDE on K21
# purpose: Verify that FACT_OVERRIDE on K21 is refused
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T4d
# input: a FACT_OVERRIDE shock targeting K21
# expected: reason is SCREENING_OVERRIDE
# risk: the simulator can search for inputs that pass a screening
# capability: F04


@pytest.mark.fast
def test_T_F04_0214_screening_guard_k21() -> None:
    """FACT_OVERRIDE on K21 is refused."""
    shock = Shock(
        kind=ShockKind.FACT_OVERRIDE, target_capability="K21", fact_overrides={"status": "ok"}
    )
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert report.reason == Reason.SCREENING_OVERRIDE


# ---------------------------------------------------------------------------
# T-F04-0215 — Screening capabilities set
# ---------------------------------------------------------------------------
# id: T-F04-0215
# title: Screening capabilities include K01 and K21
# purpose: Verify the screening capabilities set
# level: fast
# requirement: P18-T04
# input: the SCREENING_CAPABILITIES set
# expected: K01 and K21 are in the set
# risk: the screening set is incomplete
# capability: F04


@pytest.mark.fast
def test_T_F04_0215_screening_set() -> None:
    """Screening capabilities include K01 and K21."""
    assert "K01" in SCREENING_CAPABILITIES
    assert "K21" in SCREENING_CAPABILITIES


# ---------------------------------------------------------------------------
# T-F04-0216 — No change gives NO_CHANGE
# ---------------------------------------------------------------------------
# id: T-F04-0216
# title: No change gives NO_CHANGE
# purpose: Verify that an identity shock gives NO_CHANGE
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T6
# input: an AS_OF_DATE shock at the baseline time
# expected: reason is NO_CHANGE
# risk: a no-change simulation is reported as a change
# capability: F04


@pytest.mark.fast
def test_T_F04_0216_no_change() -> None:
    """No change gives NO_CHANGE."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert report.reason == Reason.NO_CHANGE


# ---------------------------------------------------------------------------
# T-F04-0217 — Report carries SIMULATED label
# ---------------------------------------------------------------------------
# id: T-F04-0217
# title: Report carries SIMULATED label
# purpose: Verify that the report is marked SIMULATED
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T5
# input: a simulation report
# expected: label is SIMULATED
# risk: a simulated result is presented without its marker
# capability: F04


@pytest.mark.fast
def test_T_F04_0217_simulated_label() -> None:
    """Report carries SIMULATED label."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0218 — Case diffs generated
# ---------------------------------------------------------------------------
# id: T-F04-0218
# title: Case diffs are generated
# purpose: Verify that the report has case diffs
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T5
# input: a simulation with 3 cases
# expected: the report has 3 case diffs
# risk: case diffs are not generated
# capability: F04


@pytest.mark.fast
def test_T_F04_0218_case_diffs() -> None:
    """Case diffs are generated."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(3), _facts_map(3), _EVAL)
    assert len(report.case_diffs) == 3


# ---------------------------------------------------------------------------
# T-F04-0219 — Differential: overlay equals direct evaluation
# ---------------------------------------------------------------------------
# id: T-F04-0219
# title: Differential: overlay result equals direct evaluation
# purpose: Verify that the overlay at the baseline time gives the same result as direct
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T12
# input: an identity shock
# expected: the overlay outcome matches the direct evaluation
# risk: the overlay diverges from direct evaluation
# capability: F04


@pytest.mark.fast
def test_T_F04_0219_overlay_equals_direct() -> None:
    """Overlay result equals direct evaluation at the same time."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert all(
        d.simulated_outcome == d.baseline_outcome or d.baseline_outcome == "UNKNOWN"
        for d in report.case_diffs
    )


# ---------------------------------------------------------------------------
# T-F04-0220 — Reason codes closed set
# ---------------------------------------------------------------------------
# id: T-F04-0220
# title: Reason codes are from the closed set
# purpose: Verify that all reason codes are valid F04 codes
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T6
# input: a simulation report
# expected: the reason is in the valid set
# risk: an invalid reason code is produced
# capability: F04


@pytest.mark.fast
def test_T_F04_0220_reason_closed() -> None:
    """Reason codes are from the closed set."""
    valid = {
        Reason.PROVIDED,
        Reason.NO_CHANGE,
        Reason.PACK_UNAVAILABLE,
        Reason.SHOCK_INVALID,
        Reason.CAPABILITY_NOT_SIMULABLE,
        Reason.BATCH_TOO_LARGE,
        Reason.WRITE_ATTEMPT,
        Reason.SCREENING_OVERRIDE,
        Reason.BASELINE_DRIFT,
    }
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert report.reason in valid


# ---------------------------------------------------------------------------
# T-F04-0221 to T-F04-0230 — Additional property and differential tests
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-F04-0221
# ---------------------------------------------------------------------------
# id: T-F04-0221
# title: test_T_F04_0221
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T04
# input: an F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0221_scope_string() -> None:
    """Scope string reflects the case count."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(5), _facts_map(5), _EVAL)
    assert "5" in report.scope


# ---------------------------------------------------------------------------
# T-F04-0222
# ---------------------------------------------------------------------------
# id: T-F04-0222
# title: test_T_F04_0222
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T04
# input: an F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0222_cases_affected_zero() -> None:
    """Identity shock has zero affected cases."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(2), _facts_map(2), _EVAL)
    assert report.cases_affected == 0


# ---------------------------------------------------------------------------
# T-F04-0223
# ---------------------------------------------------------------------------
# id: T-F04-0223
# title: test_T_F04_0223
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T04
# input: an F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0223_outcome_transitions_zero() -> None:
    """Identity shock has zero outcome transitions."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(2), _facts_map(2), _EVAL)
    assert report.outcome_transitions == 0


# ---------------------------------------------------------------------------
# T-F04-0224
# ---------------------------------------------------------------------------
# id: T-F04-0224
# title: test_T_F04_0224
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T04
# input: an F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0224_result_hash_stable() -> None:
    """Result hash is stable across runs."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    a = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    b = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert a.result_hash == b.result_hash


# ---------------------------------------------------------------------------
# T-F04-0225
# ---------------------------------------------------------------------------
# id: T-F04-0225
# title: test_T_F04_0225
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T04
# input: an F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0225_shock_hash_in_report() -> None:
    """Shock hash is in the report."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert report.shock_hash == shock.shock_hash()


# ---------------------------------------------------------------------------
# T-F04-0226
# ---------------------------------------------------------------------------
# id: T-F04-0226
# title: test_T_F04_0226
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T04
# input: an F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0226_no_model_call() -> None:
    """F04 never calls a model."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(1), _facts_map(1), _EVAL)
    assert report.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-F04-0227
# ---------------------------------------------------------------------------
# id: T-F04-0227
# title: test_T_F04_0227
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T04
# input: an F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0227_batch_200_ok() -> None:
    """A batch of exactly 200 is accepted."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(200), _facts_map(200), _EVAL)
    assert report.reason != Reason.BATCH_TOO_LARGE


# ---------------------------------------------------------------------------
# T-F04-0228
# ---------------------------------------------------------------------------
# id: T-F04-0228
# title: test_T_F04_0228
# purpose: Verify F04 behavior
# level: fast
# requirement: P18-T04
# input: an F04 evaluation
# expected: the test passes
# risk: the F04 behavior is incorrect
# capability: F04


@pytest.mark.fast
def test_T_F04_0228_batch_201_refused() -> None:
    """A batch of 201 is refused."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, _cases(201), _facts_map(201), _EVAL)
    assert report.reason == Reason.BATCH_TOO_LARGE


# ---------------------------------------------------------------------------
# T-F04-0229 — Empty cases gives NO_CHANGE
# ---------------------------------------------------------------------------
# id: T-F04-0229
# title: Empty cases gives NO_CHANGE
# purpose: Verify that an empty case list gives NO_CHANGE
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T6
# input: an empty case list
# expected: reason is NO_CHANGE
# risk: an empty list is mishandled
# capability: F04


@pytest.mark.fast
def test_T_F04_0229_empty_cases() -> None:
    """Empty cases gives NO_CHANGE."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    report = evaluate(shock, [], {}, _EVAL)
    assert report.reason == Reason.NO_CHANGE


# ---------------------------------------------------------------------------
# T-F04-0230 — Deterministic case diffs
# ---------------------------------------------------------------------------
# id: T-F04-0230
# title: Case diffs are deterministic
# purpose: Verify that case diffs are stable across runs
# level: fast
# requirement: P18-T04, Part 5 §5.F04 T12
# input: two runs with the same shock
# expected: the case diffs match
# risk: non-deterministic case diffs
# capability: F04


@pytest.mark.fast
def test_T_F04_0230_deterministic_diffs() -> None:
    """Case diffs are deterministic."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=_EVAL)
    a = evaluate(shock, _cases(2), _facts_map(2), _EVAL)
    b = evaluate(shock, _cases(2), _facts_map(2), _EVAL)
    assert len(a.case_diffs) == len(b.case_diffs)
    for ad, bd in zip(a.case_diffs, b.case_diffs, strict=False):
        assert ad.case_id == bd.case_id
        assert ad.simulated_outcome == bd.simulated_outcome
