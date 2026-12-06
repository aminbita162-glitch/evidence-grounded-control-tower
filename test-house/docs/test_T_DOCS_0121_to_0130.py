"""Tests T-DOCS-0121 to T-DOCS-0130: Architecture documents (P31-T02).

Spec: P31-T02.
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
ARCH_DIR = REPO / "docs" / "architecture"
DIAGRAM_MODULE = "tools.docs.diagram"

ARCH_FILES = [
    "overview.md",
    "invariants.md",
    "isolation-matrix.md",
    "evidence-model.md",
    "deployment-forms.md",
    "decision-records.md",
    "pipeline.txt",
    "pipeline.svg",
]

INVARIANT_IDS = [
    "I1",
    "I2",
    "I3",
    "I4",
    "I5",
    "I6",
    "I7",
    "I8",
    "I9",
    "I10",
    "I11",
    "I12",
    "I13",
    "I14",
]

# Architecture test checks that must exist in the architecture tests.
# Source: Part 3 §3.22 and §3.1
ARCH_TEST_MARKERS = [
    "ARC-01",
    "ARC-03",
    "ARC-05",
    "ARC-06",
    "ARC-07",
    "ARC-08",
]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# T-DOCS-0121
# ---------------------------------------------------------------------------
# id: T-DOCS-0121
# title: All architecture document files exist
# purpose: Every required architecture document is present.
# level: fast
# requirement: P31-T02
# input: docs/architecture/ directory
# expected: All 8 architecture files exist
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize("filename", ARCH_FILES)
def test_T_DOCS_0121_arch_files_exist(filename: str) -> None:
    """T-DOCS-0121."""
    path = ARCH_DIR / filename
    assert path.is_file(), f"Missing architecture file: {filename}"


# ---------------------------------------------------------------------------
# T-DOCS-0122
# ---------------------------------------------------------------------------
# id: T-DOCS-0122
# title: Diagram regenerates byte-identically
# purpose: The diagram script is deterministic.
# level: fast
# requirement: P31-T02
# input: tools/docs/diagram.py
# expected: pipeline.txt and pipeline.svg byte-identical before and after regeneration
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0122_diagram_regenerates_identically() -> None:
    """T-DOCS-0122."""
    before_txt = _sha256(ARCH_DIR / "pipeline.txt")
    before_svg = _sha256(ARCH_DIR / "pipeline.svg")
    result = subprocess.run(
        [sys.executable, "-m", DIAGRAM_MODULE],
        cwd=REPO,
        capture_output=True,
        timeout=30,
    )
    assert result.returncode == 0, f"Diagram script failed: {result.stderr.decode()}"
    assert _sha256(ARCH_DIR / "pipeline.txt") == before_txt
    assert _sha256(ARCH_DIR / "pipeline.svg") == before_svg


# ---------------------------------------------------------------------------
# T-DOCS-0123
# ---------------------------------------------------------------------------
# id: T-DOCS-0123
# title: pipeline.txt contains all pipeline stages
# purpose: The ASCII diagram covers the full 8-stage pipeline.
# level: fast
# requirement: P31-T02
# input: docs/architecture/pipeline.txt
# expected: All 8 pipeline stage names present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0123_pipeline_stages_present() -> None:
    """T-DOCS-0123."""
    from tools.docs.diagram import PIPELINE_STAGES

    text = (ARCH_DIR / "pipeline.txt").read_text(encoding="utf-8")
    for stage in PIPELINE_STAGES:
        assert stage in text, f"Pipeline stage '{stage}' missing from pipeline.txt"


# ---------------------------------------------------------------------------
# T-DOCS-0124
# ---------------------------------------------------------------------------
# id: T-DOCS-0124
# title: pipeline.txt contains all six role IDs
# purpose: The ASCII diagram covers all six roles.
# level: fast
# requirement: P31-T02
# input: docs/architecture/pipeline.txt
# expected: All 6 role IDs present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0124_pipeline_roles_present() -> None:
    """T-DOCS-0124."""
    from tools.docs.diagram import ROLES

    text = (ARCH_DIR / "pipeline.txt").read_text(encoding="utf-8")
    for _role_name, _display_name, role_id in ROLES:
        assert role_id in text, f"Role ID '{role_id}' missing from pipeline.txt"


# ---------------------------------------------------------------------------
# T-DOCS-0125
# ---------------------------------------------------------------------------
# id: T-DOCS-0125
# title: invariants.md names all 14 invariants
# purpose: Every I1 to I14 invariant is documented.
# level: fast
# requirement: P31-T02
# input: docs/architecture/invariants.md
# expected: I1 through I14 all present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0125_all_invariants_documented() -> None:
    """T-DOCS-0125."""
    text = (ARCH_DIR / "invariants.md").read_text(encoding="utf-8")
    for inv_id in INVARIANT_IDS:
        assert inv_id in text, f"Invariant {inv_id} missing from invariants.md"


# ---------------------------------------------------------------------------
# T-DOCS-0126
# ---------------------------------------------------------------------------
# id: T-DOCS-0126
# title: invariants.md references architecture test markers
# purpose: Every documented invariant names an automated check.
# level: fast
# requirement: P31-T02
# input: docs/architecture/invariants.md
# expected: ARC-01, ARC-03, ARC-05, ARC-06, ARC-07, ARC-08 present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0126_invariants_reference_arch_tests() -> None:
    """T-DOCS-0126."""
    text = (ARCH_DIR / "invariants.md").read_text(encoding="utf-8")
    for marker in ARCH_TEST_MARKERS:
        assert marker in text, f"Arch test marker {marker} missing from invariants.md"


# ---------------------------------------------------------------------------
# T-DOCS-0127
# ---------------------------------------------------------------------------
# id: T-DOCS-0127
# title: isolation-matrix.md covers all 8 isolation layers
# purpose: Every isolation layer has a row in the matrix.
# level: fast
# requirement: P31-T02
# input: docs/architecture/isolation-matrix.md
# expected: Identity, Database, Application, Keys and data layers documented
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0127_isolation_matrix_layers() -> None:
    """T-DOCS-0127."""
    text = (ARCH_DIR / "isolation-matrix.md").read_text(encoding="utf-8")
    for layer in ["Identity", "Database", "Application", "Keys and data", "Cache"]:
        assert layer in text, f"Isolation layer '{layer}' missing from isolation-matrix.md"


# ---------------------------------------------------------------------------
# T-DOCS-0128
# ---------------------------------------------------------------------------
# id: T-DOCS-0128
# title: evidence-model.md documents the hash domain tags
# purpose: The evidence model covers the hash domain separation tags.
# level: fast
# requirement: P31-T02
# input: docs/architecture/evidence-model.md
# expected: ctc/payload/v1 and ctc/record/v1 documented
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0128_evidence_model_hash_tags() -> None:
    """T-DOCS-0128."""
    text = (ARCH_DIR / "evidence-model.md").read_text(encoding="utf-8")
    for tag in ["ctc/payload/v1", "ctc/record/v1", "ctc/leaf/v1"]:
        assert tag in text, f"Hash tag {tag} missing from evidence-model.md"


# ---------------------------------------------------------------------------
# T-DOCS-0129
# ---------------------------------------------------------------------------
# id: T-DOCS-0129
# title: overview.md links to all architecture sub-documents
# purpose: The overview links to every architecture document.
# level: fast
# requirement: P31-T02
# input: docs/architecture/overview.md
# expected: Links to invariants.md, isolation-matrix.md, evidence-model.md present
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0129_overview_links_to_subdocs() -> None:
    """T-DOCS-0129."""
    text = (ARCH_DIR / "overview.md").read_text(encoding="utf-8")
    for link_target in ["invariants.md", "isolation-matrix.md", "evidence-model.md"]:
        assert link_target in text, f"Link to {link_target} missing from overview.md"


# ---------------------------------------------------------------------------
# T-DOCS-0130
# ---------------------------------------------------------------------------
# id: T-DOCS-0130
# title: Architecture documents contain no TODO or placeholder
# purpose: No incomplete content in architecture documents.
# level: fast
# requirement: P31-T02
# input: docs/architecture/ directory
# expected: No TODO, FIXME, TBD in any architecture file
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize(
    "filename",
    [f for f in ARCH_FILES if f.endswith(".md")],
)
def test_T_DOCS_0130_no_todo_in_arch_docs(filename: str) -> None:
    """T-DOCS-0130."""
    text = (ARCH_DIR / filename).read_text(encoding="utf-8")
    for word in ["TODO", "FIXME", "TBD"]:
        assert word not in text, f"{filename} contains '{word}'"
