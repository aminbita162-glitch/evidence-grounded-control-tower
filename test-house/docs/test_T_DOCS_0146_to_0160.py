"""Tests T-DOCS-0146 to T-DOCS-0160: usage guide (P31-T04).

Spec: Part 7 section 7.6; P31-T04.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pytest
from pypdf import PdfReader
from pypdf.generic import DictionaryObject

from tools.docs.examples import check_examples, collect_examples
from tools.docs.guide import GUIDE_HTML, GUIDE_MANIFEST, GUIDE_MD, GUIDE_PDF, render_html
from tools.docs.links import check_links

REPO = Path(__file__).resolve().parents[2]
GUIDE = REPO / GUIDE_MD
READERS = (
    "Operator guide",
    "Reviewer guide",
    "Administrator guide",
    "Integrator guide",
    "Pack author guide",
)
OUTLINE = (
    [f"O-{i}" for i in range(1, 8)]
    + [f"R-{i}" for i in range(1, 8)]
    + [f"A-{i}" for i in range(1, 11)]
    + [f"I-{i}" for i in range(1, 10)]
    + [f"W-{i}" for i in range(1, 9)]
)
EXAMPLES = (
    [f"G-OP-{i:02d}" for i in range(1, 8)]
    + [f"G-RV-{i:02d}" for i in range(1, 8)]
    + [f"G-AD-{i:02d}" for i in range(1, 11)]
    + [f"G-IN-{i:02d}" for i in range(1, 10)]
    + [f"G-PA-{i:02d}" for i in range(1, 9)]
)


def _text() -> str:
    return GUIDE.read_text(encoding="utf-8")


def _manifest() -> dict[str, object]:
    data = json.loads((REPO / GUIDE_MANIFEST).read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


# ---------------------------------------------------------------------------
# T-DOCS-0146
# ---------------------------------------------------------------------------
# id: T-DOCS-0146
# title: The guide has a part for each of the five readers
# purpose: Operator, reviewer, administrator, integrator and pack author are covered.
# level: fast
# requirement: P31-T04
# input: docs/guide/usage-guide.md
# expected: five reader sections in outline order
# risk: RSK-P-15
# capability: none
@pytest.mark.fast
def test_T_DOCS_0146_five_readers() -> None:
    """T-DOCS-0146: The guide has a part for each of the five readers."""
    text = _text()
    positions = [text.find(f"\n## {reader}\n") for reader in READERS]
    assert all(p > 0 for p in positions)
    assert positions == sorted(positions)


# ---------------------------------------------------------------------------
# T-DOCS-0147
# ---------------------------------------------------------------------------
# id: T-DOCS-0147
# title: Every outline item of the guide outline is present
# purpose: Items O-1 to W-8 of the outline each have a heading.
# level: fast
# requirement: P31-T04
# input: the guide
# expected: one heading per outline item
# risk: RSK-P-15
# capability: none
@pytest.mark.fast
def test_T_DOCS_0147_outline_items() -> None:
    """T-DOCS-0147: Every outline item of the guide outline is present."""
    text = _text()
    for item in OUTLINE:
        assert re.search(rf"^### {re.escape(item)} ", text, re.MULTILINE), item


# ---------------------------------------------------------------------------
# T-DOCS-0148
# ---------------------------------------------------------------------------
# id: T-DOCS-0148
# title: Every worked example id has its example
# purpose: G-OP-01 to G-PA-08 each carry one executable example.
# level: fast
# requirement: P31-T04
# input: the guide
# expected: one example heading followed by a command per id
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0148_worked_example_ids() -> None:
    """T-DOCS-0148: Every worked example id has its example."""
    text = _text()
    for example in EXAMPLES:
        match = re.search(rf"^#### {example} .*?\n(.*?)(?=^#)", text, re.MULTILINE | re.DOTALL)
        assert match, example
        assert "$ python -m tools.docs.stack " in match.group(1), example


# ---------------------------------------------------------------------------
# T-DOCS-0149
# ---------------------------------------------------------------------------
# id: T-DOCS-0149
# title: Every example output equals the stated output
# purpose: The docs runner finds no difference in the guide.
# level: fast
# requirement: P31-T04
# input: all guide examples
# expected: 41 examples run and no difference
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0149_examples_equal_stated_output() -> None:
    """T-DOCS-0149: Every example output equals the stated output."""
    count, errors = check_examples([GUIDE])
    assert count == len(EXAMPLES)
    assert errors == []


# ---------------------------------------------------------------------------
# T-DOCS-0150
# ---------------------------------------------------------------------------
# id: T-DOCS-0150
# title: An edited example output fails
# purpose: A guide copy with one changed output line is reported.
# level: fast
# requirement: P31-T04
# input: guide copy with an edit
# expected: one difference
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0150_edited_output_fails(tmp_path: Path) -> None:
    """T-DOCS-0150: An edited example output fails."""
    copy = tmp_path / "guide.md"
    copy.write_text(
        _text().replace(
            "approval of a changed proposal: refused", "approval of a changed proposal: accepted"
        ),
        encoding="utf-8",
    )
    _count, errors = check_examples([copy])
    assert len(errors) == 1
    assert "g-rv-02-approve-reject" in errors[0]


# ---------------------------------------------------------------------------
# T-DOCS-0151
# ---------------------------------------------------------------------------
# id: T-DOCS-0151
# title: The common front matter carries the fixed sentences
# purpose: Sentences A-01, A-02, A-05 and A-09 appear verbatim.
# level: fast
# requirement: P31-T04
# input: the guide
# expected: each sentence present
# risk: RSK-P-15
# capability: none
@pytest.mark.fast
def test_T_DOCS_0151_front_matter_sentences() -> None:
    """T-DOCS-0151: The common front matter carries the fixed sentences."""
    text = _text()
    for sentence in (
        "Outputs are advisory pre-checks based on the listed sources and labels.",
        "A person decides before any irreversible action.",
        "Test data is SYNTHETIC unless a record states another origin.",
        "The product does not provide legal advice or customs advice.",
    ):
        assert sentence in text, sentence


# ---------------------------------------------------------------------------
# T-DOCS-0152
# ---------------------------------------------------------------------------
# id: T-DOCS-0152
# title: The HTML form regenerates identically from the source
# purpose: The committed HTML equals the rendering of the Markdown source.
# level: fast
# requirement: P31-T04
# input: usage-guide.md and .html
# expected: byte equality
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0152_html_regenerates() -> None:
    """T-DOCS-0152: The HTML form regenerates identically from the source."""
    assert render_html(_text()) == (REPO / GUIDE_HTML).read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# T-DOCS-0153
# ---------------------------------------------------------------------------
# id: T-DOCS-0153
# title: The printed form is bound to its HTML source
# purpose: The PDF manifest names the hash of the current HTML and of the PDF.
# level: fast
# requirement: P31-T04
# input: usage-guide.pdf.json
# expected: both hashes equal the files
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0153_pdf_bound_to_source() -> None:
    """T-DOCS-0153: The printed form is bound to its HTML source."""
    manifest = _manifest()
    html_hash = hashlib.sha256((REPO / GUIDE_HTML).read_bytes()).hexdigest()
    pdf_hash = hashlib.sha256((REPO / GUIDE_PDF).read_bytes()).hexdigest()
    assert manifest["source_sha256"] == html_hash
    assert manifest["pdf_sha256"] == pdf_hash


# ---------------------------------------------------------------------------
# T-DOCS-0154
# ---------------------------------------------------------------------------
# id: T-DOCS-0154
# title: The printed form is tagged and carries no timestamp
# purpose: The PDF has a structure tree, marked content and no creation or modification date.
# level: fast
# requirement: P31-T04
# input: usage-guide.pdf
# expected: tagged, no date fields
# risk: RSK-J-01
# capability: none
@pytest.mark.fast
def test_T_DOCS_0154_pdf_tagged_no_timestamp() -> None:
    """T-DOCS-0154: The printed form is tagged and carries no timestamp."""
    reader = PdfReader(REPO / GUIDE_PDF)
    root = reader.trailer["/Root"].get_object()
    assert isinstance(root, DictionaryObject)
    assert "/StructTreeRoot" in root
    mark = root["/MarkInfo"].get_object()
    assert isinstance(mark, DictionaryObject)
    assert mark["/Marked"]
    metadata = reader.metadata
    assert metadata is not None
    assert "/CreationDate" not in metadata
    assert "/ModDate" not in metadata


# ---------------------------------------------------------------------------
# T-DOCS-0155
# ---------------------------------------------------------------------------
# id: T-DOCS-0155
# title: The printed form holds every reader part and example
# purpose: The text of the PDF contains each reader heading and each example id.
# level: fast
# requirement: P31-T04
# input: usage-guide.pdf
# expected: all headings and ids found
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0155_pdf_holds_guide_text() -> None:
    """T-DOCS-0155: The printed form holds every reader part and example."""
    reader = PdfReader(REPO / GUIDE_PDF)
    text = " ".join(page.extract_text() for page in reader.pages)
    for heading in (*READERS, *EXAMPLES):
        assert heading in text, heading


# ---------------------------------------------------------------------------
# T-DOCS-0156
# ---------------------------------------------------------------------------
# id: T-DOCS-0156
# title: Every link of the guide resolves
# purpose: Relative links reach existing files and anchors.
# level: fast
# requirement: P31-T04
# input: the guide
# expected: no broken link
# risk: residual risks hidden from readers
# capability: none
@pytest.mark.fast
def test_T_DOCS_0156_links_resolve() -> None:
    """T-DOCS-0156: Every link of the guide resolves."""
    assert check_links(GUIDE, REPO) == []


# ---------------------------------------------------------------------------
# T-DOCS-0157
# ---------------------------------------------------------------------------
# id: T-DOCS-0157
# title: A dead link fails
# purpose: A link to a missing file, a missing anchor or a host outside the allowlist is reported.
# level: fast
# requirement: P31-T04
# input: a document with three bad links
# expected: three errors
# risk: residual risks hidden from readers
# capability: none
@pytest.mark.fast
def test_T_DOCS_0157_dead_link_fails(tmp_path: Path) -> None:
    """T-DOCS-0157: A dead link fails."""
    doc = tmp_path / "doc.md"
    doc.write_text(
        "# Title\n\n[a](missing.md) [b](#no-such-heading) [c](https://example.invalid/x)\n",
        encoding="utf-8",
    )
    errors = check_links(doc, tmp_path)
    assert len(errors) == 3


# ---------------------------------------------------------------------------
# T-DOCS-0158
# ---------------------------------------------------------------------------
# id: T-DOCS-0158
# title: Examples use SYNTHETIC identifiers only
# purpose: Every case, tenant and principal id in the guide is a SYN- identifier.
# level: fast
# requirement: P31-T04
# input: the guide
# expected: no other identifier form
# risk: RSK-P-14
# capability: none
@pytest.mark.fast
def test_T_DOCS_0158_synthetic_identifiers_only() -> None:
    """T-DOCS-0158: Examples use SYNTHETIC identifiers only."""
    text = _text()
    for match in re.finditer(
        r"\b([A-Z]+-)?(CASE|TEN|OPERATOR|REVIEWER|ADMIN|PACK|SRC)-[0-9A-Z]+", text
    ):
        assert match.group(0).startswith("SYN-"), match.group(0)


# ---------------------------------------------------------------------------
# T-DOCS-0159
# ---------------------------------------------------------------------------
# id: T-DOCS-0159
# title: Administrator examples mirror runbooks RB-01 to RB-10
# purpose: G-AD-nn runs the rehearsal procedure of RB-nn.
# level: fast
# requirement: P31-T04
# input: the guide
# expected: G-AD-nn uses rb-nn
# risk: RSK-J-08
# capability: none
@pytest.mark.fast
def test_T_DOCS_0159_admin_examples_mirror_runbooks() -> None:
    """T-DOCS-0159: Administrator examples mirror runbooks RB-01 to RB-10."""
    text = _text()
    for number in range(1, 11):
        block = re.search(
            rf"^#### G-AD-{number:02d} .*?\$ python -m tools\.docs\.stack (\S+)",
            text,
            re.MULTILINE | re.DOTALL,
        )
        assert block, number
        assert block.group(1).startswith(f"rb-{number:02d}-")


# ---------------------------------------------------------------------------
# T-DOCS-0160
# ---------------------------------------------------------------------------
# id: T-DOCS-0160
# title: The printed form records the browser tool and tagging
# purpose: The manifest names the browser test tool, the Chromium build and tagged output.
# level: fast
# requirement: P31-T04
# input: usage-guide.pdf.json
# expected: tool playwright, Chromium build, tagged true
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0160_pdf_manifest_records_tool() -> None:
    """T-DOCS-0160: The printed form records the browser tool and tagging."""
    manifest = _manifest()
    assert manifest["tool"] == "playwright"
    assert str(manifest["browser"]).startswith("Chromium ")
    assert manifest["tagged"] is True
    assert len(collect_examples(GUIDE)) == len(EXAMPLES)
