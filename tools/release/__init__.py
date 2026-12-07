"""Release tools (P32): version facts, changelog check, build, record.

Every fact is read from a repository file: the version from ``pyproject.toml``,
the release month and the tag authorization from
``docs/decisions/run-parameters.md``. Nothing in this package hard-codes a
version string or a date.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

__all__ = [
    "PACKAGE_NAME",
    "project_version",
    "release_month",
    "run_parameter",
    "tag_authorized",
]

PACKAGE_NAME = "amincustoms-control-tower"
_RUN_PARAMETERS = Path("docs") / "decisions" / "run-parameters.md"


def project_version(root: Path) -> str:
    """Return ``[project].version`` from ``pyproject.toml``."""
    data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    project = data.get("project")
    if not isinstance(project, dict):
        raise ValueError("pyproject.toml has no [project] table")
    version = project.get("version")
    if not isinstance(version, str) or not version:
        raise ValueError("pyproject.toml has no project version")
    return version


def run_parameter(root: Path, key: str) -> str | None:
    """Return the value of the run-parameter line ``<key>: <value>``, if any."""
    prefix = f"{key}:"
    path = root / _RUN_PARAMETERS
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(prefix):
            return line[len(prefix) :].strip()
    return None


def release_month(root: Path) -> str:
    """Return the release month named in the run parameters (``Month YYYY``)."""
    month = run_parameter(root, "release month")
    if not month:
        raise ValueError("run parameters name no release month")
    return month


def tag_authorized(root: Path) -> bool:
    """Return True only when the run parameters say ``tag: authorized``."""
    return run_parameter(root, "tag") == "authorized"
