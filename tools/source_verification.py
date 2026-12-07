"""Source registry verification lister (Phase 34, P34-T04).

Reads the Source Registry (``data/registry/sources.yaml``) and lists
every entry whose status is ``UNVERIFIED`` together with its
last-checked date (``retrieved_month``, month-level by design).

The lister is a verification aid for the owner's verification
workflow: it shows which sources still need a verification pass. It is
not a production control, it never mutates the registry, and it always
exits 0 when the registry itself is valid — an UNVERIFIED source is a
registry state, not a script failure.

Invokable as ``python -m tools.source_verification``.

Spec: Phase 34 P34-T04.
"""

from __future__ import annotations

import sys
from pathlib import Path

from data.registry import validate_registry

__all__ = ["list_unverified_sources", "main"]


def _repo_root() -> Path:
    """Resolve the repository root."""
    return Path(__file__).resolve().parents[1]


def list_unverified_sources(root: Path) -> list[tuple[str, str]]:
    """Return every UNVERIFIED registry entry as (source_id, retrieved_month).

    Args:
        root: Repository root path.

    Returns:
        Sorted list of ``(source_id, retrieved_month)`` tuples.

    Raises:
        SystemExit: If the registry itself is invalid (exit 2).
    """
    registry_path = root / "data" / "registry" / "sources.yaml"
    result = validate_registry(registry_path)
    if not result.is_valid:
        for err in result.errors:
            sys.stderr.write(f"source-verification: registry error: {err}\n")
        raise SystemExit(2)
    unverified = [
        (entry.source_id, entry.retrieved_month)
        for entry in result.entries
        if entry.status == "UNVERIFIED"
    ]
    return sorted(unverified)


def main() -> int:
    """Entry point for the source verification lister."""
    root = _repo_root()
    rows = list_unverified_sources(root)
    sys.stdout.write("UNVERIFIED sources in the Source Registry (last-checked month):\n")
    for source_id, retrieved_month in rows:
        sys.stdout.write(f"  {source_id}  last checked {retrieved_month}\n")
    sys.stdout.write(f"total: {len(rows)} UNVERIFIED entries\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
