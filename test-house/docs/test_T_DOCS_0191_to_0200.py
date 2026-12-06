"""Tests T-DOCS-0191 to T-DOCS-0200: completed docs gate and clean-clone test (P31-T09).

Spec: Part 4 sections 4.8 and 4.9; P31-T09.
"""

from __future__ import annotations

import json
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

import pytest

from tools.docs.cleanclone import documented_budget, parse_quickstart, run_clean_clone
from tools.gate.gates.docs import (
    check_claim_evidence,
    check_document_tree,
    check_generated_documents,
    check_indented_code,
    check_media,
    check_readme_lines,
    check_section_order,
    check_text_rules,
)

REPO = Path(__file__).resolve().parents[2]
README = (REPO / "README.md").read_text(encoding="utf-8")
CLEAN_FIXTURE = REPO / "tools" / "gate" / "fixtures" / "docs_clean" / "README.md"


def _chunk(kind: bytes, body: bytes) -> bytes:
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))


def _apng(width: int, delay_num: int, delay_den: int, plays: int) -> bytes:
    header = struct.pack(">IIBBBBB", width, 1, 8, 2, 0, 0, 0)
    control = struct.pack(">IIIIIHHBB", 0, width, 1, 0, 0, delay_num, delay_den, 0, 0)
    data = zlib.compress(b"\x00" + b"\x00\x00\x00" * width)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", header)
        + _chunk(b"acTL", struct.pack(">II", 1, plays))
        + _chunk(b"fcTL", control)
        + _chunk(b"IDAT", data)
        + _chunk(b"IEND", b"")
    )


def _media_root(tmp_path: Path, apng: bytes) -> Path:
    media = tmp_path / "docs" / "media"
    media.mkdir(parents=True)
    (media / "hero.png").write_bytes(apng)
    (media / "hero-poster.png").write_bytes(b"")
    (media / "hero-timing.json").write_text("{}", encoding="utf-8")
    return tmp_path


# ---------------------------------------------------------------------------
# T-DOCS-0191
# ---------------------------------------------------------------------------
# id: T-DOCS-0191
# title: The section-order rule fails on a reordered README
# purpose: Swapped sections and missing honesty lines are reported; the real README passes.
# level: fast
# requirement: P31-T09
# input: README with two sections swapped
# expected: errors for the fixture, none for the README
# risk: RSK-J-01
# capability: none
@pytest.mark.fast
def test_T_DOCS_0191_section_order_rule() -> None:
    """T-DOCS-0191: The section-order rule fails on a reordered README."""
    assert check_section_order(README) == []
    swapped = (
        README.replace("## 2 Level label", "## X")
        .replace("## 3 Author", "## 2 Level label")
        .replace("## X", "## 3 Author")
    )
    assert check_section_order(swapped)
    assert check_section_order("\n".join(README.splitlines()[2:]))


# ---------------------------------------------------------------------------
# T-DOCS-0192
# ---------------------------------------------------------------------------
# id: T-DOCS-0192
# title: The required-lines rule fails on a missing fixed line
# purpose: A README without sentence A-11 or the version line is reported.
# level: fast
# requirement: P31-T09
# input: README with A-11 removed
# expected: missing line errors
# risk: RSK-P-15
# capability: none
@pytest.mark.fast
def test_T_DOCS_0192_required_lines_rule() -> None:
    """T-DOCS-0192: The required-lines rule fails on a missing fixed line."""
    assert check_readme_lines(README) == []
    broken = README.replace("Level labels describe an engineering target, not a present claim.", "")
    assert any("Level labels" in e for e in check_readme_lines(broken))
    no_version = "\n".join(x for x in README.splitlines() if not x.startswith("Version 1, "))
    assert "missing version and month line" in check_readme_lines(no_version)


# ---------------------------------------------------------------------------
# T-DOCS-0193
# ---------------------------------------------------------------------------
# id: T-DOCS-0193
# title: The code-block rule fails on indented and tilde blocks
# purpose: Code blocks of every form are refused in the README.
# level: fast
# requirement: P31-T09
# input: README with an indented block
# expected: one error per form
# risk: RSK-J-01
# capability: none
@pytest.mark.fast
def test_T_DOCS_0193_code_block_rule() -> None:
    """T-DOCS-0193: The code-block rule fails on indented and tilde blocks."""
    assert check_indented_code(README) == []
    assert check_indented_code(README + "\n    print(1)\n")
    assert check_indented_code(README + "\n~~~\nx\n~~~\n")


# ---------------------------------------------------------------------------
# T-DOCS-0194
# ---------------------------------------------------------------------------
# id: T-DOCS-0194
# title: The marketing-adjective rule fails on promotional wording
# purpose: A document with a marketing adjective is reported.
# level: fast
# requirement: P31-T09
# input: a seeded sentence
# expected: marketing adjective error
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0194_marketing_rule() -> None:
    """T-DOCS-0194: The marketing-adjective rule fails on promotional wording."""
    errors = check_text_rules("The pipeline is seamless and robust.", "doc.md")
    assert "doc.md: marketing adjective: seamless" in errors
    assert "doc.md: marketing adjective: robust" in errors


# ---------------------------------------------------------------------------
# T-DOCS-0195
# ---------------------------------------------------------------------------
# id: T-DOCS-0195
# title: The month-level date rule fails on an exact date
# purpose: ISO and written day-level dates are reported; month-level dates pass.
# level: fast
# requirement: P31-T09
# input: three seeded dates
# expected: two errors
# risk: RSK-J-01
# capability: none
@pytest.mark.fast
def test_T_DOCS_0195_month_date_rule() -> None:
    """T-DOCS-0195: The month-level date rule fails on an exact date."""
    errors = check_text_rules(
        "Done 2026-12-06, also 6 December 2026, released December 2026.", "doc.md"
    )
    assert len(errors) == 2
    assert check_text_rules("Version 1, December 2026.", "doc.md") == []


