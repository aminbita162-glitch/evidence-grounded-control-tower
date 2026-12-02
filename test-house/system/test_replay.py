"""Tests for whole-ledger replay and verification (P28-T04).

Test IDs: T-SYS-0061 to T-SYS-0090.
Covers: zero replay mismatches, three verifiers agree on every bundle,
every tamper is detected with the first broken record named, replay is
read-only.

Spec: Part 3 §3.5; Part 5; Part 6 §6.11; P28-T04.
"""

from __future__ import annotations

import pytest

from kernel.skeleton import run_skeleton
from tools.sysverify.replay_sweep import (
    ReplayResult,
    TamperResult,
    check_read_only,
    detect_tamper,
    replay_all_cases,
    replay_case,
    three_verifiers_agree,
    verify_all_bundles,
)

_SEEDS = [42, 99, 123, 7, 55]


# --------------------------------------------------------------------------- #
# T-SYS-0061 — Replay case produces a result                                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0061
# title: Replay case produces a result
# purpose: Verify replaying a case returns a ReplayResult.
# level: fast
# requirement: P28-T04
# input: seed=42
# expected: a ReplayResult is returned
# risk: replay fails to produce a result
# capability: none


@pytest.mark.fast
def test_T_SYS_0061_replay_produces_result() -> None:
    """Replay case produces a result."""
    result = replay_case(42)
    assert isinstance(result, ReplayResult)


# --------------------------------------------------------------------------- #
# T-SYS-0062 — Replay is ok for seed 42                                         #
# --------------------------------------------------------------------------- #
# id: T-SYS-0062
# title: Replay is ok for seed 42
# purpose: Verify the replay flag is True for a valid seed.
# level: fast
# requirement: P28-T04
# input: seed=42
# expected: replay_ok is True
# risk: replay produces a mismatch
# capability: none


@pytest.mark.fast
def test_T_SYS_0062_replay_ok() -> None:
    """Replay is ok for seed 42."""
    result = replay_case(42)
    assert result.replay_ok


# --------------------------------------------------------------------------- #
# T-SYS-0063 — Zero replay mismatches across all seeds                          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0063
# title: Zero replay mismatches across all seeds
# purpose: Verify no replay mismatches across multiple seeds.
# level: fast
# requirement: P28-T04
# input: five seeds
# expected: all replays have replay_ok=True
# risk: replay mismatches on some seeds
# capability: none


@pytest.mark.fast
def test_T_SYS_0063_zero_replay_mismatches() -> None:
    """Zero replay mismatches across all seeds."""
    results = replay_all_cases(_SEEDS)
    mismatches = [r for r in results if not r.replay_ok]
    assert mismatches == []


# --------------------------------------------------------------------------- #
# T-SYS-0064 — Bundle verification passes for all seeds                         #
# --------------------------------------------------------------------------- #
# id: T-SYS-0064
# title: Bundle verification passes for all seeds
# purpose: Verify the bundle verifies for every replayed case.
# level: fast
# requirement: P28-T04
# input: five seeds
# expected: all bundles verify
# risk: bundle verification fails
# capability: none


@pytest.mark.fast
def test_T_SYS_0064_bundle_verification_passes() -> None:
    """Bundle verification passes for all seeds."""
    results = replay_all_cases(_SEEDS)
    for r in results:
        assert r.bundle_ok


# --------------------------------------------------------------------------- #
# T-SYS-0065 — Structural verification passes for all seeds                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0065
# title: Structural verification passes for all seeds
# purpose: Verify structural verification passes for every replayed case.
# level: fast
# requirement: P28-T04
# input: five seeds
# expected: all structural verifications pass
# risk: structural verification fails
# capability: none


@pytest.mark.fast
def test_T_SYS_0065_structural_verification_passes() -> None:
    """Structural verification passes for all seeds."""
    results = replay_all_cases(_SEEDS)
    for r in results:
        assert r.structural_ok


