"""Tests T-DOCS-0131 to T-DOCS-0145: Operations documents (P31-T03).

Spec: P31-T03.
"""

from __future__ import annotations

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
RUNBOOK_DIR = REPO / "docs" / "runbook"

RUNBOOK_FILES = [
    "RB-OPS-001-incident-response.md",
    "RB-OPS-002-chain-break.md",
    "RB-OPS-003-erasure.md",
    "RB-OPS-004-model-outage.md",
    "RB-OPS-005-budget-breach.md",
    "RB-OPS-006-pack-update.md",
    "RB-OPS-007-security-vuln.md",
    "RB-OPS-008-backup-recovery.md",
]

REQUIRED_RUNBOOK_SECTIONS = [
    "## Trigger",
    "## Owner action",
    "## Steps",
    "## Verification",
    "## Ledger record",
]


# ---------------------------------------------------------------------------
# T-DOCS-0131
# ---------------------------------------------------------------------------
# id: T-DOCS-0131
# title: All runbook skeleton files exist in docs/runbook/
# purpose: Every required runbook is present.
# level: fast
# requirement: P31-T03
# input: docs/runbook/ directory
# expected: All 8 runbook files exist
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize("filename", RUNBOOK_FILES)
def test_T_DOCS_0131_runbook_files_exist(filename: str) -> None:
    """T-DOCS-0131."""
    path = RUNBOOK_DIR / filename
    assert path.is_file(), f"Missing runbook file: {filename}"


# ---------------------------------------------------------------------------
# T-DOCS-0132
# ---------------------------------------------------------------------------
# id: T-DOCS-0132
# title: Every runbook has all required sections
# purpose: Each runbook skeleton includes all required structured sections.
# level: fast
# requirement: P31-T03
# input: docs/runbook/ directory
# expected: Trigger, Owner action, Steps, Verification, Ledger record in every runbook
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize("filename", RUNBOOK_FILES)
def test_T_DOCS_0132_runbook_has_required_sections(filename: str) -> None:
    """T-DOCS-0132."""
    text = (RUNBOOK_DIR / filename).read_text(encoding="utf-8")
    for section in REQUIRED_RUNBOOK_SECTIONS:
        assert section in text, f"{filename} missing section '{section}'"


# ---------------------------------------------------------------------------
# T-DOCS-0133
# ---------------------------------------------------------------------------
# id: T-DOCS-0133
# title: Every runbook has an ID header
# purpose: Runbooks are uniquely identified.
# level: fast
# requirement: P31-T03
# input: docs/runbook/ directory
# expected: Every runbook file contains **ID:** RB-OPS-
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize("filename", RUNBOOK_FILES)
def test_T_DOCS_0133_runbook_has_id(filename: str) -> None:
    """T-DOCS-0133."""
    text = (RUNBOOK_DIR / filename).read_text(encoding="utf-8")
    assert "**ID:** RB-OPS-" in text, f"{filename} missing **ID:** header"


# ---------------------------------------------------------------------------
# T-DOCS-0134
# ---------------------------------------------------------------------------
# id: T-DOCS-0134
# title: Incident response runbook references the evidence ledger
# purpose: The incident runbook links to the evidence mechanism.
# level: fast
# requirement: P31-T03
# input: docs/runbook/RB-OPS-001-incident-response.md
# expected: ledger mentioned in the incident runbook
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0134_incident_runbook_mentions_ledger() -> None:
    """T-DOCS-0134."""
    text = (RUNBOOK_DIR / "RB-OPS-001-incident-response.md").read_text(encoding="utf-8")
    assert "ledger" in text.lower(), "Incident runbook does not mention the evidence ledger"


# ---------------------------------------------------------------------------
# T-DOCS-0135
# ---------------------------------------------------------------------------
# id: T-DOCS-0135
# title: Chain break runbook references verify --structural
# purpose: The chain break runbook gives the correct verification command.
# level: fast
# requirement: P31-T03
# input: docs/runbook/RB-OPS-002-chain-break.md
# expected: verify --structural present in chain break runbook
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0135_chain_break_runbook_mentions_verify() -> None:
    """T-DOCS-0135."""
    text = (RUNBOOK_DIR / "RB-OPS-002-chain-break.md").read_text(encoding="utf-8")
    assert "verify --structural" in text, "Chain break runbook missing 'verify --structural'"


# ---------------------------------------------------------------------------
# T-DOCS-0136
# ---------------------------------------------------------------------------
# id: T-DOCS-0136
# title: Erasure runbook mentions crypto-erasure
# purpose: The erasure runbook describes the correct erasure mechanism.
# level: fast
# requirement: P31-T03
# input: docs/runbook/RB-OPS-003-erasure.md
# expected: crypto-erasure mentioned in erasure runbook
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0136_erasure_runbook_mentions_crypto_erasure() -> None:
    """T-DOCS-0136."""
    text = (RUNBOOK_DIR / "RB-OPS-003-erasure.md").read_text(encoding="utf-8")
    assert "crypto-erasure" in text, "Erasure runbook missing 'crypto-erasure'"


# ---------------------------------------------------------------------------
# T-DOCS-0137
# ---------------------------------------------------------------------------
# id: T-DOCS-0137
# title: Model outage runbook mentions the HELD queue
# purpose: The model outage runbook describes the freeze mechanism.
# level: fast
# requirement: P31-T03
# input: docs/runbook/RB-OPS-004-model-outage.md
# expected: HELD queue mentioned in model outage runbook
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0137_model_outage_runbook_mentions_held_queue() -> None:
    """T-DOCS-0137."""
    text = (RUNBOOK_DIR / "RB-OPS-004-model-outage.md").read_text(encoding="utf-8")
    assert "HELD" in text, "Model outage runbook missing HELD queue reference"


