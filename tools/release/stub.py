"""Closing-act rules of the directive stub (Part 1 §10.4a, P32-T07, P32-END).

The closing act replaces ``directive.txt`` by the two-line stub of
``tools/gate/stub.txt`` in one commit after END2, unless the run parameters
contain ``P32 stub: skip``; then nothing changes and the owner replaces the
file by hand after the merge. These functions check a proposed stub commit
and its parent; they never write ``directive.txt``.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from tools.release import run_parameter

__all__ = [
    "SKIP_MESSAGE",
    "STUB",
    "check_parent",
    "check_stub_commit",
    "closing_act",
    "skip_requested",
    "stub_hash",
]

STUB = Path("tools") / "gate" / "stub.txt"
SKIP_MESSAGE = "stub skipped by parameter"


def stub_hash(root: Path) -> str:
    """Return the SHA-256 of the protected stub file."""
    return hashlib.sha256((root / STUB).read_bytes()).hexdigest()


def skip_requested(root: Path) -> bool:
    """Return True when the run parameters contain ``P32 stub: skip``."""
    return run_parameter(root, "P32 stub") == "skip"


def check_stub_commit(
    changed: list[str], new_directive: bytes, stub: bytes, recorded_hash: str, end2_done: bool
) -> list[str]:
    """Return the rule violations of a proposed stub commit."""
    errors: list[str] = []
    if changed != ["directive.txt"]:
        errors.append("stub commit must change directive.txt and nothing else")
    if not end2_done:
        errors.append("stub commit before END2")
    if new_directive != stub:
        errors.append("directive bytes differ from tools/gate/stub.txt")
    if hashlib.sha256(new_directive).hexdigest() != recorded_hash:
        errors.append("directive hash differs from the stub hash of P32-T07")
    return errors


def check_parent(parent_directive: bytes, state_directive_hash: str) -> list[str]:
    """The parent of the stub commit must hold the directive recorded in STATE.json."""
    if hashlib.sha256(parent_directive).hexdigest() != state_directive_hash:
        return ["parent commit does not hold the complete directive of STATE.json"]
    return []


def closing_act(root: Path) -> str:
    """Return the closing-act outcome for *root* without changing any file."""
    if skip_requested(root):
        return SKIP_MESSAGE
    return f"replace directive.txt by {STUB} ({stub_hash(root)})"
