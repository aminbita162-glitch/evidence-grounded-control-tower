"""Regression test: the uv.lock normalizer strips the root package version.

Test IDs: T-SAU-0251.
Covers: a version bump of the project package in uv.lock leaves the production
tree hash unchanged, while a version change of any other locked package still
changes it.

Spec: P29-T01 (production tree hash); P32-T01 (version bump); P32-T04 (binding).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.audit import _uv_lock_normalized, compute_tree_hash

_LOCK_TEMPLATE = """version = 1
requires-python = ">=3.14, <3.15"

[[package]]
name = "alembic"
version = "{dep_version}"
source = {{ registry = "https://pypi.org/simple" }}

[[package]]
name = "amincustoms-control-tower"
version = "{root_version}"
source = {{ editable = "." }}
dependencies = [
    {{ name = "alembic" }},
]
"""


def _write_tree(root: Path, *, root_version: str, dep_version: str) -> str:
    (root / "kernel").mkdir(parents=True, exist_ok=True)
    (root / "kernel" / "mod.py").write_text("x = 1\n", encoding="utf-8")
    lock = _LOCK_TEMPLATE.format(root_version=root_version, dep_version=dep_version)
    (root / "uv.lock").write_text(lock, encoding="utf-8")
    return compute_tree_hash(root)


# ---------------------------------------------------------------------------
# T-SAU-0251 — Root package version bump does not change the tree hash
# ---------------------------------------------------------------------------
# id: T-SAU-0251
# title: Root package version bump does not change the tree hash
# purpose: Regression test for the uv.lock normalizer project-name match
# level: fast
# requirement: P32-T01
# input: two uv.lock files that differ only in the amincustoms-control-tower version
# expected: equal tree hashes; a dependency version change still changes the hash
# risk: the release version bump breaks the audit tree-hash binding
# capability: none


@pytest.mark.fast
def test_t_sau_0251_root_version_ignored(tmp_path: Path) -> None:
    """The root package version line is ignored; other versions are not."""
    base = _write_tree(tmp_path / "a", root_version="0.0.0", dep_version="1.20.1")
    bumped = _write_tree(tmp_path / "b", root_version="1.0.0", dep_version="1.20.1")
    other = _write_tree(tmp_path / "c", root_version="0.0.0", dep_version="1.20.2")
    assert base == bumped
    assert base != other

    lock = _LOCK_TEMPLATE.format(root_version="1.0.0", dep_version="1.20.1")
    normalized = _uv_lock_normalized(lock.encode("utf-8")).decode("utf-8")
    assert 'version = "1.0.0"' not in normalized
    assert 'version = "1.20.1"' in normalized