# ---------------------------------------------------------------------------
# T-DOCS-0138
# ---------------------------------------------------------------------------
# id: T-DOCS-0138
# title: Budget breach runbook references K15
# purpose: The budget breach runbook names the governing capability.
# level: fast
# requirement: P31-T03
# input: docs/runbook/RB-OPS-005-budget-breach.md
# expected: K15 mentioned in budget breach runbook
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0138_budget_runbook_references_k15() -> None:
    """T-DOCS-0138."""
    text = (RUNBOOK_DIR / "RB-OPS-005-budget-breach.md").read_text(encoding="utf-8")
    assert "K15" in text, "Budget breach runbook missing K15 reference"


# ---------------------------------------------------------------------------
# T-DOCS-0139
# ---------------------------------------------------------------------------
# id: T-DOCS-0139
# title: Pack update runbook includes a regression test step
# purpose: The pack update runbook requires regression testing before activation.
# level: fast
# requirement: P31-T03
# input: docs/runbook/RB-OPS-006-pack-update.md
# expected: regression test step mentioned
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0139_pack_update_runbook_regression_test() -> None:
    """T-DOCS-0139."""
    text = (RUNBOOK_DIR / "RB-OPS-006-pack-update.md").read_text(encoding="utf-8")
    assert "regression" in text.lower(), "Pack update runbook missing regression test step"


# ---------------------------------------------------------------------------
# T-DOCS-0140
# ---------------------------------------------------------------------------
# id: T-DOCS-0140
# title: Security vuln runbook mentions pip-audit
# purpose: The security runbook covers dependency scanning.
# level: fast
# requirement: P31-T03
# input: docs/runbook/RB-OPS-007-security-vuln.md
# expected: pip-audit mentioned
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0140_security_runbook_mentions_pip_audit() -> None:
    """T-DOCS-0140."""
    text = (RUNBOOK_DIR / "RB-OPS-007-security-vuln.md").read_text(encoding="utf-8")
    assert "pip-audit" in text, "Security vuln runbook missing pip-audit reference"


# ---------------------------------------------------------------------------
# T-DOCS-0141
# ---------------------------------------------------------------------------
# id: T-DOCS-0141
# title: Backup recovery runbook includes verify --structural
# purpose: Recovery runbook requires ledger verification after restore.
# level: fast
# requirement: P31-T03
# input: docs/runbook/RB-OPS-008-backup-recovery.md
# expected: verify --structural present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0141_backup_runbook_mentions_verify() -> None:
    """T-DOCS-0141."""
    text = (RUNBOOK_DIR / "RB-OPS-008-backup-recovery.md").read_text(encoding="utf-8")
    assert "verify --structural" in text, "Backup recovery runbook missing 'verify --structural'"


# ---------------------------------------------------------------------------
# T-DOCS-0142
# ---------------------------------------------------------------------------
# id: T-DOCS-0142
# title: No runbook file is empty
# purpose: Every runbook has substantive content.
# level: fast
# requirement: P31-T03
# input: docs/runbook/ directory
# expected: Every runbook has size > 100 bytes
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize("filename", RUNBOOK_FILES)
def test_T_DOCS_0142_runbook_non_empty(filename: str) -> None:
    """T-DOCS-0142."""
    path = RUNBOOK_DIR / filename
    assert path.stat().st_size > 100, f"Runbook is suspiciously small: {filename}"


# ---------------------------------------------------------------------------
# T-DOCS-0143
# ---------------------------------------------------------------------------
# id: T-DOCS-0143
# title: No runbook contains TODO or placeholder
# purpose: Runbooks are complete skeletons.
# level: fast
# requirement: P31-T03
# input: docs/runbook/ directory
# expected: No TODO, FIXME, or placeholder comment in any runbook
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize("filename", RUNBOOK_FILES)
def test_T_DOCS_0143_no_todo_in_runbooks(filename: str) -> None:
    """T-DOCS-0143."""
    text = (RUNBOOK_DIR / filename).read_text(encoding="utf-8")
    for word in ["TODO", "FIXME", "<!--", "TBD"]:
        assert word not in text, f"{filename} contains '{word}'"


# ---------------------------------------------------------------------------
# T-DOCS-0144
# ---------------------------------------------------------------------------
# id: T-DOCS-0144
# title: Every runbook has a Trigger section with substantive content
# purpose: Trigger sections describe the activation condition.
# level: fast
# requirement: P31-T03
# input: docs/runbook/ directory
# expected: Trigger section has at least 10 characters of non-heading content
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize("filename", RUNBOOK_FILES)
def test_T_DOCS_0144_trigger_section_has_content(filename: str) -> None:
    """T-DOCS-0144."""
    text = (RUNBOOK_DIR / filename).read_text(encoding="utf-8")
    lines = text.splitlines()
    in_trigger = False
    content = []
    for line in lines:
        if line.strip() == "## Trigger":
            in_trigger = True
            continue
        if in_trigger:
            if line.startswith("## "):
                break
            if line.strip():
                content.append(line.strip())
    assert len(" ".join(content)) >= 10, f"{filename} Trigger section has insufficient content"


# ---------------------------------------------------------------------------
# T-DOCS-0145
# ---------------------------------------------------------------------------
# id: T-DOCS-0145
# title: Risk-management runbooks directory has the template
# purpose: The risk-management runbook template is present.
# level: fast
# requirement: P31-T03
# input: risk-management/runbooks/_TEMPLATE.md
# expected: Template file exists
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0145_risk_management_runbook_template_present() -> None:
    """T-DOCS-0145."""
    template = REPO / "risk-management" / "runbooks" / "_TEMPLATE.md"
    assert template.is_file(), "risk-management/runbooks/_TEMPLATE.md not found"