# --------------------------------------------------------------------------- #
# T-SYS-0066 — Record count is positive                                         #
# --------------------------------------------------------------------------- #
# id: T-SYS-0066
# title: Record count is positive
# purpose: Verify each replayed case has at least one record.
# level: fast
# requirement: P28-T04
# input: five seeds
# expected: record_count >= 1 for all
# risk: empty ledger
# capability: none


@pytest.mark.fast
def test_T_SYS_0066_record_count_positive() -> None:
    """Record count is positive."""
    results = replay_all_cases(_SEEDS)
    for r in results:
        assert r.record_count >= 1


# --------------------------------------------------------------------------- #
# T-SYS-0067 — Three verifiers agree on seed 42                                 #
# --------------------------------------------------------------------------- #
# id: T-SYS-0067
# title: Three verifiers agree on seed 42
# purpose: Verify all three verifiers agree on the bundle for seed 42.
# level: fast
# requirement: P28-T04
# input: seed=42
# expected: bundle_ok, structural_ok, replay_ok all True
# risk: verifiers disagree
# capability: none


@pytest.mark.fast
def test_T_SYS_0067_three_verifiers_agree_42() -> None:
    """Three verifiers agree on seed 42."""
    b, s, r = three_verifiers_agree(42)
    assert b and s and r


# --------------------------------------------------------------------------- #
# T-SYS-0068 — Three verifiers agree across all seeds                          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0068
# title: Three verifiers agree across all seeds
# purpose: Verify all three verifiers agree across multiple seeds.
# level: fast
# requirement: P28-T04
# input: five seeds
# expected: all verifiers agree on all seeds
# risk: verifiers disagree on some seeds
# capability: none


@pytest.mark.fast
def test_T_SYS_0068_three_verifiers_agree_all() -> None:
    """Three verifiers agree across all seeds."""
    for seed in _SEEDS:
        b, s, r = three_verifiers_agree(seed)
        assert b and s and r


# --------------------------------------------------------------------------- #
# T-SYS-0069 — Verify all bundles returns results                               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0069
# title: Verify all bundles returns results
# purpose: Verify verify_all_bundles returns a result per seed.
# level: fast
# requirement: P28-T04
# input: five seeds
# expected: five tuples returned
# risk: verify_all_bundles returns empty
# capability: none


@pytest.mark.fast
def test_T_SYS_0069_verify_all_bundles_returns() -> None:
    """Verify all bundles returns results."""
    results = verify_all_bundles(_SEEDS)
    assert len(results) == len(_SEEDS)
    for _seed, b, s, r in results:
        assert b and s and r


# --------------------------------------------------------------------------- #
# T-SYS-0070 — Decision is ABSTAIN on SYNTHETIC data                             #
# --------------------------------------------------------------------------- #
# id: T-SYS-0070
# title: Decision is ABSTAIN on SYNTHETIC data
# purpose: Verify the decision is ABSTAIN on SYNTHETIC data.
# level: fast
# requirement: P28-T04
# input: seed=42
# expected: decision is ABSTAIN
# risk: unexpected decision on SYNTHETIC data
# capability: none


@pytest.mark.fast
def test_T_SYS_0070_decision_abstain() -> None:
    """Decision is ABSTAIN on SYNTHETIC data."""
    result = replay_case(42)
    assert result.decision == "ABSTAIN"


# --------------------------------------------------------------------------- #
# T-SYS-0071 — Tamper on record_hash is detected                                #
# --------------------------------------------------------------------------- #
# id: T-SYS-0071
# title: Tamper on record_hash is detected
# purpose: Verify tampering record_hash is detected by the verifier.
# level: fast
# requirement: P28-T04
# input: tampered record_hash field
# expected: detected is True
# risk: tamper is not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0071_tamper_record_hash_detected() -> None:
    """Tamper on record_hash is detected."""
    r = run_skeleton(42)
    result = detect_tamper(r.records, "record_hash")
    assert result.detected
    assert result.first_broken_record is not None


