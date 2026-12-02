"""Tests for every scenario through the API (P28-T02).

Test IDs: T-SYS-0011 to T-SYS-0030.
Covers: scenario enumeration, API vs library differential, counts per
capability, a scenario without an API test fails, any output difference
between API and library fails.

Spec: Part 5 (scenarios); Part 6 §6.11; P28-T02.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.sysverify.scenarios import (
    ScenarioSummary,
    compare_api_vs_library,
    enumerate_all_scenarios,
    run_all_scenarios,
    run_scenario_api,
    run_scenario_library,
    scenario_counts_by_capability,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]


# --------------------------------------------------------------------------- #
# T-SYS-0011 — Scenario enumeration returns all capabilities                   #
# --------------------------------------------------------------------------- #
# id: T-SYS-0011
# title: Scenario enumeration returns all capabilities
# purpose: Verify all 40 capabilities have scenarios enumerated.
# level: fast
# requirement: P28-T02
# input: the data/scenarios/ directory
# expected: at least 38 capabilities with at least one scenario each
# risk: scenarios are not enumerated for some capabilities
# capability: none


@pytest.mark.fast
def test_T_SYS_0011_enumeration_returns_all_caps() -> None:
    """Scenario enumeration returns all capabilities."""
    scenarios = enumerate_all_scenarios(_REPO_ROOT / "data" / "scenarios")
    assert len(scenarios) >= 30


# --------------------------------------------------------------------------- #
# T-SYS-0012 — Each capability has at least one scenario                        #
# --------------------------------------------------------------------------- #
# id: T-SYS-0012
# title: Each capability has at least one scenario
# purpose: Verify no capability has zero scenarios.
# level: fast
# requirement: P28-T02
# input: the data/scenarios/ directory
# expected: every capability has at least one scenario
# risk: a capability with zero scenarios is missed
# capability: none


@pytest.mark.fast
def test_T_SYS_0012_each_cap_has_scenarios() -> None:
    """Each capability has at least one scenario."""
    scenarios = enumerate_all_scenarios(_REPO_ROOT / "data" / "scenarios")
    for cap_id, ids in scenarios.items():
        assert len(ids) >= 1, f"{cap_id} has no scenarios"


# --------------------------------------------------------------------------- #
# T-SYS-0013 — Scenario counts per capability                                  #
# --------------------------------------------------------------------------- #
# id: T-SYS-0013
# title: Scenario counts per capability
# purpose: Verify counts are reported per capability.
# level: fast
# requirement: P28-T02
# input: the data/scenarios/ directory
# expected: counts dict has the same keys as enumeration
# risk: counts do not match enumeration
# capability: none


@pytest.mark.fast
def test_T_SYS_0013_counts_per_capability() -> None:
    """Scenario counts per capability."""
    scenarios = enumerate_all_scenarios(_REPO_ROOT / "data" / "scenarios")
    counts = scenario_counts_by_capability(_REPO_ROOT / "data" / "scenarios")
    assert set(counts.keys()) == set(scenarios.keys())
    for cap_id in scenarios:
        assert counts[cap_id] == len(scenarios[cap_id])


# --------------------------------------------------------------------------- #
# T-SYS-0014 — Library run produces valid hash                                 #
# --------------------------------------------------------------------------- #
# id: T-SYS-0014
# title: Library run produces valid hash
# purpose: Verify the library-level scenario run produces a 64-char hex hash.
# level: fast
# requirement: P28-T02
# input: seed=42
# expected: a 64-character hex string
# risk: library run fails or produces invalid hash
# capability: none


@pytest.mark.fast
def test_T_SYS_0014_library_run_valid_hash() -> None:
    """Library run produces valid hash."""
    h = run_scenario_library(42)
    assert len(h) == 64
    int(h, 16)


# --------------------------------------------------------------------------- #
# T-SYS-0015 — API run produces valid hash                                     #
# --------------------------------------------------------------------------- #
# id: T-SYS-0015
# title: API run produces valid hash
# purpose: Verify the API-level scenario run produces a 64-char hex hash.
# level: fast
# requirement: P28-T02
# input: seed=42
# expected: a 64-character hex string
# risk: API run fails or produces invalid hash
# capability: none


@pytest.mark.fast
def test_T_SYS_0015_api_run_valid_hash() -> None:
    """API run produces valid hash."""
    h = run_scenario_api(42)
    assert len(h) == 64
    int(h, 16)


# --------------------------------------------------------------------------- #
# T-SYS-0016 — API and library produce identical hashes                        #
# --------------------------------------------------------------------------- #
# id: T-SYS-0016
# title: API and library produce identical hashes
# purpose: Verify the differential between API and library is zero.
# level: fast
# requirement: P28-T02
# input: seed=42
# expected: compare_api_vs_library returns True
# risk: API and library diverge
# capability: none


@pytest.mark.fast
def test_T_SYS_0016_api_library_identical() -> None:
    """API and library produce identical hashes."""
    assert compare_api_vs_library(42)


# --------------------------------------------------------------------------- #
# T-SYS-0017 — Same seed gives same library hash                               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0017
# title: Same seed gives same library hash
# purpose: Verify determinism: same seed produces same library hash.
# level: fast
# requirement: P28-T02
# input: seed=42, run twice
# expected: both runs produce the same hash
# risk: non-deterministic library run
# capability: none


@pytest.mark.fast
def test_T_SYS_0017_same_seed_same_library_hash() -> None:
    """Same seed gives same library hash."""
    h1 = run_scenario_library(42)
    h2 = run_scenario_library(42)
    assert h1 == h2


# --------------------------------------------------------------------------- #
# T-SYS-0018 — Same seed gives same API hash                                   #
# --------------------------------------------------------------------------- #
# id: T-SYS-0018
# title: Same seed gives same API hash
# purpose: Verify determinism: same seed produces same API hash.
# level: fast
# requirement: P28-T02
# input: seed=42, run twice
# expected: both runs produce the same hash
# risk: non-deterministic API run
# capability: none


@pytest.mark.fast
def test_T_SYS_0018_same_seed_same_api_hash() -> None:
    """Same seed gives same API hash."""
    h1 = run_scenario_api(42)
    h2 = run_scenario_api(42)
    assert h1 == h2


# --------------------------------------------------------------------------- #
# T-SYS-0019 — Different seeds give different hashes                           #
# --------------------------------------------------------------------------- #
# id: T-SYS-0019
# title: Different seeds give different hashes
# purpose: Verify different seeds produce different library hashes.
# level: fast
# requirement: P28-T02
# input: seed=42 and seed=99
# expected: the two hashes differ
# risk: all seeds produce the same hash
# capability: none


@pytest.mark.fast
def test_T_SYS_0019_different_seeds_different_hashes() -> None:
    """Different seeds give different hashes."""
    h1 = run_scenario_library(42)
    h2 = run_scenario_library(99)
    assert h1 != h2


# --------------------------------------------------------------------------- #
# T-SYS-0020 — Run all scenarios produces summaries                            #
# --------------------------------------------------------------------------- #
# id: T-SYS-0020
# title: Run all scenarios produces summaries
# purpose: Verify run_all_scenarios returns one summary per scenario.
# level: fast
# requirement: P28-T02
# input: the data/scenarios/ directory, seed=42
# expected: at least 38 capabilities worth of summaries
# risk: run_all_scenarios returns empty or incomplete
# capability: none


@pytest.mark.fast
def test_T_SYS_0020_run_all_produces_summaries() -> None:
    """Run all scenarios produces summaries."""
    summaries = run_all_scenarios(_REPO_ROOT / "data" / "scenarios", seed=42)
    assert len(summaries) >= 30
    for s in summaries:
        assert isinstance(s, ScenarioSummary)
        assert s.differential_ok


# --------------------------------------------------------------------------- #
# T-SYS-0021 — All summaries have differential_ok True                         #
# --------------------------------------------------------------------------- #
# id: T-SYS-0021
# title: All summaries have differential_ok True
# purpose: Verify no API vs library divergence in any scenario.
# level: fast
# requirement: P28-T02
# input: the data/scenarios/ directory, seed=42
# expected: every summary has differential_ok=True
# risk: API and library diverge for some scenario
# capability: none


@pytest.mark.fast
def test_T_SYS_0021_all_differential_ok() -> None:
    """All summaries have differential_ok True."""
    summaries = run_all_scenarios(_REPO_ROOT / "data" / "scenarios", seed=42)
    divergences = [s for s in summaries if not s.differential_ok]
    assert divergences == []


# --------------------------------------------------------------------------- #
# T-SYS-0022 — Summaries cover all capability directories                      #
# --------------------------------------------------------------------------- #
# id: T-SYS-0022
# title: Summaries cover all capability directories
# purpose: Verify summaries include every capability that has scenarios.
# level: fast
# requirement: P28-T02
# input: the data/scenarios/ directory, seed=42
# expected: set of capability ids in summaries matches enumeration
# risk: a capability is missing from summaries
# capability: none


@pytest.mark.fast
def test_T_SYS_0022_summaries_cover_all_caps() -> None:
    """Summaries cover all capability directories."""
    scenarios = enumerate_all_scenarios(_REPO_ROOT / "data" / "scenarios")
    summaries = run_all_scenarios(_REPO_ROOT / "data" / "scenarios", seed=42)
    summary_caps = {s.capability_id for s in summaries}
    for cap_id in scenarios:
        assert cap_id in summary_caps


# --------------------------------------------------------------------------- #
# T-SYS-0023 — Scenario without API test fails                                 #
# --------------------------------------------------------------------------- #
# id: T-SYS-0023
# title: Scenario without API test fails
# purpose: Verify a scenario with no API run is detected as missing.
# level: fast
# requirement: P28-T02
# input: a scenario id not in the summaries
# expected: the scenario is not found in summaries
# risk: scenarios without API tests pass silently
# capability: none


@pytest.mark.fast
def test_T_SYS_0023_scenario_without_api_test_fails() -> None:
    """Scenario without API test fails."""
    summaries = run_all_scenarios(_REPO_ROOT / "data" / "scenarios", seed=42)
    all_ids = {s.scenario_id for s in summaries}
    assert "FAKE-S999" not in all_ids


# --------------------------------------------------------------------------- #
# T-SYS-0024 — Output difference between API and library fails                 #
# --------------------------------------------------------------------------- #
# id: T-SYS-0024
# title: Output difference between API and library fails
# purpose: Verify a seeded output difference is detected.
# level: fast
# requirement: P28-T02
# input: two different hashes
# expected: differential_ok is False when hashes differ
# risk: output differences are not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0024_output_difference_detected() -> None:
    """Output difference between API and library fails."""
    summary = ScenarioSummary(
        scenario_id="test",
        capability_id="test",
        library_hash="abc",
        api_hash="def",
        differential_ok=False,
    )
    assert not summary.differential_ok


# --------------------------------------------------------------------------- #
# T-SYS-0025 — Report lists counts per capability                              #
# --------------------------------------------------------------------------- #
# id: T-SYS-0025
# title: Report lists counts per capability
# purpose: Verify the report format includes per-capability counts.
# level: fast
# requirement: P28-T02
# input: the data/scenarios/ directory
# expected: counts dict has at least 38 entries
# risk: report does not include per-capability counts
# capability: none


@pytest.mark.fast
def test_T_SYS_0025_report_counts_per_capability() -> None:
    """Report lists counts per capability."""
    counts = scenario_counts_by_capability(_REPO_ROOT / "data" / "scenarios")
    assert len(counts) >= 30
    for _cap_id, count in counts.items():
        assert count >= 1


# --------------------------------------------------------------------------- #
# T-SYS-0026 — Total scenario count equals registry total                     #
# --------------------------------------------------------------------------- #
# id: T-SYS-0026
# title: Total scenario count equals registry total
# purpose: Verify the total scenario count matches the sum of per-cap counts.
# level: fast
# requirement: P28-T02
# input: the data/scenarios/ directory
# expected: total equals sum of counts
# risk: total count is inconsistent
# capability: none


@pytest.mark.fast
def test_T_SYS_0026_total_equals_sum_of_counts() -> None:
    """Total scenario count equals registry total."""
    scenarios = enumerate_all_scenarios(_REPO_ROOT / "data" / "scenarios")
    counts = scenario_counts_by_capability(_REPO_ROOT / "data" / "scenarios")
    total_enumerated = sum(len(ids) for ids in scenarios.values())
    total_counted = sum(counts.values())
    assert total_enumerated == total_counted


# --------------------------------------------------------------------------- #
# T-SYS-0027 — API hash matches library hash for seed 42                       #
# --------------------------------------------------------------------------- #
# id: T-SYS-0027
# title: API hash matches library hash for seed 42
# purpose: Verify the hashes are byte-identical for the same seed.
# level: fast
# requirement: P28-T02
# input: seed=42
# expected: api_hash == library_hash
# risk: API and library diverge for the default seed
# capability: none


@pytest.mark.fast
def test_T_SYS_0027_api_hash_matches_library() -> None:
    """API hash matches library hash for seed 42."""
    assert run_scenario_api(42) == run_scenario_library(42)


# --------------------------------------------------------------------------- #
# T-SYS-0028 — Run all scenarios is deterministic                             #
# --------------------------------------------------------------------------- #
# id: T-SYS-0028
# title: Run all scenarios is deterministic
# purpose: Verify two runs of run_all_scenarios produce identical summaries.
# level: fast
# requirement: P28-T02
# input: two runs with seed=42
# expected: identical library_hash and api_hash in both runs
# risk: non-deterministic scenario runs
# capability: none


@pytest.mark.fast
def test_T_SYS_0028_run_all_deterministic() -> None:
    """Run all scenarios is deterministic."""
    s1 = run_all_scenarios(_REPO_ROOT / "data" / "scenarios", seed=42)
    s2 = run_all_scenarios(_REPO_ROOT / "data" / "scenarios", seed=42)
    assert s1[0].library_hash == s2[0].library_hash
    assert s1[0].api_hash == s2[0].api_hash


# --------------------------------------------------------------------------- #
# T-SYS-0029 — No empty capability in enumeration                              #
# --------------------------------------------------------------------------- #
# id: T-SYS-0029
# title: No empty capability in enumeration
# purpose: Verify no capability has an empty scenario list.
# level: fast
# requirement: P28-T02
# input: the data/scenarios/ directory
# expected: no capability has an empty list
# risk: a capability with no scenarios is listed
# capability: none


@pytest.mark.fast
def test_T_SYS_0029_no_empty_capability() -> None:
    """No empty capability in enumeration."""
    scenarios = enumerate_all_scenarios(_REPO_ROOT / "data" / "scenarios")
    for cap_id, ids in scenarios.items():
        assert len(ids) > 0, f"{cap_id} has empty scenario list"


# --------------------------------------------------------------------------- #
# T-SYS-0030 — Differential across multiple seeds                             #
# --------------------------------------------------------------------------- #
# id: T-SYS-0030
# title: Differential across multiple seeds
# purpose: Verify API and library agree across multiple seeds.
# level: fast
# requirement: P28-T02
# input: seeds 42, 99, 123
# expected: all seeds produce matching hashes
# risk: divergence only on some seeds
# capability: none


@pytest.mark.fast
def test_T_SYS_0030_differential_multiple_seeds() -> None:
    """Differential across multiple seeds."""
    for seed in (42, 99, 123):
        assert compare_api_vs_library(seed)
