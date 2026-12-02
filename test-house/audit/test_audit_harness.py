"""Audit harness tests (P29-T01).

Test IDs: T-SAU-0001 to T-SAU-0012.
Tests the finding register, report generator, production tree-hash binder,
and the audit gate.

Spec: Part 7 §7.3; P29-T01.
"""

from __future__ import annotations

from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# T-SAU-0001 — Register round-trip
# ---------------------------------------------------------------------------
# id: T-SAU-0001
# title: Register round-trip
# purpose: Register saves and loads correctly
# level: fast
# requirement: P29-T01
# input: an empty register
# expected: loaded findings match saved
# risk: data loss
# capability: none


@pytest.mark.fast
def test_t_sau_0001_register_round_trip(tmp_path: Path) -> None:
    """Register round-trip preserves findings."""
    from tools.audit import Finding, load_register, save_register

    reg = tmp_path / "reg.json"
    findings = [
        Finding(
            id="SEC-F-0001",
            area="crypto",
            severity="LOW",
            evidence="pytest -q (exit 0)",
            status="OPEN",
        )
    ]
    save_register(reg, findings)
    loaded = load_register(reg)
    assert len(loaded) == 1
    assert loaded[0].id == "SEC-F-0001"
    assert loaded[0].severity == "LOW"


# ---------------------------------------------------------------------------
# T-SAU-0002 — Tree hash stable
# ---------------------------------------------------------------------------
# id: T-SAU-0002
# title: Tree hash stable
# purpose: Tree hash is deterministic for same files
# level: fast
# requirement: P29-T01
# input: production directories
# expected: same hash twice
# risk: non-deterministic hash
# capability: none


@pytest.mark.fast
def test_t_sau_0002_tree_hash_stable() -> None:
    """Tree hash is stable across calls."""
    from tools.audit import compute_tree_hash

    h1 = compute_tree_hash(Path.cwd())
    h2 = compute_tree_hash(Path.cwd())
    assert h1 == h2
    assert len(h1) == 64


# ---------------------------------------------------------------------------
# T-SAU-0003 — Tree hash changes on edit
# ---------------------------------------------------------------------------
# id: T-SAU-0003
# title: Tree hash changes on edit
# purpose: One-byte edit changes tree hash
# level: fast
# requirement: P29-T01
# input: a production file edited
# expected: hash differs
# risk: stale binding
# capability: none


@pytest.mark.fast
def test_t_sau_0003_tree_hash_changes_on_edit(tmp_path: Path) -> None:
    """One-byte edit in a production file changes the tree hash."""
    from tools.audit import compute_tree_hash

    d = tmp_path / "kernel"
    d.mkdir()
    f = d / "test_mod.py"
    f.write_text("x = 1\n")
    h1 = compute_tree_hash(tmp_path)
    f.write_text("x = 2\n")
    h2 = compute_tree_hash(tmp_path)
    assert h1 != h2


# ---------------------------------------------------------------------------
# T-SAU-0004 — Tree hash stable on reorder
# ---------------------------------------------------------------------------
# id: T-SAU-0004
# title: Tree hash stable on reorder
# purpose: File creation order does not affect hash
# level: fast
# requirement: P29-T01
# input: files created in different order
# expected: same hash
# risk: order-dependent hash
# capability: none


@pytest.mark.fast
def test_t_sau_0004_tree_hash_stable_reorder(tmp_path: Path) -> None:
    """Tree hash is stable under file creation reordering."""
    from tools.audit import compute_tree_hash

    # Directory 1: create z.py first, then a.py
    d1 = tmp_path / "d1"
    d1.mkdir()
    (d1 / "kernel").mkdir()
    (d1 / "kernel" / "z.py").write_text("z = 1\n")
    (d1 / "kernel" / "a.py").write_text("a = 1\n")
    h1 = compute_tree_hash(d1)

    # Directory 2: create a.py first, then z.py (reversed order)
    d2 = tmp_path / "d2"
    d2.mkdir()
    (d2 / "kernel").mkdir()
    (d2 / "kernel" / "a.py").write_text("a = 1\n")
    (d2 / "kernel" / "z.py").write_text("z = 1\n")
    h2 = compute_tree_hash(d2)
    assert h1 == h2


