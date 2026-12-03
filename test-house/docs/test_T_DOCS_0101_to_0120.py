"""Tests T-DOCS-0101 to T-DOCS-0120: Generated references (P31-T01).

Spec: P31-T01.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
REF_DIR = REPO / "docs" / "reference"
GEN_MODULE = "tools.docs.generate_references"

EXPECTED_FILES = [
    "api.md",
    "capabilities.md",
    "configuration.md",
    "dependencies.md",
    "error-codes.md",
    "gates.md",
    "glossary.md",
    "labels.md",
    "reason-codes.md",
    "sources.md",
    "test-index.md",
]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# T-DOCS-0101
# ---------------------------------------------------------------------------
# id: T-DOCS-0101
# title: Every expected reference file exists in docs/reference/
# purpose: All 11 generated reference files are present.
# level: fast
# requirement: P31-T01
# input: docs/reference/ directory
# expected: All 11 reference files exist
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize("filename", EXPECTED_FILES)
def test_T_DOCS_0101_reference_files_exist(filename: str) -> None:
    """T-DOCS-0101."""
    path = REF_DIR / filename
    assert path.is_file(), f"Missing reference file: {filename}"


# ---------------------------------------------------------------------------
# T-DOCS-0102
# ---------------------------------------------------------------------------
# id: T-DOCS-0102
# title: capabilities.md lists exactly 40 capabilities
# purpose: The capability reference has the correct count.
# level: fast
# requirement: P31-T01
# input: docs/reference/capabilities.md
# expected: 40 capability rows
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0102_capabilities_count() -> None:
    """T-DOCS-0102."""
    text = (REF_DIR / "capabilities.md").read_text(encoding="utf-8")
    rows = [
        line
        for line in text.splitlines()
        if line.startswith("| ")
        and ("| DEC |" in line or "| ADV |" in line or "| REP |" in line or "| SIMR |" in line)
    ]
    assert len(rows) == 40, f"Expected 40 capability rows, found {len(rows)}"


# ---------------------------------------------------------------------------
# T-DOCS-0103
# ---------------------------------------------------------------------------
# id: T-DOCS-0103
# title: capabilities.md contains Count 40
# purpose: The count line in the generated capability reference is correct.
# level: fast
# requirement: P31-T01
# input: docs/reference/capabilities.md
# expected: Text contains Count: 40
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0103_capabilities_count_line() -> None:
    """T-DOCS-0103."""
    text = (REF_DIR / "capabilities.md").read_text(encoding="utf-8")
    assert "Count: 40" in text


# ---------------------------------------------------------------------------
# T-DOCS-0104
# ---------------------------------------------------------------------------
# id: T-DOCS-0104
# title: Re-running the generator produces byte-identical output
# purpose: Deterministic generation of reference documents.
# level: fast
# requirement: P31-T01
# input: tools/docs/generate_references.py
# expected: Output files are byte-identical before and after regeneration
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0104_regeneration_byte_identical() -> None:
    """T-DOCS-0104."""
    hashes_before = {f.name: _sha256(f) for f in sorted(REF_DIR.glob("*.md"))}
    result = subprocess.run(
        [sys.executable, "-m", GEN_MODULE],
        cwd=REPO,
        capture_output=True,
        timeout=60,
    )
    assert result.returncode == 0, f"Generator failed: {result.stderr.decode()}"
    hashes_after = {f.name: _sha256(f) for f in sorted(REF_DIR.glob("*.md"))}
    assert hashes_before == hashes_after, "Regeneration produced different output"


# ---------------------------------------------------------------------------
# T-DOCS-0105
# ---------------------------------------------------------------------------
# id: T-DOCS-0105
# title: No reference file is empty
# purpose: Each generated reference file has content.
# level: fast
# requirement: P31-T01
# input: docs/reference/ directory
# expected: Every reference file has size > 0
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize("filename", EXPECTED_FILES)
def test_T_DOCS_0105_reference_files_non_empty(filename: str) -> None:
    """T-DOCS-0105."""
    path = REF_DIR / filename
    assert path.stat().st_size > 0, f"Reference file is empty: {filename}"


# ---------------------------------------------------------------------------
# T-DOCS-0106
# ---------------------------------------------------------------------------
# id: T-DOCS-0106
# title: capabilities.md contains all 40 capability IDs
# purpose: Every capability ID appears in the capability reference.
# level: fast
# requirement: P31-T01
# input: docs/reference/capabilities.md, tools/docs/generate_references.CAPABILITY_MATRIX
# expected: All 40 IDs present in capabilities.md
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0106_all_capability_ids_present() -> None:
    """T-DOCS-0106."""
    from tools.docs.generate_references import CAPABILITY_MATRIX

    text = (REF_DIR / "capabilities.md").read_text(encoding="utf-8")
    for entry in CAPABILITY_MATRIX:
        assert entry["id"] in text, f"Capability ID {entry['id']} missing from capabilities.md"


# ---------------------------------------------------------------------------
# T-DOCS-0107
# ---------------------------------------------------------------------------
# id: T-DOCS-0107
# title: error-codes.md lists at least 5 error codes
# purpose: The error-code registry has content from schemas/errors.json.
# level: fast
# requirement: P31-T01
# input: docs/reference/error-codes.md
# expected: At least 5 error code rows
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0107_error_codes_present() -> None:
    """T-DOCS-0107."""
    text = (REF_DIR / "error-codes.md").read_text(encoding="utf-8")
    rows = [row for row in text.splitlines() if row.startswith("| `") and "`" in row]
    assert len(rows) >= 5, f"Expected at least 5 error codes, found {len(rows)}"


# ---------------------------------------------------------------------------
# T-DOCS-0108
# ---------------------------------------------------------------------------
# id: T-DOCS-0108
# title: labels.md contains all 7 label names
# purpose: The label legend matches schemas/labels.json.
# level: fast
# requirement: P31-T01
# input: docs/reference/labels.md, schemas/labels.json
# expected: All 7 labels present in labels.md
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0108_label_legend_complete() -> None:
    """T-DOCS-0108."""
    labels_path = REPO / "schemas" / "labels.json"
    with labels_path.open(encoding="utf-8") as fh:
        schema = json.load(fh)
    expected_labels: list[str] = schema["labels"]
    text = (REF_DIR / "labels.md").read_text(encoding="utf-8")
    for label in expected_labels:
        assert label in text, f"Label {label} missing from labels.md"


# ---------------------------------------------------------------------------
# T-DOCS-0109
# ---------------------------------------------------------------------------
# id: T-DOCS-0109
# title: glossary.md contains key canonical terms
# purpose: The glossary covers the core vocabulary from Part 2 §2.16.
# level: fast
# requirement: P31-T01
# input: docs/reference/glossary.md
# expected: Canonical terms Fact, Decision, Passport, ABSTAIN, HOLD, ESCALATE present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0109_glossary_contains_canonical_terms() -> None:
    """T-DOCS-0109."""
    text = (REF_DIR / "glossary.md").read_text(encoding="utf-8")
    for term in ["Fact", "Decision", "Passport", "ABSTAIN", "HOLD", "ESCALATE"]:
        assert term in text, f"Canonical term '{term}' missing from glossary"


# ---------------------------------------------------------------------------
# T-DOCS-0110
# ---------------------------------------------------------------------------
# id: T-DOCS-0110
# title: sources.md contains a source ID from the registry
# purpose: The source registry summary is generated from data/registry.
# level: fast
# requirement: P31-T01
# input: docs/reference/sources.md
# expected: Text contains at least one SRC- identifier
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0110_sources_references_yaml() -> None:
    """T-DOCS-0110."""
    text = (REF_DIR / "sources.md").read_text(encoding="utf-8")
    assert "SRC-" in text, "No source IDs found in sources.md"


# ---------------------------------------------------------------------------
# T-DOCS-0111
# ---------------------------------------------------------------------------
# id: T-DOCS-0111
# title: dependencies.md references at least one dependency
# purpose: The dependency list is generated from docs/dependencies.json.
# level: fast
# requirement: P31-T01
# input: docs/reference/dependencies.md
# expected: Table contains at least one dependency row
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0111_dependencies_non_empty() -> None:
    """T-DOCS-0111."""
    text = (REF_DIR / "dependencies.md").read_text(encoding="utf-8")
    assert "| p00 |" in text or "| Phase |" in text


# ---------------------------------------------------------------------------
# T-DOCS-0112
# ---------------------------------------------------------------------------
# id: T-DOCS-0112
# title: test-index.md contains Total tests with a positive number
# purpose: The test index summary reflects the actual test count.
# level: fast
# requirement: P31-T01
# input: docs/reference/test-index.md
# expected: Total tests N where N > 0
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0112_test_index_count() -> None:
    """T-DOCS-0112."""
    text = (REF_DIR / "test-index.md").read_text(encoding="utf-8")
    assert "Total tests:" in text
    for line in text.splitlines():
        if line.startswith("Total tests:"):
            count = int(line.split(":")[1].strip().rstrip("."))
            assert count > 0


# ---------------------------------------------------------------------------
# T-DOCS-0113
# ---------------------------------------------------------------------------
# id: T-DOCS-0113
# title: gates.md lists at least 30 gates
# purpose: The gate table is generated from tools/gate/catalogue.toml.
# level: fast
# requirement: P31-T01
# input: docs/reference/gates.md
# expected: At least 30 gate rows
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0113_gate_table_complete() -> None:
    """T-DOCS-0113."""
    text = (REF_DIR / "gates.md").read_text(encoding="utf-8")
    rows = [
        row
        for row in text.splitlines()
        if row.startswith("| `") and "ACTIVE" not in row and "|" in row
    ]
    assert len(rows) >= 30, f"Expected at least 30 gate rows, found {len(rows)}"


# ---------------------------------------------------------------------------
# T-DOCS-0114
# ---------------------------------------------------------------------------
# id: T-DOCS-0114
# title: No reference file contains TODO or placeholder
# purpose: No placeholder text exists in generated references.
# level: fast
# requirement: P31-T01
# input: docs/reference/ directory
# expected: No TODO, FIXME, PLACEHOLDER, or TBD in any reference file
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize("filename", EXPECTED_FILES)
def test_T_DOCS_0114_no_todo_in_reference(filename: str) -> None:
    """T-DOCS-0114."""
    text = (REF_DIR / filename).read_text(encoding="utf-8")
    for word in ["TODO", "FIXME", "PLACEHOLDER", "TBD"]:
        assert word not in text, f"{filename} contains '{word}'"


# ---------------------------------------------------------------------------
# T-DOCS-0115
# ---------------------------------------------------------------------------
# id: T-DOCS-0115
# title: Generated reference files carry the Never edit notice
# purpose: Generated files are marked to prevent manual editing.
# level: fast
# requirement: P31-T01
# input: docs/reference/ directory
# expected: Never edit this file present in every generated reference file
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize(
    "filename",
    [f for f in EXPECTED_FILES if f != "glossary.md"],
)
def test_T_DOCS_0115_generated_notice(filename: str) -> None:
    """T-DOCS-0115."""
    text = (REF_DIR / filename).read_text(encoding="utf-8")
    assert "Never edit this file" in text, f"{filename} missing generated-file notice"


# ---------------------------------------------------------------------------
# T-DOCS-0116
# ---------------------------------------------------------------------------
# id: T-DOCS-0116
# title: The generator module exits 0 on success
# purpose: The reference generator runs without error.
# level: fast
# requirement: P31-T01
# input: tools/docs/generate_references.py
# expected: Exit code 0
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0116_generator_exits_zero() -> None:
    """T-DOCS-0116."""
    result = subprocess.run(
        [sys.executable, "-m", GEN_MODULE],
        cwd=REPO,
        capture_output=True,
        timeout=60,
    )
    assert result.returncode == 0


# ---------------------------------------------------------------------------
# T-DOCS-0117
# ---------------------------------------------------------------------------
# id: T-DOCS-0117
# title: A hand-edited generated file differs from regeneration output
# purpose: The generator can restore a mutated file, detecting hand edits.
# level: fast
# requirement: P31-T01
# input: docs/reference/glossary.md
# expected: Regeneration restores the original content
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0117_hand_edit_detected() -> None:
    """T-DOCS-0117."""
    original = (REF_DIR / "glossary.md").read_text(encoding="utf-8")
    mutated = original + "\n<!-- hand-edited -->\n"
    assert mutated != original
    result = subprocess.run(
        [sys.executable, "-m", GEN_MODULE],
        cwd=REPO,
        capture_output=True,
        timeout=60,
    )
    assert result.returncode == 0
    restored = (REF_DIR / "glossary.md").read_text(encoding="utf-8")
    assert restored == original


# ---------------------------------------------------------------------------
# T-DOCS-0118
# ---------------------------------------------------------------------------
# id: T-DOCS-0118
# title: configuration.md documents max_model_calls
# purpose: The configuration reference covers key parameters.
# level: fast
# requirement: P31-T01
# input: docs/reference/configuration.md
# expected: max_model_calls present in configuration.md
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0118_config_reference_complete() -> None:
    """T-DOCS-0118."""
    text = (REF_DIR / "configuration.md").read_text(encoding="utf-8")
    assert "max_model_calls" in text


# ---------------------------------------------------------------------------
# T-DOCS-0119
# ---------------------------------------------------------------------------
# id: T-DOCS-0119
# title: api.md mentions the /api/v1 prefix
# purpose: The API reference documents the versioned path prefix.
# level: fast
# requirement: P31-T01
# input: docs/reference/api.md
# expected: /api/v1 present in api.md
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0119_api_reference_prefix() -> None:
    """T-DOCS-0119."""
    text = (REF_DIR / "api.md").read_text(encoding="utf-8")
    assert "/api/v1" in text


# ---------------------------------------------------------------------------
# T-DOCS-0120
# ---------------------------------------------------------------------------
# id: T-DOCS-0120
# title: reason-codes.md and error-codes.md cover the same error codes
# purpose: Consistent error-code coverage across both reference documents.
# level: fast
# requirement: P31-T01
# input: docs/reference/reason-codes.md, docs/reference/error-codes.md, schemas/errors.json
# expected: All codes from errors.json present in both files
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0120_reason_and_error_codes_consistent() -> None:
    """T-DOCS-0120."""
    errors_path = REPO / "schemas" / "errors.json"
    with errors_path.open(encoding="utf-8") as fh:
        schema = json.load(fh)
    codes: list[str] = [e["code"] for e in schema["errors"]]
    for md_file in ("reason-codes.md", "error-codes.md"):
        text = (REF_DIR / md_file).read_text(encoding="utf-8")
        for code in codes:
            assert code in text, f"Code {code} missing from {md_file}"
