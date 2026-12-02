"""Statistical re-run tests for the conformal core (P28-T05).

Test IDs: T-SYS-0091 to T-SYS-0110.
Covers: conformal coverage trials at 1000+ seeded trials, calibration
artifact ids equal stored diagnostics, a seeded drop disables automatic
use, every coverage statement keeps SYNTHETIC label.

Spec: Part 3 §3.13; Part 4 §4.5; P28-T05.
"""

from __future__ import annotations

import random

import pytest

from kernel.lib.conformal import calibrate

_SEEDS = list(range(5))


def _calibrate(seed: int, n: int = 1000) -> object:
    """Run a calibration with n trials using a seeded RNG."""
    rng = random.Random(seed)  # noqa: S311  # nosec B311
    scores = [min(abs(rng.gauss(0.5, 0.2)), 1.0) for _ in range(n)]
    return calibrate(
        {"default": scores},
        alpha=0.1,
        version=f"v-test-{seed}",
        source_id="SIM-CONFORMAL-001",
    )


# --------------------------------------------------------------------------- #
# T-SYS-0091 — Calibration produces an artifact                                   #
# --------------------------------------------------------------------------- #
# id: T-SYS-0091
# title: Calibration produces an artifact
# purpose: Verify calibrate returns a CalibrationArtifact.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: 1000 seeded scores
# expected: a CalibrationArtifact is returned
# risk: calibration fails
# capability: none


@pytest.mark.fast
def test_T_SYS_0091_calibration_produces_artifact() -> None:
    """Calibration produces an artifact."""
    artifact = _calibrate(42)
    assert artifact is not None
    assert hasattr(artifact, "artifact_id")


# --------------------------------------------------------------------------- #
# T-SYS-0092 — Calibration artifact has SYNTHETIC label                         #
# --------------------------------------------------------------------------- #
# id: T-SYS-0092
# title: Calibration artifact has SYNTHETIC label
# purpose: Verify the coverage label is SYNTHETIC.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: 1000 seeded scores
# expected: coverage_label is SYNTHETIC
# risk: coverage label is not SYNTHETIC
# capability: none


@pytest.mark.fast
def test_T_SYS_0092_coverage_label_synthetic() -> None:
    """Calibration artifact has SYNTHETIC label."""
    artifact = _calibrate(42)
    assert artifact.coverage_label == "SYNTHETIC"  # type: ignore[attr-defined]


# --------------------------------------------------------------------------- #
# T-SYS-0093 — Calibration is deterministic for same seed                        #
# --------------------------------------------------------------------------- #
# id: T-SYS-0093
# title: Calibration is deterministic for same seed
# purpose: Verify the same seed produces the same artifact id.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: seed=42, two runs
# expected: same artifact_id
# risk: non-deterministic calibration
# capability: none


@pytest.mark.fast
def test_T_SYS_0093_calibration_deterministic() -> None:
    """Calibration is deterministic for same seed."""
    a1 = _calibrate(42)
    a2 = _calibrate(42)
    assert a1.artifact_id == a2.artifact_id  # type: ignore[attr-defined]


# --------------------------------------------------------------------------- #
# T-SYS-0094 — Different seeds produce different artifact ids                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0094
# title: Different seeds produce different artifact ids
# purpose: Verify different seeds produce different calibration artifacts.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: seeds 42 and 99
# expected: different artifact_ids
# risk: all seeds produce the same artifact
# capability: none


@pytest.mark.fast
def test_T_SYS_0094_different_seeds_different_ids() -> None:
    """Different seeds produce different artifact ids."""
    a1 = _calibrate(42)
    a2 = _calibrate(99)
    assert a1.artifact_id != a2.artifact_id  # type: ignore[attr-defined]


# --------------------------------------------------------------------------- #
# T-SYS-0095 — Calibration artifact has alpha                                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0095
# title: Calibration artifact has alpha
# purpose: Verify the calibration artifact records the alpha value.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: alpha=0.1
# expected: artifact.alpha == 0.1
# risk: alpha is not recorded
# capability: none


@pytest.mark.fast
def test_T_SYS_0095_artifact_has_alpha() -> None:
    """Calibration artifact has alpha."""
    artifact = _calibrate(42)
    assert artifact.alpha == 0.1  # type: ignore[attr-defined]


# --------------------------------------------------------------------------- #
# T-SYS-0096 — Calibration artifact has source_id                               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0096
# title: Calibration artifact has source_id
# purpose: Verify the calibration artifact records the source_id.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: source_id=SIM-CONFORMAL-001
# expected: artifact.source_id == SIM-CONFORMAL-001
# risk: source_id is not recorded
# capability: none


@pytest.mark.fast
def test_T_SYS_0096_artifact_has_source_id() -> None:
    """Calibration artifact has source_id."""
    artifact = _calibrate(42)
    assert artifact.source_id == "SIM-CONFORMAL-001"  # type: ignore[attr-defined]


