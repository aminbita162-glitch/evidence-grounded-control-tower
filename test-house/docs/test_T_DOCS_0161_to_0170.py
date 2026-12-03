"""Tests T-DOCS-0161 to T-DOCS-0170: Data, security, licence, notices (P31-T05).

Spec: P31-T05.
"""

from __future__ import annotations

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SECURITY_DIR = REPO / "docs" / "security"
NOTICE_FILE = REPO / "NOTICE"

SECURITY_FILES = [
    "data-model.md",
    "security-controls.md",
    "licence-summary.md",
]


# ---------------------------------------------------------------------------
# T-DOCS-0161
# ---------------------------------------------------------------------------
# id: T-DOCS-0161
# title: NOTICE file exists in the repository root
# purpose: The NOTICE file is present for licence compliance.
# level: fast
# requirement: P31-T05
# input: NOTICE
# expected: NOTICE exists
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0161_notice_file_exists() -> None:
    """T-DOCS-0161."""
    assert NOTICE_FILE.is_file(), "NOTICE not found in repository root"


# ---------------------------------------------------------------------------
# T-DOCS-0162
# ---------------------------------------------------------------------------
# id: T-DOCS-0162
# title: NOTICE contains the copyright line
# purpose: NOTICE carries a valid copyright statement.
# level: fast
# requirement: P31-T05
# input: NOTICE
# expected: Copyright (c) 2026 present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0162_notice_has_copyright() -> None:
    """T-DOCS-0162."""
    text = NOTICE_FILE.read_text(encoding="utf-8")
    assert "Copyright" in text, "NOTICE missing copyright statement"
    assert "Amin Azimi" in text or "Azimi Innovation Lab" in text, "NOTICE missing copyright holder"


# ---------------------------------------------------------------------------
# T-DOCS-0163
# ---------------------------------------------------------------------------
# id: T-DOCS-0163
# title: NOTICE mentions third-party dependencies
# purpose: NOTICE lists the third-party dependency licences.
# level: fast
# requirement: P31-T05
# input: NOTICE
# expected: Third-party dependency mention present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0163_notice_mentions_third_party() -> None:
    """T-DOCS-0163."""
    text = NOTICE_FILE.read_text(encoding="utf-8")
    assert "third" in text.lower() or "dependency" in text.lower(), (
        "NOTICE missing third-party dependency section"
    )


# ---------------------------------------------------------------------------
# T-DOCS-0164
# ---------------------------------------------------------------------------
# id: T-DOCS-0164
# title: Security controls document exists
# purpose: The security controls summary document is present.
# level: fast
# requirement: P31-T05
# input: docs/security/security-controls.md
# expected: File exists
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0164_security_controls_exists() -> None:
    """T-DOCS-0164."""
    assert (SECURITY_DIR / "security-controls.md").is_file(), (
        "docs/security/security-controls.md not found"
    )


# ---------------------------------------------------------------------------
# T-DOCS-0165
# ---------------------------------------------------------------------------
# id: T-DOCS-0165
# title: Security controls document covers prompt injection
# purpose: The security controls document explains the prompt injection protection.
# level: fast
# requirement: P31-T05
# input: docs/security/security-controls.md
# expected: prompt injection mentioned
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0165_security_controls_covers_prompt_injection() -> None:
    """T-DOCS-0165."""
    text = (SECURITY_DIR / "security-controls.md").read_text(encoding="utf-8")
    assert "prompt injection" in text.lower() or "Prompt injection" in text, (
        "Security controls document missing prompt injection section"
    )


# ---------------------------------------------------------------------------
# T-DOCS-0166
# ---------------------------------------------------------------------------
# id: T-DOCS-0166
# title: Data model document exists
# purpose: The data model and privacy document is present.
# level: fast
# requirement: P31-T05
# input: docs/security/data-model.md
# expected: File exists
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0166_data_model_exists() -> None:
    """T-DOCS-0166."""
    assert (SECURITY_DIR / "data-model.md").is_file(), "docs/security/data-model.md not found"


# ---------------------------------------------------------------------------
# T-DOCS-0167
# ---------------------------------------------------------------------------
# id: T-DOCS-0167
# title: Data model document covers erasure
# purpose: The data model explains the crypto-erasure mechanism.
# level: fast
# requirement: P31-T05
# input: docs/security/data-model.md
# expected: crypto-erasure mentioned
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0167_data_model_covers_erasure() -> None:
    """T-DOCS-0167."""
    text = (SECURITY_DIR / "data-model.md").read_text(encoding="utf-8")
    assert "crypto-erasure" in text or "erasure" in text.lower(), (
        "Data model document missing erasure section"
    )


# ---------------------------------------------------------------------------
# T-DOCS-0168
# ---------------------------------------------------------------------------
# id: T-DOCS-0168
# title: Licence summary document exists
# purpose: The licence summary is present.
# level: fast
# requirement: P31-T05
# input: docs/security/licence-summary.md
# expected: File exists
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0168_licence_summary_exists() -> None:
    """T-DOCS-0168."""
    assert (SECURITY_DIR / "licence-summary.md").is_file(), (
        "docs/security/licence-summary.md not found"
    )


# ---------------------------------------------------------------------------
# T-DOCS-0169
# ---------------------------------------------------------------------------
# id: T-DOCS-0169
# title: Licence summary mentions MIT and Apache-2.0 licences
# purpose: The licence summary covers the main open-source licences used.
# level: fast
# requirement: P31-T05
# input: docs/security/licence-summary.md
# expected: MIT and Apache-2.0 mentioned
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0169_licence_summary_covers_key_licences() -> None:
    """T-DOCS-0169."""
    text = (SECURITY_DIR / "licence-summary.md").read_text(encoding="utf-8")
    for licence in ["MIT", "Apache-2.0"]:
        assert licence in text, f"Licence summary missing '{licence}'"


# ---------------------------------------------------------------------------
# T-DOCS-0170
# ---------------------------------------------------------------------------
# id: T-DOCS-0170
# title: Security and data documents contain no TODO or placeholder
# purpose: Security and data documents are complete.
# level: fast
# requirement: P31-T05
# input: docs/security/ directory, NOTICE
# expected: No TODO or FIXME in any security or notice document
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize(
    "path",
    [NOTICE_FILE] + [SECURITY_DIR / f for f in SECURITY_FILES],
)
def test_T_DOCS_0170_no_todo_in_security_docs(path: Path) -> None:
    """T-DOCS-0170."""
    text = path.read_text(encoding="utf-8")
    for word in ["TODO", "FIXME", "PLACEHOLDER"]:
        assert word not in text, f"{path.name} contains '{word}'"