# --------------------------------------------------------------------------- #
# T-SYS-0072 — Tamper on prev_hash is detected                                  #
# --------------------------------------------------------------------------- #
# id: T-SYS-0072
# title: Tamper on prev_hash is detected
# purpose: Verify tampering prev_hash is detected by the verifier.
# level: fast
# requirement: P28-T04
# input: tampered prev_hash field
# expected: detected is True
# risk: tamper is not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0072_tamper_prev_hash_detected() -> None:
    """Tamper on prev_hash is detected."""
    r = run_skeleton(42)
    result = detect_tamper(r.records, "prev_hash")
    assert result.detected


# --------------------------------------------------------------------------- #
# T-SYS-0073 — Tamper on payload_hash is detected                               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0073
# title: Tamper on payload_hash is detected
# purpose: Verify tampering payload_hash is detected by the verifier.
# level: fast
# requirement: P28-T04
# input: tampered payload_hash field
# expected: detected is True
# risk: tamper is not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0073_tamper_payload_hash_detected() -> None:
    """Tamper on payload_hash is detected."""
    r = run_skeleton(42)
    result = detect_tamper(r.records, "payload_hash")
    assert result.detected


# --------------------------------------------------------------------------- #
# T-SYS-0074 — Tamper result names first broken record                          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0074
# title: Tamper result names first broken record
# purpose: Verify the tamper result names the first broken record's seq.
# level: fast
# requirement: P28-T04
# input: tampered record_hash
# expected: first_broken_record is set
# risk: first broken record is not named
# capability: none


@pytest.mark.fast
def test_T_SYS_0074_tamper_names_broken_record() -> None:
    """Tamper result names first broken record."""
    r = run_skeleton(42)
    result = detect_tamper(r.records, "record_hash")
    assert result.first_broken_record is not None
    assert result.first_broken_record == r.records[0].seq


# --------------------------------------------------------------------------- #
# T-SYS-0075 — Tamper on all hash fields detected                                #
# --------------------------------------------------------------------------- #
# id: T-SYS-0075
# title: Tamper on all hash fields detected
# purpose: Verify tampering each hash field is detected.
# level: fast
# requirement: P28-T04
# input: tampered record_hash, prev_hash, payload_hash
# expected: all detected
# risk: some tampers are not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0075_tamper_all_fields_detected() -> None:
    """Tamper on all hash fields detected."""
    r = run_skeleton(42)
    for field in ("record_hash", "prev_hash", "payload_hash"):
        result = detect_tamper(r.records, field)
        assert result.detected, f"{field} tamper not detected"


# --------------------------------------------------------------------------- #
# T-SYS-0076 — Tamper on empty records returns detected                          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0076
# title: Tamper on empty records returns detected
# purpose: Verify tampering an empty record list returns detected=True.
# level: fast
# requirement: P28-T04
# input: empty records list
# expected: detected is True (nothing to verify)
# risk: empty records edge case
# capability: none


@pytest.mark.fast
def test_T_SYS_0076_tamper_empty_records() -> None:
    """Tamper on empty records returns detected."""
    result = detect_tamper([], "record_hash")
    assert result.detected


# --------------------------------------------------------------------------- #
# T-SYS-0077 — Tamper returns a TamperResult                                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0077
# title: Tamper returns a TamperResult
# purpose: Verify detect_tamper returns a TamperResult instance.
# level: fast
# requirement: P28-T04
# input: seed=42 records
# expected: a TamperResult is returned
# risk: wrong return type
# capability: none


@pytest.mark.fast
def test_T_SYS_0077_tamper_returns_result() -> None:
    """Tamper returns a TamperResult."""
    r = run_skeleton(42)
    result = detect_tamper(r.records, "record_hash")
    assert isinstance(result, TamperResult)


# --------------------------------------------------------------------------- #
# T-SYS-0078 — Check read-only returns True                                     #
# --------------------------------------------------------------------------- #
# id: T-SYS-0078
# title: Check read-only returns True
# purpose: Verify replay is read-only (hashes equal before and after).
# level: fast
# requirement: P28-T04
# input: seed=42
# expected: check_read_only returns True
# risk: replay modifies the store
# capability: none


