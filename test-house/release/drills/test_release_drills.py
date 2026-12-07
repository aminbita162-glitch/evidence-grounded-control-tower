"""Drills on the release candidate (P32-T05).

Test IDs: T-REL-0021 to T-REL-0032.
Covers: the recorded restore, exit and canary drills on the candidate digest
passed and meet the objectives; a failing canary or an exceeded error budget
rolls back to the previous digest; the drill runner rejects a missed objective
and a candidate equal to the previous digest.

Spec: P32-T05; decision D-32 section 3 (objectives, provisional values).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from tools.ops.canary_release import release
from tools.ops.release_drills import OBJECTIVES, OUTPUT, check_objectives, run_release_drills
from tools.ops.restore_drill import RPO_SECONDS, RTO_SECONDS
from tools.ops.rollback import ReleaseError
from tools.release import project_version

ROOT = Path(__file__).resolve().parents[3]
CANDIDATE = "sha256:" + "c" * 64
PREVIOUS = "sha256:" + "a" * 64
_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")


def _record() -> dict[str, object]:
    data = json.loads((ROOT / OUTPUT).read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _section(name: str) -> dict[str, object]:
    value = _record()[name]
    assert isinstance(value, dict)
    return value


def _canary(name: str) -> dict[str, object]:
    value = _section("canary")[name]
    assert isinstance(value, dict)
    return value


def _restore() -> dict[str, object]:
    return {"recovery_point_seconds": 2, "recovery_time_seconds": 3.5, "records": 4}


def _exit(digest: str) -> dict[str, object]:
    return {"bundle_hash": "b" * 64, "elapsed_seconds": 30.0, "label": "SYNTHETIC"}


# ---------------------------------------------------------------------------
# T-REL-0021 — The drill record names the candidate and previous digests
# ---------------------------------------------------------------------------
# id: T-REL-0021
# title: The drill record names the candidate and previous digests
# purpose: the drills ran on the release version with full content digests
# level: fast
# requirement: P32-T05
# input: docs/release/drills.json
# expected: version equals the project version; both digests are distinct sha256 ids
# risk: drills run on another image than the candidate
# capability: none


@pytest.mark.fast
def test_t_rel_0021_record_names_digests() -> None:
    """The record carries the version and two distinct digests."""
    record = _record()
    assert record["version"] == project_version(ROOT)
    assert _DIGEST.match(str(record["candidate"]))
    assert _DIGEST.match(str(record["previous"]))
    assert record["candidate"] != record["previous"]
    assert record["deployment"] == "none; local bundle only"


# ---------------------------------------------------------------------------
# T-REL-0022 — The restore drill meets the recovery objectives
# ---------------------------------------------------------------------------
# id: T-REL-0022
# title: The restore drill meets the recovery objectives
# purpose: measured recovery point and time are within the D-32 objectives
# level: fast
# requirement: P32-T05
# input: the restore section of docs/release/drills.json
# expected: both measurements at or below the objectives; ledger records verified
# risk: a restore slower than the objective goes unnoticed
# capability: none


@pytest.mark.fast
def test_t_rel_0022_restore_objectives() -> None:
    """Restore measurements are within the recovery objectives."""
    restore = _section("restore")
    assert 0 <= float(str(restore["recovery_point_seconds"])) <= RPO_SECONDS
    assert 0 <= float(str(restore["recovery_time_seconds"])) <= RTO_SECONDS
    assert int(str(restore["records"])) > 0


# ---------------------------------------------------------------------------
# T-REL-0023 — The exit drill passed on the candidate image
# ---------------------------------------------------------------------------
# id: T-REL-0023
# title: The exit drill passed on the candidate image
# purpose: the second-host bundle started from the candidate and exported a case
# level: fast
# requirement: P32-T05
# input: the exit section of docs/release/drills.json
# expected: a bundle hash, a SYNTHETIC label and an elapsed time within the objective
# risk: the candidate cannot be moved to a second host
# capability: none


@pytest.mark.fast
def test_t_rel_0023_exit_drill() -> None:
    """The exit drill exported a bundle within the objective."""
    exit_ = _section("exit")
    assert re.fullmatch(r"[0-9a-f]{64}", str(exit_["bundle_hash"]))
    assert exit_["label"] == "SYNTHETIC"
    assert float(str(exit_["elapsed_seconds"])) <= OBJECTIVES["exit_elapsed_seconds"]


# ---------------------------------------------------------------------------
# T-REL-0024 — The canary promoted the candidate
# ---------------------------------------------------------------------------
# id: T-REL-0024
# title: The canary promoted the candidate
# purpose: a passing canary within the error budget makes the candidate active
# level: fast
# requirement: P32-T05
# input: canary.promotion of docs/release/drills.json
# expected: decision PROMOTED, reason CANARY_PASSED, active equals candidate
# risk: a healthy candidate is not promoted
# capability: none


@pytest.mark.fast
def test_t_rel_0024_canary_promotion() -> None:
    """The recorded promotion activated the candidate."""
    promotion = _canary("promotion")
    assert promotion["decision"] == "PROMOTED"
    assert promotion["reason"] == "CANARY_PASSED"
    assert promotion["active"] == _record()["candidate"]


# ---------------------------------------------------------------------------
# T-REL-0025 — An exceeded error budget rolled back to the previous digest
# ---------------------------------------------------------------------------
# id: T-REL-0025
# title: An exceeded error budget rolled back to the previous digest
# purpose: an error rate above the budget returns to the previous digest
# level: fast
# requirement: P32-T05
# input: canary.error_budget_rollback of docs/release/drills.json
# expected: decision ROLLED_BACK, reason ERROR_BUDGET, active equals previous
# risk: an unhealthy release stays active
# capability: none


@pytest.mark.fast
def test_t_rel_0025_error_budget_rollback() -> None:
    """The recorded error-budget rollback restored the previous digest."""
    rollback = _canary("error_budget_rollback")
    assert rollback["decision"] == "ROLLED_BACK"
    assert rollback["reason"] == "ERROR_BUDGET"
    assert rollback["active"] == _record()["previous"]


# ---------------------------------------------------------------------------
# T-REL-0026 — A failing canary rolled back to the previous digest
# ---------------------------------------------------------------------------
# id: T-REL-0026
# title: A failing canary rolled back to the previous digest
# purpose: a candidate whose canary fails is not activated
# level: fast
# requirement: P32-T05
# input: canary.canary_rollback of docs/release/drills.json
# expected: decision ROLLED_BACK, reason CANARY_FAILED, active equals previous
# risk: a failing candidate is promoted
# capability: none


@pytest.mark.fast
def test_t_rel_0026_failing_canary_rollback() -> None:
    """The recorded canary failure restored the previous digest."""
    rollback = _canary("canary_rollback")
    assert rollback["decision"] == "ROLLED_BACK"
    assert rollback["reason"] == "CANARY_FAILED"
    assert rollback["active"] == _record()["previous"]


# ---------------------------------------------------------------------------
# T-REL-0027 — A failing canary rolls back on the deployment chain
# ---------------------------------------------------------------------------
# id: T-REL-0027
# title: A failing canary rolls back on the deployment chain
# purpose: release() keeps the previous digest active when the candidate fails
# level: fast
# requirement: P32-T05
# input: a deployment chain and a probe that fails the candidate only
# expected: ROLLED_BACK with active equal to the previous digest
# risk: rollback logic regresses
# capability: none


@pytest.mark.fast
def test_t_rel_0027_release_rolls_back(tmp_path: Path) -> None:
    """A failing candidate probe returns to the previous digest."""
    result = release(tmp_path / "c.sqlite", PREVIOUS, CANDIDATE, 0.0, lambda d: d == PREVIOUS)
    assert result["decision"] == "ROLLED_BACK"
    assert result["active"] == PREVIOUS


# ---------------------------------------------------------------------------
# T-REL-0028 — An unhealthy previous digest stops the rollback
# ---------------------------------------------------------------------------
# id: T-REL-0028
# title: An unhealthy previous digest stops the rollback
# purpose: a rollback target that fails its probe is reported, not activated
# level: fast
# requirement: P32-T05
# input: a probe that fails both digests
# expected: ReleaseError RELEASE_ROLLBACK_UNHEALTHY
# risk: a rollback lands on a broken image
# capability: none


@pytest.mark.fast
def test_t_rel_0028_unhealthy_rollback(tmp_path: Path) -> None:
    """No digest becomes active when both probes fail."""
    with pytest.raises(ReleaseError, match="RELEASE_ROLLBACK_UNHEALTHY"):
        release(tmp_path / "c.sqlite", PREVIOUS, CANDIDATE, 0.0, lambda d: False)


# ---------------------------------------------------------------------------
# T-REL-0029 — An exceeded error budget never probes the candidate
# ---------------------------------------------------------------------------
# id: T-REL-0029
# title: An exceeded error budget never probes the candidate
# purpose: the error budget decides before any canary of the candidate
# level: fast
# requirement: P32-T05
# input: error rate 1.0 and a probe that records its calls
# expected: only the previous digest is probed; ROLLED_BACK
# risk: a release over budget is promoted by a lucky canary
# capability: none


@pytest.mark.fast
def test_t_rel_0029_budget_before_canary(tmp_path: Path) -> None:
    """Over budget, only the rollback target is probed."""
    probed: list[str] = []

    def probe(digest: str) -> bool:
        probed.append(digest)
        return True

    result = release(tmp_path / "c.sqlite", PREVIOUS, CANDIDATE, 1.0, probe)
    assert probed == [PREVIOUS]
    assert result["reason"] == "ERROR_BUDGET"


# ---------------------------------------------------------------------------
# T-REL-0030 — The drill runner records every drill
# ---------------------------------------------------------------------------
# id: T-REL-0030
# title: The drill runner records every drill
# purpose: run_release_drills returns restore, exit and three canary outcomes
# level: fast
# requirement: P32-T05
# input: stand-in restore, exit and probe functions
# expected: a record with the objectives and the expected canary outcomes
# risk: a drill is silently skipped
# capability: none


@pytest.mark.fast
def test_t_rel_0030_runner_records_all() -> None:
    """All drills appear in the returned record."""
    record = run_release_drills(
        "1.2.3", CANDIDATE, PREVIOUS, restore_drill=_restore, exit_drill=_exit, probe=lambda d: True
    )
    assert record["objectives"] == OBJECTIVES
    canary = record["canary"]
    assert isinstance(canary, dict)
    assert set(canary) == {"promotion", "error_budget_rollback", "canary_rollback"}
    assert canary["promotion"]["active"] == CANDIDATE
    assert canary["canary_rollback"]["active"] == PREVIOUS


# ---------------------------------------------------------------------------
# T-REL-0031 — A missed objective fails the drills
# ---------------------------------------------------------------------------
# id: T-REL-0031
# title: A missed objective fails the drills
# purpose: a measurement above its objective stops the drill run
# level: fast
# requirement: P32-T05
# input: a restore measurement above the recovery time objective
# expected: check_objectives reports it; run_release_drills raises
# risk: a slow recovery is recorded as passed
# capability: none


@pytest.mark.fast
def test_t_rel_0031_missed_objective_fails() -> None:
    """A recovery time above the objective is rejected."""
    slow: dict[str, object] = {
        "recovery_point_seconds": 1,
        "recovery_time_seconds": RTO_SECONDS + 1,
    }
    assert check_objectives(slow, _exit(CANDIDATE))
    with pytest.raises(ReleaseError, match="recovery_time_seconds"):
        run_release_drills(
            "1.2.3",
            CANDIDATE,
            PREVIOUS,
            restore_drill=lambda: slow,
            exit_drill=_exit,
            probe=lambda d: True,
        )


# ---------------------------------------------------------------------------
# T-REL-0032 — The candidate must differ from the previous digest
# ---------------------------------------------------------------------------
# id: T-REL-0032
# title: The candidate must differ from the previous digest
# purpose: a rollback drill against the same digest proves nothing
# level: fast
# requirement: P32-T05
# input: candidate equal to previous
# expected: ReleaseError RELEASE_CANDIDATE_EQUALS_PREVIOUS
# risk: a rollback drill that cannot detect a failed rollback
# capability: none


@pytest.mark.fast
def test_t_rel_0032_candidate_differs() -> None:
    """Equal candidate and previous digests are rejected."""
    with pytest.raises(ReleaseError, match="RELEASE_CANDIDATE_EQUALS_PREVIOUS"):
        run_release_drills("1.2.3", CANDIDATE, CANDIDATE, restore_drill=_restore, exit_drill=_exit)
