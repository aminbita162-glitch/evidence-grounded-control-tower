"""Changelog check (P32-T01).

Rules: the file starts with ``# Changelog``; it has an ``## [Unreleased]``
section first; every release heading has the form ``## [X.Y.Z] - Month YYYY``
with a semantic version and a month-level date; every release section holds at
least one entry; the heading of the project version exists and carries the
release month; no exact date appears anywhere (Part 1 §11.2).

Usage: ``python -m tools.release.changelog [--root DIR]`` exits 0 when valid.
"""

from __future__ import annotations

import re
import sys
from collections.abc import Sequence
from pathlib import Path

from tools.release import project_version, release_month

__all__ = ["validate_changelog"]

_MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
_RELEASE_RE = re.compile(r"^## \[(?P<version>[^\]]+)\](?: - (?P<month>.+))?$")
_SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
_MONTH_RE = re.compile(r"^(?:" + "|".join(_MONTHS) + r") \d{4}$")
_EXACT_DATE_RES = (
    re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
    re.compile(r"\b\d{1,2} (?:" + "|".join(_MONTHS) + r") \d{4}\b"),
    re.compile(r"\b(?:" + "|".join(_MONTHS) + r") \d{1,2}, \d{4}\b"),
)


def validate_changelog(text: str, version: str, month: str) -> list[str]:
    """Return the violations of *text* for release *version* in *month*."""
    errors: list[str] = []
    lines = text.splitlines()
    if not lines or lines[0] != "# Changelog":
        errors.append("first line is not '# Changelog'")
    for number, line in enumerate(lines, start=1):
        for pattern in _EXACT_DATE_RES:
            if pattern.search(line):
                errors.append(f"line {number}: exact date")
    sections: list[tuple[str, str | None, list[str]]] = []
    for line in lines:
        match = _RELEASE_RE.match(line)
        if match:
            sections.append((match.group("version"), match.group("month"), []))
        elif sections and line.startswith("- "):
            sections[-1][2].append(line)
    if not sections or sections[0][0] != "Unreleased" or sections[0][1] is not None:
        errors.append("first section is not '## [Unreleased]'")
    released = [s for s in sections if s[0] != "Unreleased"]
    for name, heading_month, entries in released:
        if not _SEMVER_RE.match(name):
            errors.append(f"release [{name}]: not a semantic version")
        if heading_month is None or not _MONTH_RE.match(heading_month):
            errors.append(f"release [{name}]: heading has no month-level date")
        if not entries:
            errors.append(f"release [{name}]: no entries")
    versions = [s[0] for s in released]
    if len(set(versions)) != len(versions):
        errors.append("a release version appears twice")
    current = [s for s in released if s[0] == version]
    if not current:
        errors.append(f"no section for the project version {version}")
    elif current[0][1] != month:
        errors.append(f"release [{version}]: month is not the release month {month}")
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    """Validate ``CHANGELOG.md`` against the project version and release month."""
    args = list(sys.argv[1:] if argv is None else argv)
    root = Path(args[args.index("--root") + 1]) if "--root" in args else Path.cwd()
    text = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    errors = validate_changelog(text, project_version(root), release_month(root))
    for error in errors:
        print(f"changelog: {error}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