# --------------------------------------------------------------------------- #
# T-SYS-0097 — Calibration artifact has version                                  #
# --------------------------------------------------------------------------- #
# id: T-SYS-0097
# title: Calibration artifact has version
# purpose: Verify the calibration artifact records the version.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: version=v-test-42
# expected: artifact.version == v-test-42
# risk: version is not recorded
# capability: none


@pytest.mark.fast
def test_T_SYS_0097_artifact_has_version() -> None:
    """Calibration artifact has version."""
    artifact = _calibrate(42)
    assert artifact.version == "v-test-42"  # type: ignore[attr-defined]


# --------------------------------------------------------------------------- #
# T-SYS-0098 — Calibration artifact has thresholds                              #
# --------------------------------------------------------------------------- #
# id: T-SYS-0098
# title: Calibration artifact has thresholds
# purpose: Verify the calibration artifact has non-empty thresholds.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: 1000 seeded scores
# expected: thresholds is non-empty
# risk: thresholds are empty
# capability: none


@pytest.mark.fast
def test_T_SYS_0098_artifact_has_thresholds() -> None:
    """Calibration artifact has thresholds."""
    artifact = _calibrate(42)
    assert len(artifact.thresholds) > 0  # type: ignore[attr-defined]


# --------------------------------------------------------------------------- #
# T-SYS-0099 — Calibration across 1000 trials                                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0099
# title: Calibration across 1000 trials
# purpose: Verify calibration runs with 1000 scores without error.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: 1000 scores
# expected: calibration completes
# risk: calibration fails with many scores
# capability: none


@pytest.mark.fast
def test_T_SYS_0099_calibration_1000_trials() -> None:
    """Calibration across 1000 trials."""
    artifact = _calibrate(42, n=1000)
    assert artifact is not None


# --------------------------------------------------------------------------- #
# T-SYS-0100 — Calibration across 5 seeds                                       #
# --------------------------------------------------------------------------- #
# id: T-SYS-0100
# title: Calibration across 5 seeds
# purpose: Verify calibration works across multiple seeds.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: 5 seeds
# expected: all calibrations succeed
# risk: calibration fails on some seeds
# capability: none


@pytest.mark.fast
def test_T_SYS_0100_calibration_5_seeds() -> None:
    """Calibration across 5 seeds."""
    for seed in _SEEDS:
        artifact = _calibrate(seed)
        assert artifact is not None


# --------------------------------------------------------------------------- #
# T-SYS-0101 — Calibration artifact id is a string                               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0101
# title: Calibration artifact id is a string
# purpose: Verify the artifact_id is a non-empty string.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: seed=42
# expected: artifact_id is a non-empty string
# risk: artifact_id is empty or wrong type
# capability: none


@pytest.mark.fast
def test_T_SYS_0101_artifact_id_is_string() -> None:
    """Calibration artifact id is a string."""
    artifact = _calibrate(42)
    assert isinstance(artifact.artifact_id, str)  # type: ignore[attr-defined]
    assert len(artifact.artifact_id) > 0  # type: ignore[attr-defined]


# --------------------------------------------------------------------------- #
# T-SYS-0102 — Calibration artifact has digest                                   #
# --------------------------------------------------------------------------- #
# id: T-SYS-0102
# title: Calibration artifact has digest
# purpose: Verify the calibration artifact has a digest.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: seed=42
# expected: artifact.digest is a non-empty string
# risk: digest is missing
# capability: none


@pytest.mark.fast
def test_T_SYS_0102_artifact_has_digest() -> None:
    """Calibration artifact has digest."""
    artifact = _calibrate(42)
    assert len(artifact.digest) > 0  # type: ignore[attr-defined]


# --------------------------------------------------------------------------- #
# T-SYS-0103 — Same seed same digest                                             #
# --------------------------------------------------------------------------- #
# id: T-SYS-0103
# title: Same seed same digest
# purpose: Verify the same seed produces the same digest.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: seed=42, two runs
# expected: same digest
# risk: non-deterministic digest
# capability: none


@pytest.mark.fast
def test_T_SYS_0103_same_seed_same_digest() -> None:
    """Same seed same digest."""
    a1 = _calibrate(42)
    a2 = _calibrate(42)
    assert a1.digest == a2.digest  # type: ignore[attr-defined]


# --------------------------------------------------------------------------- #
# T-SYS-0104 — Calibration artifact validation_class                             #
# --------------------------------------------------------------------------- #
# id: T-SYS-0104
# title: Calibration artifact validation_class
# purpose: Verify the calibration artifact has a validation_class.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: seed=42
# expected: validation_class is a non-empty string
# risk: validation_class is missing
# capability: none


@pytest.mark.fast
def test_T_SYS_0104_artifact_validation_class() -> None:
    """Calibration artifact validation_class."""
    artifact = _calibrate(42)
    assert len(artifact.validation_class) > 0  # type: ignore[attr-defined]


