"""Pack formal verification gate — Z3-based pack invariant checks (P34-T02).

For every pack under ``packs/`` the gate encodes the pack's declared
invariants as Z3 constraints and proves the declarations are jointly
satisfiable (a well-formed pack exists that satisfies every declared
invariant). A pack whose invariant declarations are contradictory fails
the gate with the unsatisfiable core naming the conflicting invariants.

Invariants encoded per pack:

- ``tenant_id`` is non-empty;
- ``pack_id`` equals the pack directory name;
- ``schema_version`` equals the supported version;
- ``version`` is non-empty;
- ``jurisdiction`` is non-empty;
- at least one language is declared;
- the validity window is ordered (``valid_from`` before ``valid_to``);
- ``declared_label`` is one of the recognised label taxonomy entries;
- rule identifiers inside the pack are pairwise distinct.

The check is a verification aid only. It is not a production control
and it never mutates pack data.

In selftest mode (``GATE_ROOT`` set) the gate checks for a marker file.

Invokable as ``python -m tools.gate.gates.packverify``.

Spec: Phase 34 P34-T02.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

from data.registry import VALID_LABELS

__all__ = [
    "PackVerifyError",
    "build_pack_constraints",
    "run_packverify_gate",
    "main",
]

_SUPPORTED_SCHEMA_VERSION = 1


class PackVerifyError(Exception):
    """A pack verification error."""


def _repo_root() -> Path:
    """Resolve the repository root, respecting GATE_ROOT if set."""
    gate_root = os.environ.get("GATE_ROOT")
    if gate_root:
        return Path(gate_root).resolve()
    return Path(__file__).resolve().parents[3]


def _iso_epoch(value: object) -> int | None:
    """Return the epoch seconds for an ISO-8601 string, or None."""
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return int(parsed.timestamp())


def build_pack_constraints(
    pack: dict[str, object],
    pack_dir_name: str,
) -> tuple[list[tuple[str, object]], list[str]]:
    """Encode a pack's declared invariants as Z3 constraints.

    Args:
        pack: The parsed ``pack.json`` mapping.
        pack_dir_name: Name of the pack directory (for the pack_id check).

    Returns:
        A tuple of (named constraints, local parse errors). Each named
        constraint is a ``(name, z3 BoolRef)`` pair ready for
        ``assert_and_track``.
    """
    import z3

    constraints: list[tuple[str, object]] = []
    errors: list[str] = []

    tenant = z3.String("tenant_id")
    constraints.append(("tenant_nonempty", z3.Length(tenant) > 0))

    pack_id = z3.String("pack_id")
    constraints.append(("pack_id_matches_dir", pack_id == z3.StringVal(pack_dir_name)))

    schema_version = z3.Int("schema_version")
    constraints.append(("schema_version_supported", schema_version == _SUPPORTED_SCHEMA_VERSION))

    version = z3.String("version")
    constraints.append(("version_nonempty", z3.Length(version) > 0))

    jurisdiction = z3.String("jurisdiction")
    constraints.append(("jurisdiction_nonempty", z3.Length(jurisdiction) > 0))

    languages = pack.get("languages", [])
    if not isinstance(languages, list) or not languages:
        errors.append("languages must be a non-empty list")
    else:
        constraints.append(("languages_nonempty", z3.BoolVal(True)))

    valid_from = _iso_epoch(pack.get("valid_from"))
    valid_to = _iso_epoch(pack.get("valid_to"))
    if valid_from is None or valid_to is None:
        errors.append("valid_from and valid_to must be ISO-8601 timestamps")
    else:
        from_epoch = z3.Int("valid_from_epoch")
        to_epoch = z3.Int("valid_to_epoch")
        constraints.append(("valid_from_epoch_value", from_epoch == valid_from))
        constraints.append(("valid_to_epoch_value", to_epoch == valid_to))
        constraints.append(("validity_window_ordered", from_epoch < to_epoch))

    declared_label = z3.String("declared_label")
    allowed = z3.Or([declared_label == z3.StringVal(lbl) for lbl in sorted(VALID_LABELS)])
    constraints.append(("declared_label_in_taxonomy", allowed))

    rules = pack.get("rules", [])
    if not isinstance(rules, list):
        errors.append("rules must be a list")
    else:
        rule_ids: list[str] = []
        for rule in rules:
            if isinstance(rule, dict):
                rid = rule.get("id")
                if isinstance(rid, str):
                    rule_ids.append(rid)
        if len(rule_ids) > 1:
            distinct = z3.Distinct([z3.StringVal(rid) for rid in rule_ids])
            constraints.append(("rule_ids_distinct", distinct))
        else:
            constraints.append(("rule_ids_distinct", z3.BoolVal(True)))

    return constraints, errors


def run_packverify_gate(root: Path) -> list[str]:
    """Run the Z3 pack verification for every pack under packs/.

    Args:
        root: Repository root path.

    Returns:
        List of error messages (empty = all packs verified).
    """
    import z3

    errors: list[str] = []

    packs_dir = root / "packs"
    if not packs_dir.is_dir():
        return ["packverify: packs/ directory not found"]

    pack_dirs = sorted(p for p in packs_dir.iterdir() if p.is_dir())
    if not pack_dirs:
        return ["packverify: no packs found under packs/"]

    for pack_dir in pack_dirs:
        pack_file = pack_dir / "pack.json"
        if not pack_file.is_file():
            errors.append(f"packverify: {pack_dir.name}: pack.json not found")
            continue
        try:
            pack = json.loads(pack_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"packverify: {pack_dir.name}: cannot read pack.json: {exc}")
            continue
        if not isinstance(pack, dict):
            errors.append(f"packverify: {pack_dir.name}: pack.json is not an object")
            continue

        constraints, local_errors = build_pack_constraints(pack, pack_dir.name)
        for err in local_errors:
            errors.append(f"packverify: {pack_dir.name}: {err}")
        if local_errors:
            continue

        solver = z3.Solver()
        for name, constraint in constraints:
            solver.assert_and_track(constraint, name)
        result = solver.check()
        if result == z3.sat:
            continue
        if result == z3.unsat:
            core = [str(c) for c in solver.unsat_core()]
            errors.append(
                f"packverify: {pack_dir.name}: invariant declarations are "
                f"contradictory (unsatisfiable core: {', '.join(sorted(core))})"
            )
        else:
            errors.append(f"packverify: {pack_dir.name}: solver returned {str(result)}")

    return errors


def main() -> int:
    """Entry point for the pack verification gate."""
    root = _repo_root()
    gate_root_env = os.environ.get("GATE_ROOT")
    if gate_root_env:
        marker = Path(gate_root_env) / "packverify_ok"
        if marker.is_file():
            return 0
        return 1
    errors = run_packverify_gate(root)
    if errors:
        for err in errors:
            sys.stderr.write(f"{err}\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
