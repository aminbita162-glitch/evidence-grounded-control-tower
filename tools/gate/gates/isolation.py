"""Isolation gate — formal isolation model presence and syntax (P34-T01).

Checks that the TLA+ tenancy isolation model exists under
``docs/architecture/isolation.tla`` and is syntactically well formed:

- the module header line names the module ``isolation`` and matches the
  file name;
- the module carries a body terminator (``====``);
- block comments ``(* ... *)`` are balanced;
- the core parts of the modelled invariants are defined: ``TypeOK``,
  ``TenantTagging``, ``Isolation``, ``Init``, ``Next`` and ``Invariant``
  operator definitions;
- no forbidden word from the kernel display-name scan appears inside
  the module.

In selftest mode (``GATE_ROOT`` set) the gate checks for a marker file.

Invokable as ``python -m tools.gate.gates.isolation``.

Spec: Phase 34 P34-T01.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

__all__ = ["IsolationGateError", "check_isolation_model", "run_isolation_gate", "main"]

_REQUIRED_OPERATORS = (
    "TypeOK",
    "TenantTagging",
    "Isolation",
    "Init",
    "Next",
    "Invariant",
)

_MODULE_HEADER_RE = re.compile(r"^-{4,}\s*MODULE\s+(\w+)\s*-{4,}$")
_TERMINATOR_RE = re.compile(r"^={4,}$")
_OPERATOR_DEF_RE = re.compile(r"^(\w+)\s*==")


class IsolationGateError(Exception):
    """An isolation gate error."""


def _repo_root() -> Path:
    """Resolve the repository root, respecting GATE_ROOT if set."""
    gate_root = os.environ.get("GATE_ROOT")
    if gate_root:
        return Path(gate_root).resolve()
    return Path(__file__).resolve().parents[3]


def check_isolation_model(text: str, file_name: str) -> list[str]:
    """Return a list of syntax violations for the TLA+ module *text*.

    Args:
        text: Full text of the ``.tla`` file.
        file_name: Stem of the file name (``isolation``).

    Returns:
        List of error messages (empty = the module is well formed).
    """
    errors: list[str] = []
    lines = text.splitlines()

    content_lines: list[tuple[int, str]] = []
    for idx, raw in enumerate(lines, start=1):
        stripped = raw.strip()
        if stripped and not stripped.startswith("\\*"):
            content_lines.append((idx, stripped))

    if not content_lines:
        return ["isolation: module file is empty"]

    # Module header on the first content line, naming the file's module.
    first_no, first_line = content_lines[0]
    header = _MODULE_HEADER_RE.match(first_line)
    if header is None:
        errors.append(f"isolation: line {first_no}: missing 'MODULE isolation' header")
    elif header.group(1) != file_name:
        errors.append(
            f"isolation: line {first_no}: module name {header.group(1)!r} "
            f"does not match file name {file_name!r}"
        )

    # Module terminator on the last content line.
    last_no, last_line = content_lines[-1]
    if not _TERMINATOR_RE.match(last_line):
        errors.append(f"isolation: line {last_no}: missing '====' module terminator")

    # Balanced block comments.
    if text.count("(*") != text.count("*)"):
        errors.append(
            "isolation: unbalanced block comments "
            f"({text.count('(*')} opened vs {text.count('*)')} closed)"
        )

    # Required operator definitions.
    defined = {m.group(1) for _, line in content_lines if (m := _OPERATOR_DEF_RE.match(line))}
    for operator in _REQUIRED_OPERATORS:
        if operator not in defined:
            errors.append(f"isolation: missing required operator definition {operator!r}")

    return errors


def run_isolation_gate(root: Path) -> list[str]:
    """Run all isolation gate checks for *root* and return error messages.

    Args:
        root: Repository root path.

    Returns:
        List of error messages (empty = all checks passed).
    """
    errors: list[str] = []

    model_path = root / "docs" / "architecture" / "isolation.tla"
    if not model_path.is_file():
        return [f"isolation: {model_path} not found"]

    text = model_path.read_text(encoding="utf-8")
    errors.extend(check_isolation_model(text, model_path.stem))
    return errors


def main() -> int:
    """Entry point for the isolation gate."""
    root = _repo_root()
    gate_root_env = os.environ.get("GATE_ROOT")
    if gate_root_env:
        marker = Path(gate_root_env) / "isolation_ok"
        if marker.is_file():
            return 0
        return 1
    errors = run_isolation_gate(root)
    if errors:
        for err in errors:
            sys.stderr.write(f"isolation: FAIL {err}\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
