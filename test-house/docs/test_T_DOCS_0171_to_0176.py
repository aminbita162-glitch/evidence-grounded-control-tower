"""Tests T-DOCS-0171 to T-DOCS-0176: Residual-risk report (P31-T06).

Spec: P31-T06.
"""

from __future__ import annotations

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
RESIDUAL_P31 = REPO / "docs" / "ledger" / "P31-residual-risk.md"
RESIDUAL_MAIN = REPO / "risk-management" / "report" / "RESIDUAL.md"


# ---------------------------------------------------------------------------
# T-DOCS-0171
# ---------------------------------------------------------------------------
# id: T-DOCS-0171
# title: P31 residual risk report exists in docs/ledger/
# purpose: The P31-specific residual risk document is present.
# level: fast
# requirement: P31-T06
# input: docs/ledger/P31-residual-risk.md
# expected: File exists
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0171_p31_residual_risk_exists() -> None:
    """T-DOCS-0171."""
    assert RESIDUAL_P31.is_file(), "docs/ledger/P31-residual-risk.md not found"


# ---------------------------------------------------------------------------
# T-DOCS-0172
# ---------------------------------------------------------------------------
# id: T-DOCS-0172
# title: Residual risk report confirms no high or critical risks
# purpose: Phase 31 has no high or critical residual risks.
# level: fast
# requirement: P31-T06
# input: risk-management/report/RESIDUAL.md
# expected: high 0 and critical 0 in the score band table
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0172_no_high_or_critical_risks() -> None:
    """T-DOCS-0172."""
    text = RESIDUAL_MAIN.read_text(encoding="utf-8")
    for band_zero in ["high | 10-14 | 0", "critical | 15-25 | 0"]:
        assert band_zero in text, (
            f"RESIDUAL.md missing '{band_zero}' — high or critical risks present"
        )


# ---------------------------------------------------------------------------
# T-DOCS-0173
# ---------------------------------------------------------------------------
# id: T-DOCS-0173
# title: P31 residual risk report covers documentation-specific risks
# purpose: The P31 report names the documentation risks RSK-J-01 to RSK-J-03.
# level: fast
# requirement: P31-T06
# input: docs/ledger/P31-residual-risk.md
# expected: RSK-J-01, RSK-J-02, RSK-J-03 all present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0173_p31_covers_doc_risks() -> None:
    """T-DOCS-0173."""
    text = RESIDUAL_P31.read_text(encoding="utf-8")
    for risk_id in ["RSK-J-01", "RSK-J-02", "RSK-J-03"]:
        assert risk_id in text, f"P31 residual risk report missing '{risk_id}'"


# ---------------------------------------------------------------------------
# T-DOCS-0174
# ---------------------------------------------------------------------------
# id: T-DOCS-0174
# title: P31 residual risk report covers the D-39 open decision
# purpose: The dual-use open decision is acknowledged in the P31 risk report.
# level: fast
# requirement: P31-T06
# input: docs/ledger/P31-residual-risk.md
# expected: D-39 or dual-use mentioned
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0174_p31_covers_d39() -> None:
    """T-DOCS-0174."""
    text = RESIDUAL_P31.read_text(encoding="utf-8")
    assert "D-39" in text or "dual-use" in text.lower(), (
        "P31 residual risk report missing D-39 open decision acknowledgement"
    )


# ---------------------------------------------------------------------------
# T-DOCS-0175
# ---------------------------------------------------------------------------
# id: T-DOCS-0175
# title: P31 residual risk report includes a sign-off section
# purpose: The report has an owner review and sign-off.
# level: fast
# requirement: P31-T06
# input: docs/ledger/P31-residual-risk.md
# expected: Sign-off section present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0175_p31_has_signoff() -> None:
    """T-DOCS-0175."""
    text = RESIDUAL_P31.read_text(encoding="utf-8")
    assert "Sign-off" in text or "sign-off" in text.lower(), (
        "P31 residual risk report missing sign-off section"
    )


# ---------------------------------------------------------------------------
# T-DOCS-0176
# ---------------------------------------------------------------------------
# id: T-DOCS-0176
# title: P31 residual risk report contains no TODO or placeholder
# purpose: The residual risk report is complete.
# level: fast
# requirement: P31-T06
# input: docs/ledger/P31-residual-risk.md
# expected: No TODO or placeholder
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0176_no_todo_in_risk_report() -> None:
    """T-DOCS-0176."""
    text = RESIDUAL_P31.read_text(encoding="utf-8")
    for word in ["TODO", "FIXME", "PLACEHOLDER"]:
        assert word not in text, f"P31 residual risk report contains '{word}'"
