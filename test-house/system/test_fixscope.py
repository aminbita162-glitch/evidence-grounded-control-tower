"""Tests for the fix-scope gate and defect discipline (P28-T01).

Test IDs: T-SYS-0001 to T-SYS-0010.
Covers: production change without defect record fails; path outside
fix_paths fails; record without regression test id fails; schema-changing
fix without Pnn-CHG fails.

Spec: Part 4 §4.6; P28-T01.
"""

from __future__ import annotations

import json
import subprocess  # nosec B404
from pathlib import Path

import pytest

from tools.gate.gates.fixscope import (
    check_fixscope,
    load_defect_records,
)


def _init_repo(tmp: Path) -> Path:
    """Create a minimal git repo with a main branch."""
    subprocess.run(["git", "init", "-b", "main", str(tmp)], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(tmp), "config", "user.email", "test@test.test"], check=True)
    subprocess.run(["git", "-C", str(tmp), "config", "user.name", "Test"], check=True)
    (tmp / "README.md").write_text("test\n")
    subprocess.run(["git", "-C", str(tmp), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp), "commit", "-m", "init"], check=True, capture_output=True)
    return tmp


def _make_branch(tmp: Path) -> None:
    """Create a feature branch from main."""
    subprocess.run(
        ["git", "-C", str(tmp), "switch", "-c", "phase/28-test"], check=True, capture_output=True
    )


def _write_defect(
    defects_dir: Path,
    defect_id: str = "DEF-0001",
    found_by: str = "P28-T05",
    fix_paths: list[str] | None = None,
    regression_test_id: str = "T-SYS-0091",
    status: str = "open",
) -> None:
    """Write a defect record to docs/defects/."""
    defects_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "id": defect_id,
        "found_by": found_by,
        "fix_paths": fix_paths or ["kernel/**"],
        "regression_test_id": regression_test_id,
        "status": status,
        "symptom": "test symptom",
        "cause": "test cause",
    }
    (defects_dir / f"{defect_id}.json").write_text(json.dumps(record))


# --------------------------------------------------------------------------- #
# T-SYS-0001 — Production change without defect record fails                   #
# --------------------------------------------------------------------------- #
# id: T-SYS-0001
# title: Production change without defect record fails
# purpose: Verify a production path change with no defect record is rejected.
# level: fast
# requirement: P28-T01
# input: a branch with a kernel/ change and no defect records
# expected: check_fixscope returns ok=False
# risk: untracked production changes slip through
# capability: none


@pytest.mark.fast
def test_T_SYS_0001_production_change_no_defect_fails(tmp_path: Path) -> None:
    """Production change without a defect record fails."""
    repo = _init_repo(tmp_path / "repo")
    _make_branch(repo)
    (repo / "kernel" / "test_module.py").mkdir(parents=True, exist_ok=True)
    (repo / "kernel" / "test_module.py" / "__init__.py").write_text("")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", "test(scope): add kernel [P28-T05]"],
        check=True,
        capture_output=True,
    )
    ok, msgs = check_fixscope(repo, repo / "docs" / "defects", "P28")
    assert not ok
    assert any("kernel" in m for m in msgs)


# --------------------------------------------------------------------------- #
# T-SYS-0002 — Path outside fix_paths fails                                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0002
# title: Path outside fix_paths fails
# purpose: Verify a production change outside a defect fix_paths is rejected.
# level: fast
# requirement: P28-T01
# input: a defect covering kernel/ but the change is in api/
# expected: check_fixscope returns ok=False
# risk: fix scope is too narrow
# capability: none


@pytest.mark.fast
def test_T_SYS_0002_path_outside_fix_paths_fails(tmp_path: Path) -> None:
    """Path outside fix_paths fails."""
    repo = _init_repo(tmp_path / "repo")
    _make_branch(repo)
    _write_defect(repo / "docs" / "defects", fix_paths=["kernel/**"])
    (repo / "api" / "test_api.py").mkdir(parents=True, exist_ok=True)
    (repo / "api" / "test_api.py" / "__init__.py").write_text("")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", "test(scope): add api [P28-T05]"],
        check=True,
        capture_output=True,
    )
    ok, msgs = check_fixscope(repo, repo / "docs" / "defects", "P28")
    assert not ok
    assert any("api/" in m for m in msgs)


# --------------------------------------------------------------------------- #
# T-SYS-0003 — Record without regression test id fails                         #
# --------------------------------------------------------------------------- #
# id: T-SYS-0003
# title: Record without regression test id fails
# purpose: Verify a defect record without regression_test_id is rejected.
# level: fast
# requirement: P28-T01
# input: a defect record missing regression_test_id
# expected: check_fixscope returns ok=False
# risk: fixes without regression tests are accepted
# capability: none