@pytest.mark.fast
def test_T_SYS_0078_read_only_true() -> None:
    """Check read-only returns True."""
    assert check_read_only(42)


# --------------------------------------------------------------------------- #
# T-SYS-0079 — Read-only across all seeds                                      #
# --------------------------------------------------------------------------- #
# id: T-SYS-0079
# title: Read-only across all seeds
# purpose: Verify replay is read-only across all seeds.
# level: fast
# requirement: P28-T04
# input: five seeds
# expected: all return True
# risk: replay modifies the store on some seeds
# capability: none


@pytest.mark.fast
def test_T_SYS_0079_read_only_all_seeds() -> None:
    """Read-only across all seeds."""
    for seed in _SEEDS:
        assert check_read_only(seed)


# --------------------------------------------------------------------------- #
# T-SYS-0080 — Replay all cases returns results                                 #
# --------------------------------------------------------------------------- #
# id: T-SYS-0080
# title: Replay all cases returns results
# purpose: Verify replay_all_cases returns one result per seed.
# level: fast
# requirement: P28-T04
# input: five seeds
# expected: five results
# risk: replay_all_cases returns empty or wrong count
# capability: none


@pytest.mark.fast
def test_T_SYS_0080_replay_all_returns_results() -> None:
    """Replay all cases returns results."""
    results = replay_all_cases(_SEEDS)
    assert len(results) == len(_SEEDS)
    for r in results:
        assert isinstance(r, ReplayResult)


# --------------------------------------------------------------------------- #
# T-SYS-0081 — Bundle ok across all seeds                                       #
# --------------------------------------------------------------------------- #
# id: T-SYS-0081
# title: Bundle ok across all seeds
# purpose: Verify bundle_ok is True for all replayed cases.
# level: fast
# requirement: P28-T04
# input: five seeds
# expected: all bundle_ok=True
# risk: bundle verification fails
# capability: none


@pytest.mark.fast
def test_T_SYS_0081_bundle_ok_all() -> None:
    """Bundle ok across all seeds."""
    results = replay_all_cases(_SEEDS)
    assert all(r.bundle_ok for r in results)


# --------------------------------------------------------------------------- #
# T-SYS-0082 — Structural ok across all seeds                                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0082
# title: Structural ok across all seeds
# purpose: Verify structural_ok is True for all replayed cases.
# level: fast
# requirement: P28-T04
# input: five seeds
# expected: all structural_ok=True
# risk: structural verification fails
# capability: none


@pytest.mark.fast
def test_T_SYS_0082_structural_ok_all() -> None:
    """Structural ok across all seeds."""
    results = replay_all_cases(_SEEDS)
    assert all(r.structural_ok for r in results)


# --------------------------------------------------------------------------- #
# T-SYS-0083 — Replay ok across all seeds                                        #
# --------------------------------------------------------------------------- #
# id: T-SYS-0083
# title: Replay ok across all seeds
# purpose: Verify replay_ok is True for all replayed cases.
# level: fast
# requirement: P28-T04
# input: five seeds
# expected: all replay_ok=True
# risk: replay produces mismatches
# capability: none


@pytest.mark.fast
def test_T_SYS_0083_replay_ok_all() -> None:
    """Replay ok across all seeds."""
    results = replay_all_cases(_SEEDS)
    assert all(r.replay_ok for r in results)


# --------------------------------------------------------------------------- #
# T-SYS-0084 — Tamper detected on seq field                                      #
# --------------------------------------------------------------------------- #
# id: T-SYS-0084
# title: Tamper detected on seq field
# purpose: Verify tampering the seq field is detected.
# level: fast
# requirement: P28-T04
# input: tampered seq field
# expected: detected is True
# risk: seq tamper is not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0084_tamper_seq_detected() -> None:
    """Tamper detected on seq field."""
    r = run_skeleton(42)
    result = detect_tamper(r.records, "seq")
    assert result.detected


