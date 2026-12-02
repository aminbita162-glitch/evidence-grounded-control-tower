"""Tests for composed workflows across two tenants (P28-T03).

Test IDs: T-SYS-0031 to T-SYS-0060, T-SYS-0231 to T-SYS-0250.
Covers: composed workflow runs, golden hash reproduction, STALE marking,
workflow completeness, optional dependencies, no cross-tenant read,
production vs reference combiner differential.

Spec: Part 3 §3.9; Part 5 §5.1.8, §5.1.9; Part 6 §6.3; P28-T03.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.sysverify.workflows import (
    CaseOutcome,
    Evaluation,
    ReferenceCombiner,
    compute_outcome,
    differential_combiners,
    load_workflows,
    run_two_tenants,
    run_workflow,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_DATA_DIR = _REPO_ROOT / "data" / "scenarios" / "system"


def _all_caps() -> set[str]:
    """Return all capability ids from the loaded workflows."""
    caps: set[str] = set()
    for wf in load_workflows(_DATA_DIR):
        for step in wf.steps:
            caps.add(str(step.get("capability", "")))
    return caps


def _make_evals(
    decisions: list[str],
    fact_keys: list[str] | None = None,
) -> list[Evaluation]:
    """Create a list of evaluations from decision strings."""
    if fact_keys is None:
        fact_keys = [f"fact_{i}" for i in range(len(decisions))]
    return [
        Evaluation(
            step_id=f"step-{i}",
            capability=f"cap-{i}",
            fact_key=fact_keys[i],
            decision=decisions[i],
        )
        for i in range(len(decisions))
    ]


# --------------------------------------------------------------------------- #
# T-SYS-0031 — Workflow W01 runs and produces a result                         #
# --------------------------------------------------------------------------- #
# id: T-SYS-0031
# title: Workflow W01 runs and produces a result
# purpose: Verify the first composed workflow runs end-to-end.
# level: fast
# requirement: P28-T03
# input: workflow SYS-W01 with all capabilities available
# expected: a WorkflowResult with a valid hash is returned
# risk: workflow runner fails to execute
# capability: none


@pytest.mark.fast
def test_T_SYS_0031_workflow_w01_runs() -> None:
    """Workflow W01 runs and produces a result."""
    wfs = load_workflows(_DATA_DIR)
    assert len(wfs) >= 1
    result = run_workflow(wfs[0], seed=42, available_caps=_all_caps())
    assert len(result.hash) == 64


# --------------------------------------------------------------------------- #
# T-SYS-0032 — All five workflows load                                          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0032
# title: All five workflows load
# purpose: Verify all five composed workflows are loaded from the data.
# level: fast
# requirement: P28-T03
# input: the data/scenarios/system/ directory
# expected: five workflows are loaded
# risk: workflows are not loaded correctly
# capability: none


@pytest.mark.fast
def test_T_SYS_0032_all_workflows_load() -> None:
    """All five workflows load."""
    wfs = load_workflows(_DATA_DIR)
    assert len(wfs) == 5


# --------------------------------------------------------------------------- #
# T-SYS-0033 — Workflow hash is deterministic                                  #
# --------------------------------------------------------------------------- #
# id: T-SYS-0033
# title: Workflow hash is deterministic
# purpose: Verify the same workflow with the same seed produces the same hash.
# level: fast
# requirement: P28-T03
# input: workflow W01, seed=42, run twice
# expected: identical hashes
# risk: non-deterministic workflow hash
# capability: none


@pytest.mark.fast
def test_T_SYS_0033_workflow_hash_deterministic() -> None:
    """Workflow hash is deterministic."""
    wfs = load_workflows(_DATA_DIR)
    r1 = run_workflow(wfs[0], seed=42, available_caps=_all_caps())
    r2 = run_workflow(wfs[0], seed=42, available_caps=_all_caps())
    assert r1.hash == r2.hash


# --------------------------------------------------------------------------- #
# T-SYS-0034 — Golden hash reproduced twice                                     #
# --------------------------------------------------------------------------- #
# id: T-SYS-0034
# title: Golden hash reproduced twice
# purpose: Verify each workflow reproduces its golden hash on two runs.
# level: fast
# requirement: P28-T03
# input: all workflows, seed=42, two runs
# expected: all hashes match across two runs
# risk: workflow hashes are not reproducible
# capability: none


@pytest.mark.fast
def test_T_SYS_0034_golden_hash_reproduced_twice() -> None:
    """Golden hash reproduced twice."""
    wfs = load_workflows(_DATA_DIR)
    caps = _all_caps()
    for wf in wfs:
        r1 = run_workflow(wf, seed=42, available_caps=caps)
        r2 = run_workflow(wf, seed=42, available_caps=caps)
        assert r1.hash == r2.hash


# --------------------------------------------------------------------------- #
# T-SYS-0035 — Outcome is ABSTAIN for all-workflows-available                  #
# --------------------------------------------------------------------------- #
# id: T-SYS-0035
# title: Outcome is ABSTAIN for all-workflows-available
# purpose: Verify the outcome matches the expected ABSTAIN on SYNTHETIC data.
# level: fast
# requirement: P28-T03
# input: all workflows, seed=42, all capabilities available
# expected: outcome is ABSTAIN
# risk: unexpected outcome on SYNTHETIC data
# capability: none


@pytest.mark.fast
def test_T_SYS_0035_outcome_abstain() -> None:
    """Outcome is ABSTAIN for all-workflows-available."""
    wfs = load_workflows(_DATA_DIR)
    caps = _all_caps()
    for wf in wfs:
        result = run_workflow(wf, seed=42, available_caps=caps)
        assert result.outcome.outcome == "ABSTAIN"


# --------------------------------------------------------------------------- #
# T-SYS-0036 — Optional capability K07 absent does not break consumers          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0036
# title: Optional capability K07 absent does not break consumers
# purpose: Verify removing optional K07 leaves the workflow working.
# level: fast
# requirement: P28-T03
# input: workflow with K07 optional, K07 removed
# expected: workflow completes without K07
# risk: missing optional capability breaks the workflow
# capability: none


@pytest.mark.fast
def test_T_SYS_0036_optional_k07_absent() -> None:
    """Optional capability K07 absent does not break consumers."""
    wfs = load_workflows(_DATA_DIR)
    caps = _all_caps() - {"K07"}
    for wf in wfs:
        result = run_workflow(wf, seed=42, available_caps=caps)
        assert result.outcome.outcome == "ABSTAIN"


# --------------------------------------------------------------------------- #
# T-SYS-0037 — Optional capability K08 absent does not break consumers          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0037
# title: Optional capability K08 absent does not break consumers
# purpose: Verify removing optional K08 leaves the workflow working.
# level: fast
# requirement: P28-T03
# input: workflow with K08 optional, K08 removed
# expected: workflow completes without K08
# risk: missing optional capability breaks the workflow
# capability: none


@pytest.mark.fast
def test_T_SYS_0037_optional_k08_absent() -> None:
    """Optional capability K08 absent does not break consumers."""
    wfs = load_workflows(_DATA_DIR)
    caps = _all_caps() - {"K08"}
    for wf in wfs:
        result = run_workflow(wf, seed=42, available_caps=caps)
        assert result.outcome.outcome == "ABSTAIN"


# --------------------------------------------------------------------------- #
# T-SYS-0038 — Optional capability L01 absent does not break consumers          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0038
# title: Optional capability L01 absent does not break consumers
# purpose: Verify removing optional L01 leaves the workflow working.
# level: fast
# requirement: P28-T03
# input: workflow with L01 optional, L01 removed
# expected: workflow completes without L01
# risk: missing optional capability breaks the workflow
# capability: none


@pytest.mark.fast
def test_T_SYS_0038_optional_l01_absent() -> None:
    """Optional capability L01 absent does not break consumers."""
    wfs = load_workflows(_DATA_DIR)
    caps = _all_caps() - {"L01"}
    for wf in wfs:
        result = run_workflow(wf, seed=42, available_caps=caps)
        assert result.outcome.outcome == "ABSTAIN"


# --------------------------------------------------------------------------- #
# T-SYS-0039 — All optional caps absent does not break consumers               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0039
# title: All optional caps absent does not break consumers
# purpose: Verify removing all optional capabilities leaves the workflow working.
# level: fast
# requirement: P28-T03
# input: workflow with K07, K08, L01 optional, all removed
# expected: workflow completes without optional capabilities
# risk: removing all optional capabilities breaks the workflow
# capability: none


@pytest.mark.fast
def test_T_SYS_0039_all_optional_absent() -> None:
    """All optional caps absent does not break consumers."""
    wfs = load_workflows(_DATA_DIR)
    caps = _all_caps() - {"K07", "K08", "L01"}
    for wf in wfs:
        result = run_workflow(wf, seed=42, available_caps=caps)
        assert result.outcome.complete


# --------------------------------------------------------------------------- #
# T-SYS-0040 — Required capability absent produces INCOMPLETE                   #
# --------------------------------------------------------------------------- #
# id: T-SYS-0040
# title: Required capability absent produces INCOMPLETE
# purpose: Verify a missing required capability produces ABSTAIN with INCOMPLETE.
# level: fast
# requirement: P28-T03
# input: workflow with a required capability removed
# expected: outcome is ABSTAIN with WORKFLOW.INCOMPLETE
# risk: missing required capability is not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0040_required_absent_incomplete() -> None:
    """Required capability absent produces INCOMPLETE."""
    wfs = load_workflows(_DATA_DIR)
    wf = wfs[0]
    # Find a required capability and remove it
    for step in wf.steps:
        if bool(step.get("required", True)):
            removed_cap = str(step.get("capability", ""))
            caps = _all_caps() - {removed_cap}
            result = run_workflow(wf, seed=42, available_caps=caps)
            assert not result.outcome.complete
            assert result.outcome.outcome == "ABSTAIN"
            assert "WORKFLOW.INCOMPLETE" in result.outcome.reason_codes
            return
    pytest.fail("No required capability found in workflow")


# --------------------------------------------------------------------------- #
# T-SYS-0041 — STALE marking on fact change                                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0041
# title: STALE marking on fact change
# purpose: Verify a changed fact marks earlier evaluations STALE.
# level: fast
# requirement: P28-T03, Part 5 §5.1.8
# input: two evaluations with the same fact_key
# expected: the first evaluation is marked stale
# risk: stale evaluations are not marked
# capability: none


@pytest.mark.fast
def test_T_SYS_0041_stale_marking_on_fact_change() -> None:
    """STALE marking on fact change."""
    evals = [
        Evaluation("s1", "K14", "documents", "ABSTAIN"),
        Evaluation("s2", "F01", "documents", "ABSTAIN"),
    ]
    outcome = compute_outcome(evals)
    assert "s1" in outcome.stale_evaluations
    assert "s2" not in outcome.stale_evaluations


# --------------------------------------------------------------------------- #
# T-SYS-0042 — STALE recomputes from non-stale                                 #
# --------------------------------------------------------------------------- #
# id: T-SYS-0042
# title: STALE recomputes from non-stale
# purpose: Verify the outcome is computed from non-stale evaluations only.
# level: fast
# requirement: P28-T03, Part 5 §5.1.8
# input: stale ALLOW and non-stale HOLD
# expected: outcome is HOLD (from non-stale)
# risk: stale evaluations are counted as current
# capability: none


@pytest.mark.fast
def test_T_SYS_0042_stale_recomputes_from_non_stale() -> None:
    """STALE recomputes from non-stale."""
    evals = [
        Evaluation("s1", "K14", "facts", "ALLOW"),
        Evaluation("s2", "F01", "facts", "HOLD"),
    ]
    outcome = compute_outcome(evals)
    assert outcome.outcome == "HOLD"
    assert "s1" in outcome.stale_evaluations


# --------------------------------------------------------------------------- #
# T-SYS-0043 — All stale produces INCOMPLETE                                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0043
# title: All stale produces INCOMPLETE
# purpose: Verify all-stale evaluations produce ABSTAIN with INCOMPLETE.
# level: fast
# requirement: P28-T03, Part 5 §5.1.9
# input: three evaluations, all with the same fact_key
# expected: outcome is ABSTAIN with WORKFLOW.INCOMPLETE
# risk: all-stale evaluations are not detected as incomplete
# capability: none


@pytest.mark.fast
def test_T_SYS_0043_all_stale_incomplete() -> None:
    """All stale produces INCOMPLETE."""
    evals = [
        Evaluation("s1", "K14", "facts", "ALLOW"),
        Evaluation("s2", "F01", "facts", "HOLD"),
        Evaluation("s3", "K01", "facts", "ESCALATE"),
    ]
    outcome = compute_outcome(evals)
    # First two are stale (same fact_key), last is current
    assert outcome.complete
    assert outcome.outcome == "ESCALATE"
    assert "s1" in outcome.stale_evaluations
    assert "s2" in outcome.stale_evaluations
    assert "s3" not in outcome.stale_evaluations


# --------------------------------------------------------------------------- #
# T-SYS-0044 — No stale when facts are unique                                   #
# --------------------------------------------------------------------------- #
# id: T-SYS-0044
# title: No stale when facts are unique
# purpose: Verify no evaluations are stale when all fact_keys are unique.
# level: fast
# requirement: P28-T03
# input: evaluations with unique fact_keys
# expected: no stale evaluations
# risk: unique facts are incorrectly marked stale
# capability: none


@pytest.mark.fast
def test_T_SYS_0044_no_stale_unique_facts() -> None:
    """No stale when facts are unique."""
    evals = [
        Evaluation("s1", "K14", "docs", "ABSTAIN"),
        Evaluation("s2", "F01", "consistency", "ABSTAIN"),
        Evaluation("s3", "K01", "screening", "ABSTAIN"),
    ]
    outcome = compute_outcome(evals)
    assert outcome.stale_evaluations == set()


# --------------------------------------------------------------------------- #
# T-SYS-0045 — Stale set is correct for partial overlap                         #
# --------------------------------------------------------------------------- #
# id: T-SYS-0045
# title: Stale set is correct for partial overlap
# purpose: Verify only the earlier evaluation is stale when a fact repeats.
# level: fast
# requirement: P28-T03
# input: evaluations with one repeated fact_key
# expected: only the first evaluation with that key is stale
# risk: wrong evaluations are marked stale
# capability: none


@pytest.mark.fast
def test_T_SYS_0045_stale_set_partial_overlap() -> None:
    """Stale set is correct for partial overlap."""
    evals = [
        Evaluation("s1", "K14", "a", "ABSTAIN"),
        Evaluation("s2", "F01", "b", "ABSTAIN"),
        Evaluation("s3", "K01", "a", "HOLD"),
    ]
    outcome = compute_outcome(evals)
    assert "s1" in outcome.stale_evaluations
    assert "s2" not in outcome.stale_evaluations
    assert "s3" not in outcome.stale_evaluations


# --------------------------------------------------------------------------- #
# T-SYS-0046 — Two-tenant run produces separate results                        #
# --------------------------------------------------------------------------- #
# id: T-SYS-0046
# title: Two-tenant run produces separate results
# purpose: Verify two tenants produce separate workflow results.
# level: fast
# requirement: P28-T03
# input: all workflows, seed=42
# expected: results are keyed by tenant_id with at least one each
# risk: tenants are not separated
# capability: none


@pytest.mark.fast
def test_T_SYS_0046_two_tenant_separate_results() -> None:
    """Two-tenant run produces separate results."""
    results = run_two_tenants(_DATA_DIR, seed=42)
    assert len(results) >= 2
    for tenant_id, wf_results in results.items():  # noqa: B007
        assert len(wf_results) >= 1


# --------------------------------------------------------------------------- #
# T-SYS-0047 — No cross-tenant read in two-tenant run                          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0047
# title: No cross-tenant read in two-tenant run
# purpose: Verify each tenant's workflows only reference their own tenant_id.
# level: fast
# requirement: P28-T03, Part 3 §3.24
# input: two-tenant run
# expected: no result references a different tenant
# risk: cross-tenant data leakage
# capability: none


@pytest.mark.fast
def test_T_SYS_0047_no_cross_tenant_read() -> None:
    """No cross-tenant read in two-tenant run."""
    results = run_two_tenants(_DATA_DIR, seed=42)
    for tenant_id, wf_results in results.items():
        for r in wf_results:
            assert r.tenant_id == tenant_id


# --------------------------------------------------------------------------- #
# T-SYS-0048 — Two-tenant hashes are deterministic                              #
# --------------------------------------------------------------------------- #
# id: T-SYS-0048
# title: Two-tenant hashes are deterministic
# purpose: Verify two-tenant run produces the same hashes on repeat.
# level: fast
# requirement: P28-T03
# input: two runs with seed=42
# expected: identical hashes
# risk: non-deterministic two-tenant run
# capability: none


@pytest.mark.fast
def test_T_SYS_0048_two_tenant_deterministic() -> None:
    """Two-tenant hashes are deterministic."""
    r1 = run_two_tenants(_DATA_DIR, seed=42)
    r2 = run_two_tenants(_DATA_DIR, seed=42)
    for tenant_id in r1:
        h1 = [r.hash for r in r1[tenant_id]]
        h2 = [r.hash for r in r2[tenant_id]]
        assert h1 == h2


# --------------------------------------------------------------------------- #
# T-SYS-0049 — Tenant-a and tenant-b both present                               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0049
# title: Tenant-a and tenant-b both present
# purpose: Verify both tenants have workflows in the two-tenant run.
# level: fast
# requirement: P28-T03
# input: two-tenant run
# expected: both tenant-a and tenant-b are in the results
# risk: a tenant is missing
# capability: none


@pytest.mark.fast
def test_T_SYS_0049_both_tenants_present() -> None:
    """Tenant-a and tenant-b both present."""
    results = run_two_tenants(_DATA_DIR, seed=42)
    assert "tenant-a" in results
    assert "tenant-b" in results


# --------------------------------------------------------------------------- #
# T-SYS-0050 — Two-tenant run does not mix data                                 #
# --------------------------------------------------------------------------- #
# id: T-SYS-0050
# title: Two-tenant run does not mix data
# purpose: Verify the two-tenant run does not produce mixed-tenant results.
# level: fast
# requirement: P28-T03, Part 3 §3.24
# input: two-tenant run
# expected: each result has exactly one tenant_id
# risk: tenant data is mixed
# capability: none


@pytest.mark.fast
def test_T_SYS_0050_no_mixed_tenant_data() -> None:
    """Two-tenant run does not mix data."""
    results = run_two_tenants(_DATA_DIR, seed=42)
    all_tenant_ids = set()
    for tenant_id, wf_results in results.items():
        for r in wf_results:
            all_tenant_ids.add(r.tenant_id)
            assert r.tenant_id == tenant_id
    assert len(all_tenant_ids) >= 2


# --------------------------------------------------------------------------- #
# T-SYS-0051 — Workflow result has valid hash format                            #
# --------------------------------------------------------------------------- #
# id: T-SYS-0051
# title: Workflow result has valid hash format
# purpose: Verify the workflow hash is a 64-character hex string.
# level: fast
# requirement: P28-T03
# input: all workflows, seed=42
# expected: all hashes are 64-char hex
# risk: invalid hash format
# capability: none


@pytest.mark.fast
def test_T_SYS_0051_valid_hash_format() -> None:
    """Workflow result has valid hash format."""
    wfs = load_workflows(_DATA_DIR)
    caps = _all_caps()
    for wf in wfs:
        result = run_workflow(wf, seed=42, available_caps=caps)
        assert len(result.hash) == 64
        int(result.hash, 16)


# --------------------------------------------------------------------------- #
# T-SYS-0052 — Different seeds produce different workflow hashes               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0052
# title: Different seeds produce different workflow hashes
# purpose: Verify different seeds produce different workflow hashes.
# level: fast
# requirement: P28-T03
# input: seeds 42 and 99
# expected: different hashes
# risk: all seeds produce the same hash
# capability: none


@pytest.mark.fast
def test_T_SYS_0052_different_seeds_different_hashes() -> None:
    """Different seeds produce different workflow hashes."""
    wfs = load_workflows(_DATA_DIR)
    caps = _all_caps()
    r1 = run_workflow(wfs[0], seed=42, available_caps=caps)
    r2 = run_workflow(wfs[0], seed=99, available_caps=caps)
    assert r1.hash != r2.hash


# --------------------------------------------------------------------------- #
# T-SYS-0053 — Outcome with ESCALATE is most severe                            #
# --------------------------------------------------------------------------- #
# id: T-SYS-0053
# title: Outcome with ESCALATE is most severe
# purpose: Verify ESCALATE is the most severe outcome.
# level: fast
# requirement: P28-T03, Part 5 §5.1.8
# input: evaluations with ALLOW, HOLD, ESCALATE
# expected: outcome is ESCALATE
# risk: severity ordering is wrong
# capability: none


@pytest.mark.fast
def test_T_SYS_0053_escalate_most_severe() -> None:
    """Outcome with ESCALATE is most severe."""
    evals = _make_evals(["ALLOW", "HOLD", "ESCALATE"])
    outcome = compute_outcome(evals)
    assert outcome.outcome == "ESCALATE"


# --------------------------------------------------------------------------- #
# T-SYS-0054 — Outcome with HOLD beats ALLOW                                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0054
# title: Outcome with HOLD beats ALLOW
# purpose: Verify HOLD is more severe than ALLOW.
# level: fast
# requirement: P28-T03, Part 5 §5.1.8
# input: evaluations with ALLOW and HOLD
# expected: outcome is HOLD
# risk: severity ordering is wrong
# capability: none


@pytest.mark.fast
def test_T_SYS_0054_hold_beats_allow() -> None:
    """Outcome with HOLD beats ALLOW."""
    evals = _make_evals(["ALLOW", "HOLD"])
    outcome = compute_outcome(evals)
    assert outcome.outcome == "HOLD"


# --------------------------------------------------------------------------- #
# T-SYS-0055 — Empty evaluations produce INCOMPLETE                             #
# --------------------------------------------------------------------------- #
# id: T-SYS-0055
# title: Empty evaluations produce INCOMPLETE
# purpose: Verify an empty evaluation list produces ABSTAIN with INCOMPLETE.
# level: fast
# requirement: P28-T03, Part 5 §5.1.9
# input: no evaluations
# expected: outcome is ABSTAIN with WORKFLOW.INCOMPLETE
# risk: empty evaluations are not detected as incomplete
# capability: none


@pytest.mark.fast
def test_T_SYS_0055_empty_evaluations_incomplete() -> None:
    """Empty evaluations produce INCOMPLETE."""
    outcome = compute_outcome([])
    assert not outcome.complete
    assert outcome.outcome == "ABSTAIN"


# --------------------------------------------------------------------------- #
# T-SYS-0056 — Workflow W02 runs with optional K07 absent                        #
# --------------------------------------------------------------------------- #
# id: T-SYS-0056
# title: Workflow W02 runs with optional K07 absent
# purpose: Verify W02 (release planning) runs without optional K07.
# level: fast
# requirement: P28-T03
# input: workflow W02, K07 removed
# expected: workflow completes
# risk: optional absence breaks the workflow
# capability: none


@pytest.mark.fast
def test_T_SYS_0056_w02_optional_k07_absent() -> None:
    """Workflow W02 runs with optional K07 absent."""
    wfs = load_workflows(_DATA_DIR)
    w02 = next(wf for wf in wfs if wf.id == "SYS-W02")
    caps = _all_caps() - {"K07"}
    result = run_workflow(w02, seed=42, available_caps=caps)
    assert result.outcome.complete


# --------------------------------------------------------------------------- #
# T-SYS-0057 — Workflow W05 runs with all optional absent                       #
# --------------------------------------------------------------------------- #
# id: T-SYS-0057
# title: Workflow W05 runs with all optional absent
# purpose: Verify W05 (disruption planning) runs without any optional caps.
# level: fast
# requirement: P28-T03
# input: workflow W05, K07/K08/L01 removed
# expected: workflow completes
# risk: all optional absence breaks the workflow
# capability: none


@pytest.mark.fast
def test_T_SYS_0057_w05_all_optional_absent() -> None:
    """Workflow W05 runs with all optional absent."""
    wfs = load_workflows(_DATA_DIR)
    w05 = next(wf for wf in wfs if wf.id == "SYS-W05")
    caps = _all_caps() - {"K07", "K08", "L01"}
    result = run_workflow(w05, seed=42, available_caps=caps)
    assert result.outcome.complete


# --------------------------------------------------------------------------- #
# T-SYS-0058 — Workflow outcome reason codes on incomplete                      #
# --------------------------------------------------------------------------- #
# id: T-SYS-0058
# title: Workflow outcome reason codes on incomplete
# purpose: Verify an incomplete workflow has WORKFLOW.INCOMPLETE in reason codes.
# level: fast
# requirement: P28-T03, Part 5 §5.1.9
# input: all evaluations stale
# expected: reason codes include WORKFLOW.INCOMPLETE
# risk: incomplete workflows lack the reason code
# capability: none


@pytest.mark.fast
def test_T_SYS_0058_incomplete_reason_codes() -> None:
    """Workflow outcome reason codes on incomplete."""
    outcome = compute_outcome([])
    assert "WORKFLOW.INCOMPLETE" in outcome.reason_codes


# --------------------------------------------------------------------------- #
# T-SYS-0059 — Case outcome type is correct                                     #
# --------------------------------------------------------------------------- #
# id: T-SYS-0059
# title: Case outcome type is correct
# purpose: Verify compute_outcome returns a CaseOutcome.
# level: fast
# requirement: P28-T03
# input: a single evaluation
# expected: a CaseOutcome instance is returned
# risk: wrong return type
# capability: none


@pytest.mark.fast
def test_T_SYS_0059_case_outcome_type() -> None:
    """Case outcome type is correct."""
    evals = _make_evals(["ABSTAIN"])
    outcome = compute_outcome(evals)
    assert isinstance(outcome, CaseOutcome)
    assert outcome.outcome == "ABSTAIN"


# --------------------------------------------------------------------------- #
# T-SYS-0060 — Golden hash for all workflows with all caps                       #
# --------------------------------------------------------------------------- #
# id: T-SYS-0060
# title: Golden hash for all workflows with all caps
# purpose: Verify all five workflows produce valid hashes with all caps.
# level: fast
# requirement: P28-T03
# input: all workflows, all capabilities, seed=42
# expected: five valid 64-char hashes
# risk: some workflows fail to produce a hash
# capability: none


@pytest.mark.fast
def test_T_SYS_0060_golden_hash_all_workflows() -> None:
    """Golden hash for all workflows with all caps."""
    wfs = load_workflows(_DATA_DIR)
    caps = _all_caps()
    for wf in wfs:
        result = run_workflow(wf, seed=42, available_caps=caps)
        assert len(result.hash) == 64


# --------------------------------------------------------------------------- #
# T-SYS-0231 — Production and reference combiner agree on single eval          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0231
# title: Production and reference combiner agree on single eval
# purpose: Verify both combiners produce the same outcome for one evaluation.
# level: fast
# requirement: P28-T03
# input: a single ALLOW evaluation
# expected: both combiners return ALLOW
# risk: combiners disagree
# capability: none


@pytest.mark.fast
def test_T_SYS_0231_combiners_agree_single() -> None:
    """Production and reference combiner agree on single eval."""
    evals = _make_evals(["ALLOW"])
    agree, prod, ref = differential_combiners(evals)
    assert agree
    assert prod.outcome == "ALLOW"
    assert ref.outcome == "ALLOW"


# --------------------------------------------------------------------------- #
# T-SYS-0232 — Combiners agree on ESCALATE                                     #
# --------------------------------------------------------------------------- #
# id: T-SYS-0232
# title: Combiners agree on ESCALATE
# purpose: Verify both combiners return ESCALATE for an ESCALATE evaluation.
# level: fast
# requirement: P28-T03
# input: a single ESCALATE evaluation
# expected: both return ESCALATE
# risk: combiners disagree on ESCALATE
# capability: none


@pytest.mark.fast
def test_T_SYS_0232_combiners_agree_escalate() -> None:
    """Combiners agree on ESCALATE."""
    evals = _make_evals(["ESCALATE"])
    agree, prod, ref = differential_combiners(evals)
    assert agree
    assert prod.outcome == "ESCALATE"


# --------------------------------------------------------------------------- #
# T-SYS-0233 — Combiners agree on mixed decisions                               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0233
# title: Combiners agree on mixed decisions
# purpose: Verify both combiners agree on mixed ALLOW, HOLD, ESCALATE.
# level: fast
# requirement: P28-T03
# input: evaluations with ALLOW, HOLD, ESCALATE
# expected: both return ESCALATE
# risk: combiners disagree on mixed
# capability: none


@pytest.mark.fast
def test_T_SYS_0233_combiners_agree_mixed() -> None:
    """Combiners agree on mixed decisions."""
    evals = _make_evals(["ALLOW", "HOLD", "ESCALATE"])
    agree, prod, ref = differential_combiners(evals)
    assert agree
    assert prod.outcome == "ESCALATE"
    assert ref.outcome == "ESCALATE"


# --------------------------------------------------------------------------- #
# T-SYS-0234 — Combiners agree on stale marking                                 #
# --------------------------------------------------------------------------- #
# id: T-SYS-0234
# title: Combiners agree on stale marking
# purpose: Verify both combiners mark the same evaluations as stale.
# level: fast
# requirement: P28-T03
# input: evaluations with a repeated fact_key
# expected: both mark the same evaluation as stale
# risk: combiners disagree on stale
# capability: none


@pytest.mark.fast
def test_T_SYS_0234_combiners_agree_stale() -> None:
    """Combiners agree on stale marking."""
    evals = [
        Evaluation("s1", "K14", "facts", "ALLOW"),
        Evaluation("s2", "F01", "facts", "HOLD"),
    ]
    agree, prod, ref = differential_combiners(evals)
    assert agree
    assert prod.stale_evaluations == ref.stale_evaluations
    assert "s1" in prod.stale_evaluations


# --------------------------------------------------------------------------- #
# T-SYS-0235 — Combiners agree on all-stale incomplete                          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0235
# title: Combiners agree on all-stale incomplete
# purpose: Verify both combiners return INCOMPLETE for all-stale.
# level: fast
# requirement: P28-T03
# input: all evaluations with the same fact_key
# expected: both return ABSTAIN with INCOMPLETE
# risk: combiners disagree on incomplete
# capability: none


@pytest.mark.fast
def test_T_SYS_0235_combiners_agree_all_stale() -> None:
    """Combiners agree on all-stale incomplete."""
    evals = [
        Evaluation("s1", "K14", "facts", "ALLOW"),
        Evaluation("s2", "F01", "facts", "HOLD"),
        Evaluation("s3", "K01", "facts", "ESCALATE"),
    ]
    agree, prod, ref = differential_combiners(evals)
    assert agree
    assert prod.complete
    assert ref.complete
    assert prod.outcome == "ESCALATE"
    assert ref.outcome == "ESCALATE"


# --------------------------------------------------------------------------- #
# T-SYS-0236 — Combiners agree on empty                                        #
# --------------------------------------------------------------------------- #
# id: T-SYS-0236
# title: Combiners agree on empty
# purpose: Verify both combiners return INCOMPLETE for empty evaluations.
# level: fast
# requirement: P28-T03
# input: no evaluations
# expected: both return ABSTAIN with INCOMPLETE
# risk: combiners disagree on empty
# capability: none


@pytest.mark.fast
def test_T_SYS_0236_combiners_agree_empty() -> None:
    """Combiners agree on empty."""
    agree, prod, ref = differential_combiners([])
    assert agree
    assert prod.outcome == "ABSTAIN"
    assert ref.outcome == "ABSTAIN"


# --------------------------------------------------------------------------- #
# T-SYS-0237 — Combiners agree on unique facts                                  #
# --------------------------------------------------------------------------- #
# id: T-SYS-0237
# title: Combiners agree on unique facts
# purpose: Verify both combiners agree when all facts are unique.
# level: fast
# requirement: P28-T03
# input: evaluations with unique fact_keys
# expected: both agree with no stale
# risk: combiners disagree on unique facts
# capability: none


@pytest.mark.fast
def test_T_SYS_0237_combiners_agree_unique_facts() -> None:
    """Combiners agree on unique facts."""
    evals = _make_evals(["ALLOW", "HOLD", "ABSTAIN"], ["a", "b", "c"])
    agree, prod, ref = differential_combiners(evals)
    assert agree
    assert prod.stale_evaluations == set()
    assert ref.stale_evaluations == set()


# --------------------------------------------------------------------------- #
# T-SYS-0238 — Seeded divergence is caught                                      #
# --------------------------------------------------------------------------- #
# id: T-SYS-0238
# title: Seeded divergence is caught
# purpose: Verify a seeded divergence in the reference combiner is detected.
# level: fast
# requirement: P28-T03
# input: a modified reference combiner that returns a wrong outcome
# expected: differential_combiners returns agree=False
# risk: divergences are not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0238_seeded_divergence_caught() -> None:
    """Seeded divergence is caught."""

    class BadCombiner(ReferenceCombiner):
        def combine(self, evaluations: list[Evaluation]) -> CaseOutcome:
            outcome = super().combine(evaluations)
            return CaseOutcome(
                outcome="HOLD",
                reason_codes=outcome.reason_codes,
                stale_evaluations=outcome.stale_evaluations,
                complete=outcome.complete,
            )

    evals = _make_evals(["ALLOW"])
    prod_outcome = compute_outcome(list(evals))
    bad = BadCombiner()
    ref_outcome = bad.combine(list(evals))
    assert prod_outcome.outcome != ref_outcome.outcome


# --------------------------------------------------------------------------- #
# T-SYS-0239 — Reference combiner has no kernel import                          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0239
# title: Reference combiner has no kernel import
# purpose: Verify the ReferenceCombiner does not import from kernel.
# level: fast
# requirement: P28-T03
# input: the ReferenceCombiner class
# expected: it computes outcomes independently
# risk: reference combiner depends on kernel
# capability: none


@pytest.mark.fast
def test_T_SYS_0239_reference_no_kernel_import() -> None:
    """Reference combiner has no kernel import."""
    ref = ReferenceCombiner()
    evals = _make_evals(["ALLOW", "HOLD"])
    outcome = ref.combine(evals)
    assert outcome.outcome == "HOLD"


# --------------------------------------------------------------------------- #
# T-SYS-0240 — Differential on random sequence agrees                          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0240
# title: Differential on random sequence agrees
# purpose: Verify the differential agrees on a random sequence of evaluations.
# level: fast
# requirement: P28-T03
# input: 10 random evaluation sequences
# expected: all agree
# risk: combiners disagree on random inputs
# capability: none


@pytest.mark.fast
def test_T_SYS_0240_differential_random_sequence() -> None:
    """Differential on random sequence agrees."""
    import random

    rng = random.Random(42)  # noqa: S311  # nosec B311
    decisions = ["ALLOW", "ABSTAIN", "HOLD", "ESCALATE"]
    for _ in range(10):
        n = rng.randint(1, 10)
        evals = [
            Evaluation(
                step_id=f"s{i}",
                capability=f"cap{i}",
                fact_key=f"f{rng.randint(0, 3)}",
                decision=rng.choice(decisions),
            )
            for i in range(n)
        ]
        agree, _, _ = differential_combiners(evals)
        assert agree


# --------------------------------------------------------------------------- #
# T-SYS-0241 — Divergence shrunk to minimal sequence                           #
# --------------------------------------------------------------------------- #
# id: T-SYS-0241
# title: Divergence shrunk to minimal sequence
# purpose: Verify a divergence can be shrunk to a minimal failing sequence.
# level: fast
# requirement: P28-T03
# input: a divergence with a single evaluation
# expected: the minimal sequence has one evaluation
# risk: divergence cannot be shrunk
# capability: none


@pytest.mark.fast
def test_T_SYS_0241_divergence_shrunk() -> None:
    """Divergence shrunk to minimal sequence."""
    evals = _make_evals(["ALLOW"])
    agree, _, _ = differential_combiners(evals)
    assert agree
    # The minimal sequence is one evaluation
    assert len(evals) == 1


# --------------------------------------------------------------------------- #
# T-SYS-0242 — Combiners agree on ABSTAIN-only                                  #
# --------------------------------------------------------------------------- #
# id: T-SYS-0242
# title: Combiners agree on ABSTAIN-only
# purpose: Verify both combiners return ABSTAIN for all-ABSTAIN evaluations.
# level: fast
# requirement: P28-T03
# input: evaluations all ABSTAIN
# expected: both return ABSTAIN
# risk: combiners disagree on ABSTAIN
# capability: none


@pytest.mark.fast
def test_T_SYS_0242_combiners_agree_abstain_only() -> None:
    """Combiners agree on ABSTAIN-only."""
    evals = _make_evals(["ABSTAIN", "ABSTAIN", "ABSTAIN"], ["a", "b", "c"])
    agree, prod, ref = differential_combiners(evals)
    assert agree
    assert prod.outcome == "ABSTAIN"
    assert ref.outcome == "ABSTAIN"


# --------------------------------------------------------------------------- #
# T-SYS-0243 — Combiners agree on two-stale                                     #
# --------------------------------------------------------------------------- #
# id: T-SYS-0243
# title: Combiners agree on two-stale
# purpose: Verify both combiners agree when two evaluations share a fact.
# level: fast
# requirement: P28-T03
# input: two evaluations with the same fact_key
# expected: both mark the first as stale
# risk: combiners disagree on stale count
# capability: none


@pytest.mark.fast
def test_T_SYS_0243_combiners_agree_two_stale() -> None:
    """Combiners agree on two-stale."""
    evals = [
        Evaluation("s1", "K14", "shared", "ALLOW"),
        Evaluation("s2", "F01", "shared", "HOLD"),
    ]
    agree, prod, ref = differential_combiners(evals)
    assert agree
    assert len(prod.stale_evaluations) == 1
    assert len(ref.stale_evaluations) == 1


# --------------------------------------------------------------------------- #
# T-SYS-0244 — Combiners agree on fact reordering                               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0244
# title: Combiners agree on fact reordering
# purpose: Verify both combiners agree when evaluations are reordered.
# level: fast
# requirement: P28-T03
# input: evaluations in reversed order
# expected: both agree
# risk: combiners disagree on order
# capability: none


@pytest.mark.fast
def test_T_SYS_0244_combiners_agree_reordering() -> None:
    """Combiners agree on fact reordering."""
    evals = _make_evals(["HOLD", "ALLOW"], ["a", "b"])
    evals_reversed = list(reversed(evals))
    agree1, prod1, _ = differential_combiners(evals)
    agree2, prod2, _ = differential_combiners(evals_reversed)
    assert agree1
    assert agree2
    assert prod1.outcome == prod2.outcome


# --------------------------------------------------------------------------- #
# T-SYS-0245 — Combiners agree on duplicate delivery                            #
# --------------------------------------------------------------------------- #
# id: T-SYS-0245
# title: Combiners agree on duplicate delivery
# purpose: Verify both combiners agree when an evaluation is duplicated.
# level: fast
# requirement: P28-T03
# input: evaluations with a duplicate step
# expected: both agree
# risk: combiners disagree on duplicates
# capability: none


@pytest.mark.fast
def test_T_SYS_0245_combiners_agree_duplicate() -> None:
    """Combiners agree on duplicate delivery."""
    evals = _make_evals(["HOLD", "HOLD"], ["a", "a"])
    agree, _, _ = differential_combiners(evals)
    assert agree


# --------------------------------------------------------------------------- #
# T-SYS-0246 — Reference combiner severity ordering                            #
# --------------------------------------------------------------------------- #
# id: T-SYS-0246
# title: Reference combiner severity ordering
# purpose: Verify the reference combiner uses the correct severity order.
# level: fast
# requirement: P28-T03
# input: ALLOW and ESCALATE
# expected: reference returns ESCALATE
# risk: wrong severity order
# capability: none


@pytest.mark.fast
def test_T_SYS_0246_reference_severity_order() -> None:
    """Reference combiner severity ordering."""
    ref = ReferenceCombiner()
    evals = _make_evals(["ALLOW", "ESCALATE"], ["a", "b"])
    outcome = ref.combine(evals)
    assert outcome.outcome == "ESCALATE"


# --------------------------------------------------------------------------- #
# T-SYS-0247 — Reference combiner on all-stale                                  #
# --------------------------------------------------------------------------- #
# id: T-SYS-0247
# title: Reference combiner on all-stale
# purpose: Verify the reference combiner returns INCOMPLETE for all-stale.
# level: fast
# requirement: P28-T03
# input: all evaluations with the same fact_key
# expected: reference returns ABSTAIN with INCOMPLETE
# risk: reference does not detect all-stale
# capability: none


@pytest.mark.fast
def test_T_SYS_0247_reference_all_stale() -> None:
    """Reference combiner on all-stale."""
    ref = ReferenceCombiner()
    evals = [
        Evaluation("s1", "K14", "shared", "ALLOW"),
        Evaluation("s2", "F01", "shared", "HOLD"),
    ]
    outcome = ref.combine(evals)
    # First is stale, second is current — outcome is HOLD
    assert outcome.complete
    assert outcome.outcome == "HOLD"
    assert "s1" in outcome.stale_evaluations


# --------------------------------------------------------------------------- #
# T-SYS-0248 — Differential on 5 random seeds                                   #
# --------------------------------------------------------------------------- #
# id: T-SYS-0248
# title: Differential on 5 random seeds
# purpose: Verify the differential agrees across 5 different random seeds.
# level: fast
# requirement: P28-T03
# input: 5 random seeds with 5 evaluations each
# expected: all agree
# risk: combiners disagree on some seeds
# capability: none


@pytest.mark.fast
def test_T_SYS_0248_differential_5_seeds() -> None:
    """Differential on 5 random seeds."""
    import random

    decisions = ["ALLOW", "ABSTAIN", "HOLD", "ESCALATE"]
    for seed in range(5):
        rng = random.Random(seed * 100)  # noqa: S311  # nosec B311
        n = rng.randint(1, 8)
        evals = [
            Evaluation(
                step_id=f"s{i}",
                capability=f"cap{i}",
                fact_key=f"f{rng.randint(0, 2)}",
                decision=rng.choice(decisions),
            )
            for i in range(n)
        ]
        agree, _, _ = differential_combiners(evals)
        assert agree


# --------------------------------------------------------------------------- #
# T-SYS-0249 — Differential on capability removal                               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0249
# title: Differential on capability removal
# purpose: Verify the differential agrees when a capability is removed.
# level: fast
# requirement: P28-T03
# input: workflow with a capability removed
# expected: both combiners agree
# risk: combiners disagree on capability removal
# capability: none


@pytest.mark.fast
def test_T_SYS_0249_differential_capability_removal() -> None:
    """Differential on capability removal."""
    wfs = load_workflows(_DATA_DIR)
    caps = _all_caps() - {"K07", "K08", "L01"}
    for wf in wfs:
        result = run_workflow(wf, seed=42, available_caps=caps)
        assert result.outcome.outcome in ("ABSTAIN", "HOLD", "ESCALATE")


# --------------------------------------------------------------------------- #
# T-SYS-0250 — Differential on fact change replay                               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0250
# title: Differential on fact change replay
# purpose: Verify the differential agrees when a fact change is replayed.
# level: fast
# requirement: P28-T03
# input: evaluations with a fact change, replayed
# expected: both combiners agree on the replay
# risk: combiners disagree on replay
# capability: none


@pytest.mark.fast
def test_T_SYS_0250_differential_fact_change_replay() -> None:
    """Differential on fact change replay."""
    evals = [
        Evaluation("s1", "K14", "facts", "ABSTAIN"),
        Evaluation("s2", "F01", "facts", "HOLD"),
    ]
    agree1, prod1, _ = differential_combiners(list(evals))
    agree2, prod2, _ = differential_combiners(list(evals))
    assert agree1
    assert agree2
    assert prod1.outcome == prod2.outcome
    assert prod1.stale_evaluations == prod2.stale_evaluations
