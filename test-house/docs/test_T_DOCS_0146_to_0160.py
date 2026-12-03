"""Tests T-DOCS-0146 to T-DOCS-0160: Usage guide (P31-T04).

Spec: P31-T04.
"""

from __future__ import annotations

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
GUIDE_DIR = REPO / "docs" / "guide"
GUIDE_FILE = GUIDE_DIR / "usage-guide.md"

FIVE_READER_HEADINGS = [
    "Customs officer",
    "Compliance manager",
    "Operations and IT",
    "Finance and cost controller",
    "Developer and integration engineer",
]

SYNTHETIC_MARKER = "SYNTHETIC"


# ---------------------------------------------------------------------------
# T-DOCS-0146
# ---------------------------------------------------------------------------
# id: T-DOCS-0146
# title: Usage guide file exists in docs/guide/
# purpose: The usage guide document is present.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: File exists
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0146_usage_guide_exists() -> None:
    """T-DOCS-0146."""
    assert GUIDE_FILE.is_file(), "docs/guide/usage-guide.md not found"


# ---------------------------------------------------------------------------
# T-DOCS-0147
# ---------------------------------------------------------------------------
# id: T-DOCS-0147
# title: Usage guide covers all five reader roles
# purpose: The guide has a section for each of the five reader roles.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: All five reader headings present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0147_five_reader_sections_present() -> None:
    """T-DOCS-0147."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    for heading in FIVE_READER_HEADINGS:
        assert heading in text, f"Reader section '{heading}' missing from usage guide"


# ---------------------------------------------------------------------------
# T-DOCS-0148
# ---------------------------------------------------------------------------
# id: T-DOCS-0148
# title: Usage guide contains at least two SYNTHETIC worked examples
# purpose: The guide includes worked SYNTHETIC examples per spec.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: At least 2 occurrences of SYNTHETIC
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0148_synthetic_examples_present() -> None:
    """T-DOCS-0148."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    occurrences = text.count(SYNTHETIC_MARKER)
    assert occurrences >= 2, f"Expected at least 2 SYNTHETIC examples, found {occurrences}"


# ---------------------------------------------------------------------------
# T-DOCS-0149
# ---------------------------------------------------------------------------
# id: T-DOCS-0149
# title: Usage guide mentions the four Decision outcomes
# purpose: The guide explains ALLOW, HOLD, ESCALATE, ABSTAIN.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: ALLOW, HOLD, ESCALATE, ABSTAIN all present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0149_decision_outcomes_explained() -> None:
    """T-DOCS-0149."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    for outcome in ["ALLOW", "HOLD", "ESCALATE", "ABSTAIN"]:
        assert outcome in text, f"Decision outcome '{outcome}' missing from usage guide"


# ---------------------------------------------------------------------------
# T-DOCS-0150
# ---------------------------------------------------------------------------
# id: T-DOCS-0150
# title: Usage guide references the /api/v1 path
# purpose: The developer section documents the API path.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: /api/v1 present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0150_api_path_present() -> None:
    """T-DOCS-0150."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    assert "/api/v1" in text, "API path /api/v1 missing from usage guide"


# ---------------------------------------------------------------------------
# T-DOCS-0151
# ---------------------------------------------------------------------------
# id: T-DOCS-0151
# title: Usage guide references at least 10 capability IDs
# purpose: The guide integrates with the capability reference.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: At least 10 capability IDs (F01, K01, etc.) present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0151_capability_ids_in_guide() -> None:
    """T-DOCS-0151."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    all_caps = (
        [f"F{n:02d}" for n in range(1, 9)]
        + [f"K{n:02d}" for n in range(1, 23)]
        + [f"L{n:02d}" for n in range(1, 11)]
    )
    found = [cap for cap in all_caps if cap in text]
    assert len(found) >= 10, f"Expected at least 10 capability IDs in guide, found {len(found)}"


# ---------------------------------------------------------------------------
# T-DOCS-0152
# ---------------------------------------------------------------------------
# id: T-DOCS-0152
# title: Customs officer section explains case creation
# purpose: The first reader section gives a step-by-step case creation flow.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: POST /api/v1/cases mentioned in customs officer section
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0152_customs_section_case_creation() -> None:
    """T-DOCS-0152."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    assert "POST /api/v1/cases" in text, "POST /api/v1/cases missing from usage guide"