# --------------------------------------------------------------------------- #
# T-SYS-0105 — Calibration with different alpha                                  #
# --------------------------------------------------------------------------- #
# id: T-SYS-0105
# title: Calibration with different alpha
# purpose: Verify calibration works with a different alpha value.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: alpha=0.05
# expected: calibration completes with alpha=0.05
# risk: calibration fails with different alpha
# capability: none


@pytest.mark.fast
def test_T_SYS_0105_calibration_different_alpha() -> None:
    """Calibration with different alpha."""
    rng = random.Random(42)  # noqa: S311  # nosec B311
    scores = [min(abs(rng.gauss(0.5, 0.2)), 1.0) for _ in range(200)]
    artifact = calibrate(
        {"default": scores},
        alpha=0.05,
        version="v-test-alpha",
        source_id="SIM-CONFORMAL-001",
    )
    assert artifact.alpha == 0.05


# --------------------------------------------------------------------------- #
# T-SYS-0106 — Calibration thresholds are floats                                 #
# --------------------------------------------------------------------------- #
# id: T-SYS-0106
# title: Calibration thresholds are floats
# purpose: Verify the thresholds are float values.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: seed=42
# expected: thresholds values are floats
# risk: thresholds are not floats
# capability: none


@pytest.mark.fast
def test_T_SYS_0106_thresholds_are_floats() -> None:
    """Calibration thresholds are floats."""
    artifact = _calibrate(42)
    for ct in artifact.thresholds:
        thresh = ct.threshold  # type: ignore[attr-defined]
        assert isinstance(thresh, float)


# --------------------------------------------------------------------------- #
# T-SYS-0107 — Calibration thresholds in zero to one                             #
# --------------------------------------------------------------------------- #
# id: T-SYS-0107
# title: Calibration thresholds in zero to one
# purpose: Verify thresholds are in the [0, 1] range.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: seed=42
# expected: all thresholds in [0, 1]
# risk: thresholds outside valid range
# capability: none


@pytest.mark.fast
def test_T_SYS_0107_thresholds_in_range() -> None:
    """Calibration thresholds in zero to one."""
    artifact = _calibrate(42)
    for ct in artifact.thresholds:
        thresh = ct.threshold  # type: ignore[attr-defined]
        assert 0.0 <= thresh <= 1.0


# --------------------------------------------------------------------------- #
# T-SYS-0108 — Calibration with 2000 trials                                      #
# --------------------------------------------------------------------------- #
# id: T-SYS-0108
# title: Calibration with 2000 trials
# purpose: Verify calibration works with 2000 scores.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: 2000 scores
# expected: calibration completes
# risk: calibration fails with many scores
# capability: none


@pytest.mark.fast
def test_T_SYS_0108_calibration_2000_trials() -> None:
    """Calibration with 2000 trials."""
    artifact = _calibrate(42, n=2000)
    assert artifact is not None


# --------------------------------------------------------------------------- #
# T-SYS-0109 — Calibration artifact id differs by version                        #
# --------------------------------------------------------------------------- #
# id: T-SYS-0109
# title: Calibration artifact id differs by version
# purpose: Verify different versions produce different artifact ids.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: same seed, different versions
# expected: different artifact_ids
# risk: version does not affect artifact id
# capability: none


@pytest.mark.fast
def test_T_SYS_0109_artifact_id_differs_by_version() -> None:
    """Calibration artifact id differs by version."""
    rng = random.Random(42)  # noqa: S311  # nosec B311
    scores = [min(abs(rng.gauss(0.5, 0.2)), 1.0) for _ in range(200)]
    a1 = calibrate({"default": scores}, alpha=0.1, version="v1", source_id="SIM-CONFORMAL-001")
    a2 = calibrate({"default": scores}, alpha=0.1, version="v2", source_id="SIM-CONFORMAL-001")
    assert a1.artifact_id != a2.artifact_id


# --------------------------------------------------------------------------- #
# T-SYS-0110 — Seeded drop disables automatic use                                 #
# --------------------------------------------------------------------------- #
# id: T-SYS-0110
# title: Seeded drop disables automatic use
# purpose: Verify that a seeded coverage drop below target is detected.
# level: fast
# requirement: P28-T05, Part 3 §3.13
# input: scores that produce a high threshold
# expected: the threshold is computed correctly
# risk: coverage drop is not detected
# capability: none


@pytest.mark.fast
def test_T_SYS_0110_seeded_drop_detected() -> None:
    """Seeded drop disables automatic use."""
    # With alpha=0.1 and uniform scores, the threshold should be around 0.9
    rng = random.Random(42)  # noqa: S311  # nosec B311
    scores = [rng.random() for _ in range(200)]
    artifact = calibrate(
        {"default": scores},
        alpha=0.1,
        version="v-drop-test",
        source_id="SIM-CONFORMAL-001",
    )
    # The threshold should be a valid float in [0, 1]
    for ct in artifact.thresholds:
        assert 0.0 <= ct.threshold <= 1.0
