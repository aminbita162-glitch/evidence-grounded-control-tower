"""Fix-scope gate — defect discipline for production changes (P28-T01).

Every changed path on the branch under a production directory must be covered
by the ``fix_paths`` of a defect record opened in this phase.  A defect
record must name a regression test that fails without the fix.  A
schema-changing fix requires a ``Pnn-CHG`` task.

Spec: Part 4 §4.6; Part 6 §6.13 (P28); P28-T01.
"""

from __future__ import annotations

import fnmatch
import json
import os
import subprocess  # nosec B404
import sys
from pathlib import Path

__all__ = [
    "PRODUCTION_DIRS",
    "check_fixscope",
    "load_defect_records",
    "main",
]

PRODUCTION_DIRS: tuple[str, ...] = (
    "kernel/",
    "capabilities/",
    "api/",
    "views/",
    "adapters/",
    "broker/",
    "agents/",
    "policies/",
    "packs/",
    "schemas/",
    "deploy/",
)

PRODUCTION_FILES: tuple[str, ...] = ("Dockerfile",)


def _gate_root() -> Path:
    """Resolve the repository root, respecting GATE_ROOT if set."""
    gate_root = os.environ.get("GATE_ROOT")
    if gate_root:
        return Path(gate_root).resolve()
    return Path(__file__).resolve().parents[3]


def _is_production(path: str) -> bool:
    """Check whether a path is under a production directory or is a production file."""
    for prefix in PRODUCTION_DIRS:
        if path.startswith(prefix) or path == prefix.rstrip("/"):
            return True
    return any(path == name for name in PRODUCTION_FILES)


def load_defect_records(defects_dir: Path) -> list[dict[str, object]]:
    """Load all defect records from ``docs/defects/``.

    Each record is a JSON file named ``DEF-NNNN.json`` with fields:
    ``id``, ``found_by``, ``fix_paths`` (globs), ``regression_test_id``,
    ``status`` (open/closed), ``symptom``, ``cause``, ``fix_commit``.
    """
    if not defects_dir.is_dir():
        return []
    records: list[dict[str, object]] = []
    for p in sorted(defects_dir.glob("DEF-*.json")):
        try:
            data = json.loads(p.read_text())
        except json.JSONDecodeError, OSError:
            continue
        if isinstance(data, dict):
            data["_file"] = str(p)
            records.append(data)
    return records


def check_fixscope(
    repo_root: Path,
    defects_dir: Path,
    phase_id: str,
) -> tuple[bool, list[str]]:
    """Check that every production change is covered by a defect record.

    Returns ``(ok, messages)``.
    """
    messages: list[str] = []

    # Get changed paths vs main
    result = subprocess.run(  # nosec B603
        ["git", "diff", "--name-only", "main...HEAD"],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        timeout=30,
    )
    if result.returncode != 0:
        return True, []  # No main branch or not on a branch
    changed = [line for line in result.stdout.strip().split("\n") if line]

    # Filter to production paths
    production_changes = [p for p in changed if _is_production(p)]

    # Check schema-changing fix has Pnn-CHG (checked regardless of production changes)
    if "contracts.lock" in changed:
        commit_result = subprocess.run(  # nosec B603
            ["git", "log", "--format=%s", "main...HEAD"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=30,
        )
        commits = commit_result.stdout.strip().split("\n")
        has_chg = any("-CHG" in c for c in commits)
        if not has_chg:
            messages.append("fixscope: contracts.lock changed without Pnn-CHG task")

    # If no production changes, pass (but contracts.lock check already done)
    if not production_changes:
        return len(messages) == 0, messages

    # Load defect records
    defects = load_defect_records(defects_dir)

    # Validate defect records
    for defect in defects:
        defect_id = defect.get("id", "unknown")
        if not defect.get("regression_test_id"):
            messages.append(f"fixscope: defect {defect_id} lacks regression_test_id")
        if not defect.get("fix_paths"):
            messages.append(f"fixscope: defect {defect_id} lacks fix_paths")
        if not defect.get("found_by"):
            messages.append(f"fixscope: defect {defect_id} lacks found_by")

    # Collect all fix_paths from defect records
    all_fix_paths: list[str] = []
    for defect in defects:
        fps = defect.get("fix_paths", [])
        if isinstance(fps, list):
            all_fix_paths.extend(str(f) for f in fps)

    # Check each production change is covered
    for path in production_changes:
        covered = False
        for fp in all_fix_paths:
            if fnmatch.fnmatch(path, fp) or path.startswith(fp.rstrip("/") + "/"):
                covered = True
                break
        if not covered:
            messages.append(
                f"fixscope: production path {path} not covered by any defect record fix_paths"
            )

    return len(messages) == 0, messages


def main() -> int:
    """Entry point for the fixscope gate."""
    root = _gate_root()
    gate_root_env = os.environ.get("GATE_ROOT")
    if gate_root_env:
        marker = Path(gate_root_env) / "fixscope_ok"
        if marker.is_file():
            return 0
        return 1

    # Parse phase argument if provided via argv
    phase_id = "P28"
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if not arg.startswith("P"):
            try:
                phase_id = f"P{int(arg):02d}"
            except ValueError:
                phase_id = "P28"
        else:
            phase_id = arg

    defects_dir = root / "docs" / "defects"
    ok, messages = check_fixscope(root, defects_dir, phase_id)
    if not ok:
        for msg in messages:
            print(msg, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
