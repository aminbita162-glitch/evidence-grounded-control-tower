"""Tests T-DOCS-0171 to T-DOCS-0176: residual-risk report (P31-T06).

Spec: Part 7 section 7.2; P31-T06.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from tools.docs.links import check_links
from tools.docs.residual import (
    INDEX,
    REPORT,
    acceptance_records,
    check,
    compliance_hits,
    render_index,
    render_report,
    validate_acceptances,
)

REPO = Path(__file__).resolve().parents[2]
REGISTERS = ("product-risks", "project-risks", "ai-model-risks", "data-legal-risks")


def _records(name: str) -> list[dict[str, object]]:
    path = REPO / "risk-management" / "registers" / f"{name}.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return [r for r in data["records"] if isinstance(r, dict)]


def _report() -> str:
    return (REPO / REPORT).read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# T-DOCS-0171
# ---------------------------------------------------------------------------
# id: T-DOCS-0171
# title: The residual-risk report equals its regeneration from the register
# purpose: The committed report and index equal the output of the P01 tool functions.
# level: fast
# requirement: P31-T06
# input: risk-management/reports/
# expected: byte equality and a clean check
# risk: residual risks hidden from readers
# capability: none
@pytest.mark.fast
def test_T_DOCS_0171_report_regenerates() -> None:
    """T-DOCS-0171: The residual-risk report equals its regeneration from the register."""
    assert _report() == render_report(REPO)
    assert (REPO / INDEX).read_text(encoding="utf-8") == render_index()
    assert check(REPO) == []


# ---------------------------------------------------------------------------
# T-DOCS-0172
# ---------------------------------------------------------------------------
# id: T-DOCS-0172
# title: Every register risk appears with its residual score
# purpose: The report has one row per risk with residual likelihood, severity and score.
# level: fast
# requirement: P31-T06
# input: the four risk registers
# expected: one matching row per risk
# risk: residual risks hidden from readers
# capability: none
@pytest.mark.fast
def test_T_DOCS_0172_every_risk_with_score() -> None:
    """T-DOCS-0172: Every register risk appears with its residual score."""
    text = _report()
    total = 0
    for name in REGISTERS:
        for record in _records(name):
            total += 1
            likelihood = int(str(record["residual_likelihood"]))
            severity = int(str(record["residual_severity"]))
            row = f"| {record['id']} | {record['title']} |"
            assert row in text, record["id"]
            assert (
                f"| {likelihood}x{severity} | {likelihood * severity} |"
                in text.split(row, 1)[1].split("\n", 1)[0]
            )
    section = text.split("## Risks by residual score", 1)[1].split("## Controls", 1)[0]
    assert section.count("\n| RSK-") == total


# ---------------------------------------------------------------------------
# T-DOCS-0173
# ---------------------------------------------------------------------------
# id: T-DOCS-0173
# title: Every control appears with its lifecycle and tests
# purpose: Controls list their lifecycle status and verifying test ids from the catalogue.
# level: fast
# requirement: P31-T06
# input: risk-management/controls/catalogue.yaml
# expected: one matching row per control
# risk: RSK-J-01
# capability: none
@pytest.mark.fast
def test_T_DOCS_0173_controls_with_tests() -> None:
    """T-DOCS-0173: Every control appears with its lifecycle and tests."""
    text = _report()
    catalogue = yaml.safe_load(
        (REPO / "risk-management/controls/catalogue.yaml").read_text(encoding="utf-8")
    )
    for control in catalogue["records"]:
        row = f"| {control['id']} | {control['title']} | {control['lifecycle_status']} |"
        assert row in text, control["id"]
        for test_id in control.get("verifying_test_ids") or []:
            assert test_id in text.split(row, 1)[1].split("\n", 1)[0], (control["id"], test_id)


# ---------------------------------------------------------------------------
# T-DOCS-0174
# ---------------------------------------------------------------------------
# id: T-DOCS-0174
# title: An accepted risk without a decision id fails
# purpose: An acceptance record that names no owner decision is reported.
# level: fast
# requirement: P31-T06
# input: two acceptance records, one without decision_id
# expected: one error naming the risk
# risk: residual risks hidden from readers
# capability: none
@pytest.mark.fast
def test_T_DOCS_0174_acceptance_without_decision_fails() -> None:
    """T-DOCS-0174: An accepted risk without a decision id fails."""
    records: list[dict[str, object]] = [
        {"id": "ACC-001", "risk_id": "RSK-P-01", "decision_id": "D-35"},
        {"id": "ACC-002", "risk_id": "RSK-P-02", "decision_id": ""},
    ]
    errors = validate_acceptances(records)
    assert errors == ["accepted risk RSK-P-02 has no owner decision id"]
    assert validate_acceptances(acceptance_records(REPO)) == []


# ---------------------------------------------------------------------------
# T-DOCS-0175
# ---------------------------------------------------------------------------
# id: T-DOCS-0175
# title: The compliance-claim scan finds nothing
# purpose: Report, index and security summary hold no listed phrase; a seed is found.
# level: fast
# requirement: P31-T06
# input: report, index, docs/security.md and a seeded sentence
# expected: no hit; one hit for the seed
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0175_compliance_scan_clean() -> None:
    """T-DOCS-0175: The compliance-claim scan finds nothing."""
    for path in (REPO / REPORT, REPO / INDEX, REPO / "docs" / "security.md"):
        assert compliance_hits(path.read_text(encoding="utf-8")) == [], path.name
    assert compliance_hits("The product is compliant with the code.") == ["compliant with"]


# ---------------------------------------------------------------------------
# T-DOCS-0176
# ---------------------------------------------------------------------------
# id: T-DOCS-0176
# title: The report is linked from the README and the guide
# purpose: README and usage guide link the residual-risk report; links resolve.
# level: fast
# requirement: P31-T06
# input: README.md, docs/guide/usage-guide.md
# expected: a resolving link in each
# risk: residual risks hidden from readers
# capability: none
@pytest.mark.fast
def test_T_DOCS_0176_report_linked() -> None:
    """T-DOCS-0176: The report is linked from the README and the guide."""
    for path, target in (
        (REPO / "README.md", "risk-management/reports/residual-risk.md"),
        (REPO / "docs/guide/usage-guide.md", "../../risk-management/reports/residual-risk.md"),
    ):
        text = path.read_text(encoding="utf-8")
        assert f"]({target})" in text, path.name
        assert not [e for e in check_links(path, REPO) if "residual-risk" in e]
