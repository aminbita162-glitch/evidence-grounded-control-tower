"""Drills on the release candidate (P32-T05).

Runs, against the local bundle and with the candidate image digest from the
release build (``dist/release/release-manifest.json``):

* the restore drill (regional backup, isolated restore, ledger verification),
  measured against the recovery point and recovery time objectives;
* the exit drill (second-host bundle from the candidate image);
* the release canary: promotion of the candidate, rollback when the error
  budget is exceeded, and rollback when the candidate canary fails, each on
  its own deployment chain; every rollback returns to the previous digest.

The previous digest is the image of the last merge commit on main (the
``previous_merge_hash`` of the state file). Nothing is deployed anywhere.
The objectives are those of decision D-32 section 3 as implemented in the
operations tools; numeric values are provisional (D-32).

Usage: ``python -m tools.ops.release_drills``; writes ``docs/release/drills.json``.
"""

from __future__ import annotations

import json
import sys
import tarfile
from collections.abc import Callable
from pathlib import Path
from tempfile import TemporaryDirectory

from deploy.observability import ERROR_BUDGETS
from tools.ops.canary_release import probe_digest, release
from tools.ops.exit_drill import DrillError, run_command, run_exit_drill
from tools.ops.restore_drill import RPO_SECONDS, RTO_SECONDS, run_restore_drill
from tools.ops.rollback import ReleaseError, validate_digest

__all__ = [
    "OBJECTIVES",
    "OUTPUT",
    "check_objectives",
    "main",
    "run_release_drills",
]

OUTPUT = Path("docs") / "release" / "drills.json"
MANIFEST = Path("dist") / "release" / "release-manifest.json"
OBJECTIVES: dict[str, float] = {
    "recovery_point_seconds": float(RPO_SECONDS),
    "recovery_time_seconds": float(RTO_SECONDS),
    "exit_elapsed_seconds": float(RTO_SECONDS),
    "api_error_budget": float(
        str(next(row["budget"] for row in ERROR_BUDGETS if row["name"] == "api_errors"))
    ),
}

Probe = Callable[[str], bool]


def check_objectives(restore: dict[str, object], exit_: dict[str, object]) -> list[str]:
    """Return one line per measurement that misses its objective."""
    measured = {
        "recovery_point_seconds": restore.get("recovery_point_seconds"),
        "recovery_time_seconds": restore.get("recovery_time_seconds"),
        "exit_elapsed_seconds": exit_.get("elapsed_seconds"),
    }
    errors: list[str] = []
    for name, value in measured.items():
        if not isinstance(value, int | float):
            errors.append(f"{name}: not measured")
        elif value > OBJECTIVES[name]:
            errors.append(f"{name}: {value} exceeds objective {OBJECTIVES[name]}")
    return errors


def _canary(previous: str, candidate: str, error_rate: float, probe: Probe) -> dict[str, object]:
    with TemporaryDirectory(prefix="control-tower-canary-") as temporary:
        return release(Path(temporary) / "chain.sqlite", previous, candidate, error_rate, probe)


def run_release_drills(
    version: str,
    candidate: str,
    previous: str,
    *,
    restore_drill: Callable[[], dict[str, object]] = run_restore_drill,
    exit_drill: Callable[[str], dict[str, object]] = run_exit_drill,
    probe: Probe = probe_digest,
) -> dict[str, object]:
    """Run every drill on the candidate and return the measured record."""
    validate_digest(candidate)
    validate_digest(previous)
    if candidate == previous:
        raise ReleaseError("RELEASE_CANDIDATE_EQUALS_PREVIOUS")
    restore = restore_drill()
    exit_ = exit_drill(candidate)
    errors = check_objectives(restore, exit_)
    if errors:
        raise ReleaseError("; ".join(errors))
    promoted = _canary(previous, candidate, 0.0, probe)
    budget = _canary(previous, candidate, 1.0, probe)

    def failing_candidate(digest: str) -> bool:
        return digest != candidate and probe(digest)

    failed = _canary(previous, candidate, 0.0, failing_candidate)
    canary = {"promotion": promoted, "error_budget_rollback": budget, "canary_rollback": failed}
    expected = {
        "promotion": ("PROMOTED", candidate),
        "error_budget_rollback": ("ROLLED_BACK", previous),
        "canary_rollback": ("ROLLED_BACK", previous),
    }
    for name, (decision, active) in expected.items():
        if canary[name].get("decision") != decision or canary[name].get("active") != active:
            raise ReleaseError(f"RELEASE_DRILL_UNEXPECTED:{name}")
    return {
        "version": version,
        "candidate": candidate,
        "previous": previous,
        "objectives": OBJECTIVES,
        "restore": restore,
        "exit": exit_,
        "canary": canary,
        "deployment": "none; local bundle only",
        "label": "SYNTHETIC",
    }


def _previous_image(root: Path, commit: str) -> str:
    """Build the image of *commit* from a clean export and return its digest."""
    tag = f"control-tower-previous:{commit}"
    with TemporaryDirectory(prefix="control-tower-previous-") as temporary:
        archive = Path(temporary) / "tree.tar"
        run_command(
            ["git", "-C", str(root), "archive", "--format=tar", f"--output={archive}", commit]
        )
        tree = Path(temporary) / "tree"
        with tarfile.open(archive) as stream:
            stream.extractall(tree, filter="data")
        run_command(
            [
                "docker",
                "build",
                "--platform",
                "linux/amd64",
                "--provenance=false",
                "--tag",
                tag,
                str(tree),
            ],
            timeout=600,
        )
    return run_command(["docker", "image", "inspect", "--format", "{{.Id}}", tag])


def main() -> int:
    """Run the drills on the candidate of the last release build."""
    root = Path.cwd()
    try:
        manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
        state = json.loads((root / "docs/state/STATE.json").read_text(encoding="utf-8"))
        candidate = str(manifest["image_id"])
        if run_command(["docker", "image", "inspect", "--format", "{{.Id}}", candidate]) != (
            candidate
        ):
            raise ReleaseError("RELEASE_CANDIDATE_IMAGE_MISSING")
        previous = _previous_image(root, str(state["previous_merge_hash"]))

        def exit_on(digest: str) -> dict[str, object]:
            tag = f"control-tower-candidate:{digest[7:]}"
            run_command(["docker", "image", "tag", digest, tag])
            return run_exit_drill(tag)

        record = run_release_drills(
            str(manifest["version"]), candidate, previous, exit_drill=exit_on
        )
        record["previous_commit"] = state["previous_merge_hash"]
        record["candidate_commit"] = manifest["commit"]
    except (
        DrillError,
        ReleaseError,
        OSError,
        KeyError,
        ValueError,
        tarfile.TarError,
    ) as exc:
        print(f"release-drills: {exc}", file=sys.stderr)
        return 1
    target = root / OUTPUT
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"release-drills: all drills passed for {record['candidate']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