# ---------------------------------------------------------------------------
# T-DOCS-0196
# ---------------------------------------------------------------------------
# id: T-DOCS-0196
# title: The English-only rule fails on another script
# purpose: Text in a non-Latin script is reported.
# level: fast
# requirement: P31-T09
# input: a seeded Cyrillic word
# expected: language error
# risk: RSK-J-01
# capability: none
@pytest.mark.fast
def test_T_DOCS_0196_english_only_rule() -> None:
    """T-DOCS-0196: The English-only rule fails on another script."""
    assert check_text_rules("Status: \u043f\u0440\u0438\u0432\u0435\u0442", "doc.md") == [
        "doc.md: text outside English"
    ]


# ---------------------------------------------------------------------------
# T-DOCS-0197
# ---------------------------------------------------------------------------
# id: T-DOCS-0197
# title: The link and example rules fail on a dead link and a stale example
# purpose: A docs tree with a dead link and a stale example is reported; the real tree passes.
# level: fast
# requirement: P31-T09
# input: a seeded docs tree
# expected: both errors; none for the repository
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0197_links_and_examples_rule(tmp_path: Path) -> None:
    """T-DOCS-0197: The link and example rules fail on a dead link and a stale example."""
    assert check_document_tree(REPO) == []
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "page.md").write_text(
        "# Page\n\n[gone](missing.md)\n\n"
        "```text\n$ python -m tools.docs.stack rb-00-gone\nok\n```\n",
        encoding="utf-8",
    )
    errors = check_document_tree(tmp_path)
    assert any("broken link" in e for e in errors)
    assert any("stale command" in e for e in errors)


# ---------------------------------------------------------------------------
# T-DOCS-0198
# ---------------------------------------------------------------------------
# id: T-DOCS-0198
# title: The generated-document and claim rules fail on drift
# purpose: A stale generated README and a claim with unresolved evidence are reported.
# level: fast
# requirement: P31-T09
# input: a copy of the repository files with edits
# expected: stale file and evidence errors
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0198_generated_and_claims_rule(tmp_path: Path) -> None:
    """T-DOCS-0198: The generated-document and claim rules fail on drift."""
    assert check_generated_documents(REPO) == []
    assert check_claim_evidence(REPO) == []
    root = tmp_path / "repo"
    for part in ("README.md", "claims", "test-house/INDEX.md", "data/registry/sources.yaml"):
        source = REPO / part
        target = root / part
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            shutil.copytree(source, target)
        else:
            shutil.copy(source, target)
    register = json.loads((root / "claims/register.json").read_text(encoding="utf-8"))
    register["claims"][0]["evidence"] = ["T-NONE-0001"]
    (root / "claims/register.json").write_text(json.dumps(register), encoding="utf-8")
    (root / "README.md").write_text(
        README.replace("Outputs are advisory", "Outputs are"), encoding="utf-8"
    )
    errors = check_claim_evidence(root)
    assert any("T-NONE-0001" in e for e in errors)
    assert any("wording not found in README.md" in e for e in errors)


# ---------------------------------------------------------------------------
# T-DOCS-0199
# ---------------------------------------------------------------------------
# id: T-DOCS-0199
# title: The media rule fails on an oversize, fast or wide capture
# purpose: Width above 960, over 12 frames per second and no looping are reported.
# level: fast
# requirement: P31-T09
# input: seeded animated PNG files
# expected: one error per limit; none for the committed capture
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_DOCS_0199_media_rule(tmp_path: Path) -> None:
    """T-DOCS-0199: The media rule fails on an oversize, fast or wide capture."""
    assert check_media(REPO) == []
    assert check_media(_media_root(tmp_path / "ok", _apng(10, 1, 10, 0))) == []
    assert "hero capture is wider than 960 pixels" in check_media(
        _media_root(tmp_path / "w", _apng(961, 1, 10, 0))
    )
    assert "hero capture exceeds 12 frames per second" in check_media(
        _media_root(tmp_path / "f", _apng(10, 1, 20, 0))
    )
    assert "hero capture does not loop" in check_media(
        _media_root(tmp_path / "l", _apng(10, 1, 10, 1))
    )


# ---------------------------------------------------------------------------
# T-DOCS-0200
# ---------------------------------------------------------------------------
# id: T-DOCS-0200
# title: Clean clone within the documented time; docs, generated-files, hygiene pass
# purpose: A fresh clone follows only the quickstart within budget; three gates exit 0.
# level: slow
# requirement: P31-T09
# input: the repository at HEAD
# expected: no problem, elapsed within budget, three gates exit 0
# risk: stale examples
# capability: none
@pytest.mark.slow
@pytest.mark.timeout(900)
def test_T_DOCS_0200_clean_clone_and_gates() -> None:
    """T-DOCS-0200: The clean-clone test passes within the documented time and the gates pass."""
    text = (REPO / "docs/guide/quickstart.md").read_text(encoding="utf-8")
    steps = parse_quickstart(text)
    assert [s.command.split()[1] for s in steps] == ["sync", "run", "run", "run"]
    elapsed, errors = run_clean_clone(REPO)
    assert errors == []
    assert elapsed <= documented_budget(text)
    for gate in ("docs", "generated-files", "hygiene"):
        result = subprocess.run(
            [sys.executable, "-m", "tools.gate", "run", gate],
            cwd=REPO,
            capture_output=True,
            text=True,
            check=False,
            timeout=900,
        )
        assert result.returncode == 0, result.stdout + result.stderr