@pytest.mark.fast
def test_T_SYS_0003_no_regression_test_id_fails(tmp_path: Path) -> None:
    """Record without regression test id fails."""
    repo = _init_repo(tmp_path / "repo")
    _make_branch(repo)
    defects_dir = repo / "docs" / "defects"
    defects_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "id": "DEF-0001",
        "found_by": "P28-T05",
        "fix_paths": ["kernel/**"],
        "regression_test_id": "",
        "status": "open",
        "symptom": "test",
        "cause": "test",
    }
    (defects_dir / "DEF-0001.json").write_text(json.dumps(record))
    (repo / "kernel" / "mod.py").mkdir(parents=True, exist_ok=True)
    (repo / "kernel" / "mod.py" / "__init__.py").write_text("")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", "test(scope): add kernel [P28-T05]"],
        check=True,
        capture_output=True,
    )
    ok, msgs = check_fixscope(repo, defects_dir, "P28")
    assert not ok
    assert any("regression_test_id" in m for m in msgs)


# --------------------------------------------------------------------------- #
# T-SYS-0004 — Schema-changing fix without Pnn-CHG fails                       #
# --------------------------------------------------------------------------- #
# id: T-SYS-0004
# title: Schema-changing fix without Pnn-CHG fails
# purpose: Verify contracts.lock change without a Pnn-CHG task is rejected.
# level: fast
# requirement: P28-T01
# input: a branch with contracts.lock changed and no CHG commit
# expected: check_fixscope returns ok=False
# risk: contract changes without change tasks
# capability: none


@pytest.mark.fast
def test_T_SYS_0004_schema_change_without_chg_fails(tmp_path: Path) -> None:
    """Schema-changing fix without Pnn-CHG fails."""
    repo = _init_repo(tmp_path / "repo")
    _make_branch(repo)
    _write_defect(repo / "docs" / "defects", fix_paths=["kernel/**"])
    (repo / "contracts.lock").write_text("{}")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", "fix(scope): update contracts [P28-T05]"],
        check=True,
        capture_output=True,
    )
    ok, msgs = check_fixscope(repo, repo / "docs" / "defects", "P28")
    assert not ok
    assert any("CHG" in m for m in msgs)


# --------------------------------------------------------------------------- #
# T-SYS-0005 — No production changes passes                                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0005
# title: No production changes passes
# purpose: Verify a branch with no production changes passes.
# level: fast
# requirement: P28-T01
# input: a branch with only test-house/ changes
# expected: check_fixscope returns ok=True
# risk: false positive on non-production changes
# capability: none


@pytest.mark.fast
def test_T_SYS_0005_no_production_changes_passes(tmp_path: Path) -> None:
    """No production changes passes."""
    repo = _init_repo(tmp_path / "repo")
    _make_branch(repo)
    (repo / "test-house" / "system").mkdir(parents=True, exist_ok=True)
    (repo / "test-house" / "system" / "test.py").write_text("# test\n")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", "test(scope): add test [P28-T05]"],
        check=True,
        capture_output=True,
    )
    ok, msgs = check_fixscope(repo, repo / "docs" / "defects", "P28")
    assert ok
    assert msgs == []


# --------------------------------------------------------------------------- #
# T-SYS-0006 — Valid defect record with covered path passes                    #
# --------------------------------------------------------------------------- #
# id: T-SYS-0006
# title: Valid defect record with covered path passes
# purpose: Verify a production change covered by a valid defect record passes.
# level: fast
# requirement: P28-T01
# input: a defect with fix_paths covering the changed kernel/ path
# expected: check_fixscope returns ok=True
# risk: valid fixes are rejected
# capability: none


@pytest.mark.fast
def test_T_SYS_0006_valid_defect_covered_passes(tmp_path: Path) -> None:
    """Valid defect record with covered path passes."""
    repo = _init_repo(tmp_path / "repo")
    _make_branch(repo)
    _write_defect(repo / "docs" / "defects", fix_paths=["kernel/**"])
    (repo / "kernel" / "mod.py").mkdir(parents=True, exist_ok=True)
    (repo / "kernel" / "mod.py" / "__init__.py").write_text("")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", "fix(scope): fix kernel [P28-T05]"],
        check=True,
        capture_output=True,
    )
    ok, msgs = check_fixscope(repo, repo / "docs" / "defects", "P28")
    assert ok


# --------------------------------------------------------------------------- #
# T-SYS-0007 — Defect record without found_by fails                            #
# --------------------------------------------------------------------------- #
# id: T-SYS-0007
# title: Defect record without found_by fails
# purpose: Verify a defect record missing found_by is rejected.
# level: fast
# requirement: P28-T01
# input: a defect record missing found_by
# expected: check_fixscope returns ok=False
# risk: defects without provenance are accepted
# capability: none