# ---------------------------------------------------------------------------
# T-SAU-0005 — Report generated
# ---------------------------------------------------------------------------
# id: T-SAU-0005
# title: Report generated
# purpose: Report contains posture and tree hash
# level: fast
# requirement: P29-T01
# input: findings and tree hash
# expected: report markdown with required fields
# risk: incomplete report
# capability: none


@pytest.mark.fast
def test_t_sau_0005_report_generated() -> None:
    """Report generator produces markdown with posture and tree hash."""
    from tools.audit import AUDITOR_POSTURE, Finding, generate_report

    findings = [
        Finding(
            id="SEC-F-0001",
            area="web",
            severity="INFO",
            evidence="pytest -q (exit 0)",
            status="INFO",
        )
    ]
    report = generate_report(findings, "abc123")
    assert "Security Audit Report" in report
    assert AUDITOR_POSTURE in report
    assert "abc123" in report


# ---------------------------------------------------------------------------
# T-SAU-0006 — Gate passes clean
# ---------------------------------------------------------------------------
# id: T-SAU-0006
# title: Gate passes clean
# purpose: Gate passes with no open medium+ findings
# level: fast
# requirement: P29-T01
# input: a clean register
# expected: exit 0
# risk: false positive
# capability: none


@pytest.mark.fast
def test_t_sau_0006_gate_passes_clean(tmp_path: Path) -> None:
    """Audit gate passes with a clean register (all FIXED, evidence present)."""
    import json

    from tools.gate.gates.audit import check_register

    reg = tmp_path / "reg.json"
    reg.write_text(
        json.dumps(
            {
                "tree_hash": "abc",
                "findings": [
                    {
                        "id": "F1",
                        "area": "web",
                        "severity": "LOW",
                        "evidence": "pytest exit 0",
                        "status": "FIXED",
                        "fix_commit": "abc123",
                    }
                ],
            }
        )
    )
    ok, msgs = check_register(reg, "abc")
    assert ok, msgs


# ---------------------------------------------------------------------------
# T-SAU-0007 — Gate fails no evidence
# ---------------------------------------------------------------------------
# id: T-SAU-0007
# title: Gate fails no evidence
# purpose: Gate fails when finding has no evidence
# level: fast
# requirement: P29-T01
# input: a finding without evidence
# expected: exit 1
# risk: unevidenced finding
# capability: none


@pytest.mark.fast
def test_t_sau_0007_gate_fails_no_evidence(tmp_path: Path) -> None:
    """Audit gate fails on a finding without evidence."""
    import json

    from tools.gate.gates.audit import check_register

    reg = tmp_path / "reg.json"
    reg.write_text(
        json.dumps(
            {
                "tree_hash": "abc",
                "findings": [
                    {
                        "id": "F1",
                        "area": "web",
                        "severity": "LOW",
                        "evidence": "",
                        "status": "FIXED",
                        "fix_commit": "abc123",
                    }
                ],
            }
        )
    )
    ok, msgs = check_register(reg, "abc")
    assert not ok
    assert any("no evidence" in m for m in msgs)


# ---------------------------------------------------------------------------
# T-SAU-0008 — Gate fails open medium
# ---------------------------------------------------------------------------
# id: T-SAU-0008
# title: Gate fails open medium
# purpose: Gate fails on OPEN MEDIUM+ finding
# level: fast
# requirement: P29-T01
# input: an open MEDIUM finding
# expected: exit 1
# risk: unresolved finding
# capability: none


@pytest.mark.fast
def test_t_sau_0008_gate_fails_open_medium(tmp_path: Path) -> None:
    """Audit gate fails on an OPEN finding with severity MEDIUM or above."""
    import json

    from tools.gate.gates.audit import check_register

    reg = tmp_path / "reg.json"
    reg.write_text(
        json.dumps(
            {
                "tree_hash": "abc",
                "findings": [
                    {
                        "id": "F1",
                        "area": "web",
                        "severity": "MEDIUM",
                        "evidence": "pytest exit 1",
                        "status": "OPEN",
                    }
                ],
            }
        )
    )
    ok, msgs = check_register(reg, "abc")
    assert not ok
    assert any("OPEN" in m and "MEDIUM" in m for m in msgs)