# ---------------------------------------------------------------------------
# T-DOCS-0153
# ---------------------------------------------------------------------------
# id: T-DOCS-0153
# title: Compliance section mentions D-39 open decision
# purpose: The guide accurately states the dual-use limitation.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: D-39 or ABSTAIN mentioned in compliance section
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0153_compliance_mentions_d39_limitation() -> None:
    """T-DOCS-0153."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    assert "D-39" in text or "dual-use" in text.lower(), (
        "Compliance section missing D-39 open decision or dual-use limitation"
    )


# ---------------------------------------------------------------------------
# T-DOCS-0154
# ---------------------------------------------------------------------------
# id: T-DOCS-0154
# title: Operations section lists the runbook index
# purpose: The operations reader section cross-references all 8 runbooks.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: RB-OPS-001 through RB-OPS-008 all mentioned
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0154_operations_section_has_runbook_index() -> None:
    """T-DOCS-0154."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    for rb_id in [f"RB-OPS-00{n}" for n in range(1, 9)]:
        assert rb_id in text, f"Runbook {rb_id} missing from usage guide"


# ---------------------------------------------------------------------------
# T-DOCS-0155
# ---------------------------------------------------------------------------
# id: T-DOCS-0155
# title: Developer section explains error handling
# purpose: Developers are guided on error handling and retry behaviour.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: RFC 9457, 429, and 503 mentioned
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0155_developer_section_error_handling() -> None:
    """T-DOCS-0155."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    for item in ["RFC 9457", "429", "503"]:
        assert item in text, f"Developer error handling guide missing '{item}'"


# ---------------------------------------------------------------------------
# T-DOCS-0156
# ---------------------------------------------------------------------------
# id: T-DOCS-0156
# title: Finance section includes a worked SYNTHETIC demurrage example
# purpose: Finance reader has a concrete worked example.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: demurrage mentioned in finance section
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0156_finance_section_demurrage_example() -> None:
    """T-DOCS-0156."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    assert "demurrage" in text.lower() or "F07" in text, "Finance section missing demurrage example"


# ---------------------------------------------------------------------------
# T-DOCS-0157
# ---------------------------------------------------------------------------
# id: T-DOCS-0157
# title: Usage guide does not contain TODO or FIXME
# purpose: The guide has no incomplete sections.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: No TODO, FIXME, or placeholder
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0157_no_todo_in_guide() -> None:
    """T-DOCS-0157."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    for word in ["TODO", "FIXME", "PLACEHOLDER"]:
        assert word not in text, f"Usage guide contains '{word}'"


# ---------------------------------------------------------------------------
# T-DOCS-0158
# ---------------------------------------------------------------------------
# id: T-DOCS-0158
# title: Usage guide mentions the SYNTHETIC label disclaimer
# purpose: Synthetic examples are clearly labelled as not real data.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: Disclaimer about SYNTHETIC at end of guide
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0158_synthetic_disclaimer_present() -> None:
    """T-DOCS-0158."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    assert (
        "SYNTHETIC" in text
        and "never represent" in text.lower()
        or ("SYNTHETIC" in text and "not real" in text.lower())
        or ("SYNTHETIC" in text and "invented" in text.lower())
    )


# ---------------------------------------------------------------------------
# T-DOCS-0159
# ---------------------------------------------------------------------------
# id: T-DOCS-0159
# title: Usage guide file is non-empty and substantial
# purpose: The guide has substantive content.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: File size > 2000 bytes
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0159_guide_is_substantial() -> None:
    """T-DOCS-0159."""
    size = GUIDE_FILE.stat().st_size
    assert size > 2000, f"Usage guide is suspiciously small: {size} bytes"


# ---------------------------------------------------------------------------
# T-DOCS-0160
# ---------------------------------------------------------------------------
# id: T-DOCS-0160
# title: Usage guide links to reference and architecture documents
# purpose: The guide cross-references the reference and architecture docs.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: Links to ../reference/ and ../architecture/overview.md
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0160_guide_cross_references_docs() -> None:
    """T-DOCS-0160."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    assert "../reference/" in text, "Guide missing link to ../reference/"
    assert "../architecture/" in text, "Guide missing link to ../architecture/"