# --------------------------------------------------------------------------- #
# T-SYS-0085 — Tamper detected across all seeds                                 #
# --------------------------------------------------------------------------- #
# id: T-SYS-0085
# title: Tamper detected across all seeds
# purpose: Verify tamper detection works across all seeds.
# level: fast
# requirement: P28-T04
# input: five seeds, record_hash field
# expected: all detected
# risk: tamper detection fails on some seeds
# capability: none


@pytest.mark.fast
def test_T_SYS_0085_tamper_all_seeds() -> None:
    """Tamper detected across all seeds."""
    for seed in _SEEDS:
        r = run_skeleton(seed)
        result = detect_tamper(r.records, "record_hash")
        assert result.detected


# --------------------------------------------------------------------------- #
# T-SYS-0086 — Reason codes are present                                          #
# --------------------------------------------------------------------------- #
# id: T-SYS-0086
# title: Reason codes are present
# purpose: Verify replayed cases have reason codes.
# level: fast
# requirement: P28-T04
# input: seed=42
# expected: reason_codes is non-empty
# risk: reason codes are missing
# capability: none


@pytest.mark.fast
def test_T_SYS_0086_reason_codes_present() -> None:
    """Reason codes are present."""
    result = replay_case(42)
    assert len(result.reason_codes) >= 1


# --------------------------------------------------------------------------- #
# T-SYS-0087 — Decision is consistent across replays                              #
# --------------------------------------------------------------------------- #
# id: T-SYS-0087
# title: Decision is consistent across replays
# purpose: Verify the decision is the same across multiple replays.
# level: fast
# requirement: P28-T04
# input: seed=42, three replays
# expected: all decisions are the same
# risk: non-deterministic decision
# capability: none


@pytest.mark.fast
def test_T_SYS_0087_decision_consistent() -> None:
    """Decision is consistent across replays."""
    decisions = [replay_case(42).decision for _ in range(3)]
    assert len(set(decisions)) == 1


# --------------------------------------------------------------------------- #
# T-SYS-0088 — Reason codes are consistent across replays                        #
# --------------------------------------------------------------------------- #
# id: T-SYS-0088
# title: Reason codes are consistent across replays
# purpose: Verify reason codes are the same across multiple replays.
# level: fast
# requirement: P28-T04
# input: seed=42, three replays
# expected: all reason_codes are the same
# risk: non-deterministic reason codes
# capability: none


@pytest.mark.fast
def test_T_SYS_0088_reason_codes_consistent() -> None:
    """Reason codes are consistent across replays."""
    codes = [tuple(replay_case(42).reason_codes) for _ in range(3)]
    assert len(set(codes)) == 1


# --------------------------------------------------------------------------- #
# T-SYS-0089 — Verify all bundles tuple format                                   #
# --------------------------------------------------------------------------- #
# id: T-SYS-0089
# title: Verify all bundles tuple format
# purpose: Verify verify_all_bundles returns 4-tuples.
# level: fast
# requirement: P28-T04
# input: three seeds
# expected: each result is a 4-tuple
# risk: wrong return format
# capability: none


@pytest.mark.fast
def test_T_SYS_0089_verify_bundles_format() -> None:
    """Verify all bundles tuple format."""
    results = verify_all_bundles([42, 99, 123])
    assert len(results) == 3
    for r in results:
        assert len(r) == 4


# --------------------------------------------------------------------------- #
# T-SYS-0090 — Tamper detection on non-existent field                            #
# --------------------------------------------------------------------------- #
# id: T-SYS-0090
# title: Tamper detection on non-existent field
# purpose: Verify tampering a non-existent field returns detected=True.
# level: fast
# requirement: P28-T04
# input: a field name that does not exist on the record
# expected: detected is True (nothing to tamper)
# risk: non-existent field causes an error
# capability: none


@pytest.mark.fast
def test_T_SYS_0090_tamper_nonexistent_field() -> None:
    """Tamper detection on non-existent field."""
    r = run_skeleton(42)
    result = detect_tamper(r.records, "nonexistent_field")
    assert result.detected