# ---------------------------------------------------------------------------
# T-SAU-0009 — Gate fails accepted no decision
# ---------------------------------------------------------------------------
# id: T-SAU-0009
# title: Gate fails accepted no decision
# purpose: ACCEPTED without owner decision fails
# level: fast
# requirement: P29-T01
# input: an accepted finding without owner decision
# expected: exit 1
# risk: self-acceptance
# capability: none


@pytest.mark.fast
def test_t_sau_0009_gate_fails_accepted_no_decision(tmp_path: Path) -> None:
    """Audit gate fails on ACCEPTED finding without owner decision."""
    import json

    from tools.gate.gates.audit import check_register

    reg = tmp_path / "reg.json"
    reg.write_text(
        json.dumps(
            {
                "tree_hash": "abc",
                "findings": [
                    {
                        "id": "F1",
                        "area": "web",
                        "severity": "HIGH",
                        "evidence": "pytest exit 0",
                        "status": "ACCEPTED",
                    }
                ],
            }
        )
    )
    ok, msgs = check_register(reg, "abc")
    assert not ok
    assert any("owner decision" in m for m in msgs)


# ---------------------------------------------------------------------------
# T-SAU-0010 — Gate fails stale stamp
# ---------------------------------------------------------------------------
# id: T-SAU-0010
# title: Gate fails stale stamp
# purpose: Stale tree-hash stamp fails the gate
# level: fast
# requirement: P29-T01
# input: a register with wrong tree hash
# expected: exit 1
# risk: stale binding
# capability: none


@pytest.mark.fast
def test_t_sau_0010_gate_fails_stale_stamp(tmp_path: Path) -> None:
    """Audit gate fails when tree-hash stamp differs from current."""
    import json

    from tools.gate.gates.audit import check_register

    reg = tmp_path / "reg.json"
    reg.write_text(
        json.dumps(
            {
                "tree_hash": "stale_hash",
                "findings": [
                    {
                        "id": "F1",
                        "area": "web",
                        "severity": "LOW",
                        "evidence": "pytest exit 0",
                        "status": "INFO",
                    }
                ],
            }
        )
    )
    ok, msgs = check_register(reg, "current_hash")
    assert not ok
    assert any("tree-hash" in m for m in msgs)


# ---------------------------------------------------------------------------
# T-SAU-0011 — Report reproducible
# ---------------------------------------------------------------------------
# id: T-SAU-0011
# title: Report reproducible
# purpose: Report is reproducible from the same register
# level: fast
# requirement: P29-T01
# input: same register twice
# expected: identical reports
# risk: non-reproducible report
# capability: none


@pytest.mark.fast
def test_t_sau_0011_report_reproducible() -> None:
    """Report is reproducible from the same register."""
    from tools.audit import Finding, generate_report

    findings = [
        Finding(
            id="SEC-F-0001", area="web", severity="LOW", evidence="pytest exit 0", status="INFO"
        )
    ]
    r1 = generate_report(findings, "hash123")
    r2 = generate_report(findings, "hash123")
    assert r1 == r2


# ---------------------------------------------------------------------------
# T-SAU-0012 — Severity rank
# ---------------------------------------------------------------------------
# id: T-SAU-0012
# title: Severity rank
# purpose: Severity ordering is correct
# level: fast
# requirement: P29-T01
# input: severity labels
# expected: CRITICAL > HIGH > MEDIUM > LOW > INFO
# risk: wrong severity
# capability: none


@pytest.mark.fast
def test_t_sau_0012_severity_rank() -> None:
    """Severity rank ordering is correct."""
    from tools.audit import severity_rank

    assert severity_rank("CRITICAL") > severity_rank("HIGH")
    assert severity_rank("HIGH") > severity_rank("MEDIUM")
    assert severity_rank("MEDIUM") > severity_rank("LOW")
    assert severity_rank("LOW") > severity_rank("INFO")