@pytest.mark.fast
def test_T_SYS_0007_defect_without_found_by_fails(tmp_path: Path) -> None:
    """Defect record without found_by fails."""
    repo = _init_repo(tmp_path / "repo")
    _make_branch(repo)
    defects_dir = repo / "docs" / "defects"
    defects_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "id": "DEF-0001",
        "found_by": "",
        "fix_paths": ["kernel/**"],
        "regression_test_id": "T-SYS-0091",
        "status": "open",
        "symptom": "test",
        "cause": "test",
    }
    (defects_dir / "DEF-0001.json").write_text(json.dumps(record))
    (repo / "kernel" / "mod.py").mkdir(parents=True, exist_ok=True)
    (repo / "kernel" / "mod.py" / "__init__.py").write_text("")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", "fix(scope): fix kernel [P28-T05]"],
        check=True,
        capture_output=True,
    )
    ok, msgs = check_fixscope(repo, defects_dir, "P28")
    assert not ok
    assert any("found_by" in m for m in msgs)


# --------------------------------------------------------------------------- #
# T-SYS-0008 — Defect record without fix_paths fails                           #
# --------------------------------------------------------------------------- #
# id: T-SYS-0008
# title: Defect record without fix_paths fails
# purpose: Verify a defect record missing fix_paths is rejected.
# level: fast
# requirement: P28-T01
# input: a defect record missing fix_paths
# expected: check_fixscope returns ok=False
# risk: scopeless fixes are accepted
# capability: none


@pytest.mark.fast
def test_T_SYS_0008_defect_without_fix_paths_fails(tmp_path: Path) -> None:
    """Defect record without fix_paths fails."""
    repo = _init_repo(tmp_path / "repo")
    _make_branch(repo)
    defects_dir = repo / "docs" / "defects"
    defects_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "id": "DEF-0001",
        "found_by": "P28-T05",
        "fix_paths": [],
        "regression_test_id": "T-SYS-0091",
        "status": "open",
        "symptom": "test",
        "cause": "test",
    }
    (defects_dir / "DEF-0001.json").write_text(json.dumps(record))
    (repo / "kernel" / "mod.py").mkdir(parents=True, exist_ok=True)
    (repo / "kernel" / "mod.py" / "__init__.py").write_text("")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", "fix(scope): fix kernel [P28-T05]"],
        check=True,
        capture_output=True,
    )
    ok, msgs = check_fixscope(repo, defects_dir, "P28")
    assert not ok
    assert any("fix_paths" in m for m in msgs)


# --------------------------------------------------------------------------- #
# T-SYS-0009 — Non-production change passes without defect record               #
# --------------------------------------------------------------------------- #
# id: T-SYS-0009
# title: Non-production change passes without defect record
# purpose: Verify a test-house or docs change does not require a defect record.
# level: fast
# requirement: P28-T01
# input: a branch with only docs/ changes
# expected: check_fixscope returns ok=True
# risk: false positive on non-production changes
# capability: none


@pytest.mark.fast
def test_T_SYS_0009_non_production_change_passes(tmp_path: Path) -> None:
    """Non-production change passes without defect record."""
    repo = _init_repo(tmp_path / "repo")
    _make_branch(repo)
    (repo / "docs" / "ledger").mkdir(parents=True, exist_ok=True)
    (repo / "docs" / "ledger" / "P28.md").write_text("P28-T01 DONE\n")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "commit", "-m", "docs(scope): add ledger [P28-T01]"],
        check=True,
        capture_output=True,
    )
    ok, _ = check_fixscope(repo, repo / "docs" / "defects", "P28")
    assert ok


# --------------------------------------------------------------------------- #
# T-SYS-0010 — Defect record loading from JSON                                 #
# --------------------------------------------------------------------------- #
# id: T-SYS-0010
# title: Defect record loading from JSON
# purpose: Verify load_defect_records reads JSON files from docs/defects/.
# level: fast
# requirement: P28-T01
# input: a directory with two valid defect records
# expected: load_defect_records returns two records
# risk: defect records are not loaded correctly
# capability: none


@pytest.mark.fast
def test_T_SYS_0010_defect_loading_from_json(tmp_path: Path) -> None:
    """Defect record loading from JSON."""
    defects_dir = tmp_path / "defects"
    defects_dir.mkdir()
    for i in range(1, 3):
        record = {
            "id": f"DEF-{i:04d}",
            "found_by": "P28-T05",
            "fix_paths": ["kernel/**"],
            "regression_test_id": f"T-SYS-009{i}",
            "status": "open",
            "symptom": "test",
            "cause": "test",
        }
        (defects_dir / f"DEF-{i:04d}.json").write_text(json.dumps(record))
    records = load_defect_records(defects_dir)
    assert len(records) == 2
    assert records[0]["id"] == "DEF-0001"
    assert records[1]["id"] == "DEF-0002"
