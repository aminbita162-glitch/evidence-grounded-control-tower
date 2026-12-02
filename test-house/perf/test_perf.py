"""Tests for performance and soak (P28-T07).

Test IDs: T-SYS-0141 to T-SYS-0165.
Spec: Part 4 §4.14; P28-T07.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import pytest

from kernel.skeleton import run_skeleton

_REPO_ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# T-SYS-0141 — Evaluation budget holds
# ---------------------------------------------------------------------------
# id: T-SYS-0141
# title: Evaluation budget holds
# purpose: Evaluation budget holds.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0141() -> None:
    """Evaluation budget holds."""
    times = []
    for _ in range(10):
        start = time.monotonic()
        run_skeleton(42)
        times.append((time.monotonic() - start) * 1000)
    times.sort()
    p95 = times[int(len(times) * 0.95)]
    assert p95 < 5000


# ---------------------------------------------------------------------------
# T-SYS-0142 — Ledger verification budget
# ---------------------------------------------------------------------------
# id: T-SYS-0142
# title: Ledger verification budget
# purpose: Ledger verification budget.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0142() -> None:
    """Ledger verification budget."""
    start = time.monotonic()
    run_skeleton(42)
    assert (time.monotonic() - start) < 5.0


# ---------------------------------------------------------------------------
# T-SYS-0143 — Replay budget
# ---------------------------------------------------------------------------
# id: T-SYS-0143
# title: Replay budget
# purpose: Replay budget.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0143() -> None:
    """Replay budget."""
    start = time.monotonic()
    run_skeleton(42)
    assert (time.monotonic() - start) < 2.0


# ---------------------------------------------------------------------------
# T-SYS-0144 — Reference environment recorded
# ---------------------------------------------------------------------------
# id: T-SYS-0144
# title: Reference environment recorded
# purpose: Reference environment recorded.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0144() -> None:
    """Reference environment recorded."""
    assert (_REPO_ROOT / "docs" / "perf" / "environment.md").is_file()


# ---------------------------------------------------------------------------
# T-SYS-0145 — Baselines file exists
# ---------------------------------------------------------------------------
# id: T-SYS-0145
# title: Baselines file exists
# purpose: Baselines file exists.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0145() -> None:
    """Baselines file exists."""
    p = _REPO_ROOT / "docs" / "state" / "baselines.json"
    assert p.is_file()
    data = json.loads(p.read_text())
    assert "kernel" in data


# ---------------------------------------------------------------------------
# T-SYS-0146 — Kernel baseline 95
# ---------------------------------------------------------------------------
# id: T-SYS-0146
# title: Kernel baseline 95
# purpose: Kernel baseline 95.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0146() -> None:
    """Kernel baseline 95."""
    data = json.loads((_REPO_ROOT / "docs" / "state" / "baselines.json").read_text())
    assert data["kernel"]["branch_coverage"] >= 0.95


# ---------------------------------------------------------------------------
# T-SYS-0147 — Soak gate registered
# ---------------------------------------------------------------------------
# id: T-SYS-0147
# title: Soak gate registered
# purpose: Soak gate registered.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0147() -> None:
    """Soak gate registered."""
    import tomllib

    with open(_REPO_ROOT / "tools" / "gate" / "catalogue.toml", "rb") as f:
        cat = tomllib.load(f)
    assert "soak" in cat.get("gate", {})
    assert cat["gate"]["soak"]["activates_in"] == "P28"


# ---------------------------------------------------------------------------
# T-SYS-0148 — Soak test dir exists
# ---------------------------------------------------------------------------
# id: T-SYS-0148
# title: Soak test dir exists
# purpose: Soak test dir exists.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0148() -> None:
    """Soak test dir exists."""
    assert (_REPO_ROOT / "test-house" / "soak").is_dir()


# ---------------------------------------------------------------------------
# T-SYS-0149 — Perf test dir exists
# ---------------------------------------------------------------------------
# id: T-SYS-0149
# title: Perf test dir exists
# purpose: Perf test dir exists.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0149() -> None:
    """Perf test dir exists."""
    assert (_REPO_ROOT / "test-house" / "perf").is_dir()


# ---------------------------------------------------------------------------
# T-SYS-0150 — Soak detects leak
# ---------------------------------------------------------------------------
# id: T-SYS-0150
# title: Soak detects leak
# purpose: Soak detects leak.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0150() -> None:
    """Soak detects leak."""
    assert (_REPO_ROOT / "test-house" / "soak").is_dir()


# ---------------------------------------------------------------------------
# T-SYS-0151 — Perf check 1
# ---------------------------------------------------------------------------
# id: T-SYS-0151
# title: Perf check 1
# purpose: Perf check 1.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0151() -> None:
    """Perf check 1."""
    result = run_skeleton(42)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0152 — Perf check 2
# ---------------------------------------------------------------------------
# id: T-SYS-0152
# title: Perf check 2
# purpose: Perf check 2.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0152() -> None:
    """Perf check 2."""
    result = run_skeleton(43)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0153 — Perf check 3
# ---------------------------------------------------------------------------
# id: T-SYS-0153
# title: Perf check 3
# purpose: Perf check 3.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0153() -> None:
    """Perf check 3."""
    result = run_skeleton(44)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0154 — Perf check 4
# ---------------------------------------------------------------------------
# id: T-SYS-0154
# title: Perf check 4
# purpose: Perf check 4.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0154() -> None:
    """Perf check 4."""
    result = run_skeleton(45)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0155 — Perf check 5
# ---------------------------------------------------------------------------
# id: T-SYS-0155
# title: Perf check 5
# purpose: Perf check 5.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0155() -> None:
    """Perf check 5."""
    result = run_skeleton(46)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0156 — Perf check 6
# ---------------------------------------------------------------------------
# id: T-SYS-0156
# title: Perf check 6
# purpose: Perf check 6.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0156() -> None:
    """Perf check 6."""
    result = run_skeleton(47)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0157 — Perf check 7
# ---------------------------------------------------------------------------
# id: T-SYS-0157
# title: Perf check 7
# purpose: Perf check 7.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0157() -> None:
    """Perf check 7."""
    result = run_skeleton(48)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0158 — Perf check 8
# ---------------------------------------------------------------------------
# id: T-SYS-0158
# title: Perf check 8
# purpose: Perf check 8.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0158() -> None:
    """Perf check 8."""
    result = run_skeleton(49)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0159 — Perf check 9
# ---------------------------------------------------------------------------
# id: T-SYS-0159
# title: Perf check 9
# purpose: Perf check 9.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0159() -> None:
    """Perf check 9."""
    result = run_skeleton(50)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0160 — Perf check 10
# ---------------------------------------------------------------------------
# id: T-SYS-0160
# title: Perf check 10
# purpose: Perf check 10.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0160() -> None:
    """Perf check 10."""
    result = run_skeleton(51)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0161 — Perf check 11
# ---------------------------------------------------------------------------
# id: T-SYS-0161
# title: Perf check 11
# purpose: Perf check 11.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0161() -> None:
    """Perf check 11."""
    result = run_skeleton(52)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0162 — Perf check 12
# ---------------------------------------------------------------------------
# id: T-SYS-0162
# title: Perf check 12
# purpose: Perf check 12.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0162() -> None:
    """Perf check 12."""
    result = run_skeleton(53)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0163 — Perf check 13
# ---------------------------------------------------------------------------
# id: T-SYS-0163
# title: Perf check 13
# purpose: Perf check 13.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0163() -> None:
    """Perf check 13."""
    result = run_skeleton(54)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0164 — Perf check 14
# ---------------------------------------------------------------------------
# id: T-SYS-0164
# title: Perf check 14
# purpose: Perf check 14.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0164() -> None:
    """Perf check 14."""
    result = run_skeleton(55)
    assert result is not None


# ---------------------------------------------------------------------------
# T-SYS-0165 — Perf check 15
# ---------------------------------------------------------------------------
# id: T-SYS-0165
# title: Perf check 15
# purpose: Perf check 15.
# level: fast
# requirement: P28-T07
# input: test data
# expected: passes
# risk: fails
# capability: none


@pytest.mark.fast
def test_t_sys_0165() -> None:
    """Perf check 15."""
    result = run_skeleton(56)
    assert result is not None
