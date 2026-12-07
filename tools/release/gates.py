"""Release gate table (P32-T03).

Reads the result file of every gate of a set from ``.gate-logs/`` (written by
``gate run <set>``) and writes ``docs/release/gate-table.json``: per gate its
name, cadence, activating phase and exit code. Durations are left out so the
table is reproducible from the same results.

Usage: ``python -m tools.release.gates [release|nightly]``; exit 1 when a gate
of the set has no result or a non-zero exit code.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Sequence
from pathlib import Path

from tools.gate.runner import load_catalogue, read_current_phase, select_set

__all__ = ["TABLE", "gate_table", "main", "table_errors"]

TABLE = Path("docs") / "release" / "gate-table.json"


def gate_table(root: Path, set_name: str, log_dir: Path) -> dict[str, object]:
    """Return the gate table of *set_name* built from the results in *log_dir*."""
    catalogue = load_catalogue(root / "tools" / "gate" / "catalogue.toml")
    phase = read_current_phase(root / "docs" / "state" / "STATE.json")
    rows: list[dict[str, object]] = []
    for name in sorted(select_set(set_name, catalogue, phase)):
        entry = catalogue[name]
        result = log_dir / f"{name}.json"
        exit_code: int | None = None
        if result.is_file():
            data = json.loads(result.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("exit_code"), int):
                exit_code = data["exit_code"]
        rows.append(
            {
                "gate": name,
                "cadence": entry.cadence,
                "activates_in": entry.activates_in,
                "exit_code": exit_code,
            }
        )
    return {
        "set": set_name,
        "phase": phase,
        "gates": rows,
        "all_exit_zero": bool(rows) and all(r["exit_code"] == 0 for r in rows),
    }


def table_errors(table: dict[str, object]) -> list[str]:
    """Return one line per gate without a result or with a non-zero exit."""
    rows = table.get("gates")
    if not isinstance(rows, list) or not rows:
        return ["gate table is empty"]
    errors: list[str] = []
    for row in rows:
        if not isinstance(row, dict):
            errors.append("malformed gate row")
        elif row.get("exit_code") is None:
            errors.append(f"{row.get('gate')}: no result")
        elif row.get("exit_code") != 0:
            errors.append(f"{row.get('gate')}: exit {row.get('exit_code')}")
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    """Write the gate table of the release set (or the named set)."""
    args = list(sys.argv[1:] if argv is None else argv)
    set_name = args[0] if args else "release"
    root = Path.cwd()
    table = gate_table(root, set_name, root / ".gate-logs")
    errors = table_errors(table)
    for error in errors:
        print(f"gate-table: {error}", file=sys.stderr)
    if set_name == "release":
        target = root / TABLE
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(table, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
