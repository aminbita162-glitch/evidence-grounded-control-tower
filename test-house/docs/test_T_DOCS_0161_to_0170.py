"""Tests T-DOCS-0161 to T-DOCS-0170: data, security and licence documents; notices (P31-T05).

Spec: Part 4 section 4.12; P31-T05.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

from tools.docs.notices import (
    check_security_summary,
    generate,
    licence_manifest,
    runtime_components,
)
from tools.gate.gates.license import check_licenses

REPO = Path(__file__).resolve().parents[2]
NOTICE = REPO / "NOTICE"
SECURITY = REPO / "docs" / "security.md"
DATA = REPO / "docs" / "data-and-license.md"
NOTICES_TXT = REPO / "docs" / "THIRD_PARTY_NOTICES.txt"
_LINE = re.compile(r"^(\S+) (\S+) — (.+)$")


def _notice_components() -> list[tuple[str, str, str]]:
    text = NOTICE.read_text(encoding="utf-8").split("Third-party components", 1)[1]
    rows: list[tuple[str, str, str]] = []
    for line in text.splitlines():
        match = _LINE.match(line)
        if match:
            rows.append((match.group(1), match.group(2), match.group(3)))
    return rows


# ---------------------------------------------------------------------------
# T-DOCS-0161
# ---------------------------------------------------------------------------
# id: T-DOCS-0161
# title: NOTICE and the two summaries regenerate identically
# purpose: The committed files equal their regeneration from the sources.
# level: fast
# requirement: P31-T05
# input: NOTICE, docs/security.md, docs/data-and-license.md
# expected: byte equality
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0161_outputs_regenerate() -> None:
    """T-DOCS-0161: NOTICE and the two summaries regenerate identically."""
    for path, text in generate(REPO).items():
        assert (REPO / path).read_text(encoding="utf-8") == text, path


# ---------------------------------------------------------------------------
# T-DOCS-0162
# ---------------------------------------------------------------------------
# id: T-DOCS-0162
# title: The NOTICE components equal the runtime SBOM content
# purpose: Names and versions equal the runtime closure of the lock that the SBOM must equal.
# level: fast
# requirement: P31-T05
# input: NOTICE and uv.lock
# expected: equal sets
# risk: RSK-J-04
# capability: none
@pytest.mark.fast
def test_T_DOCS_0162_notice_equals_sbom_view() -> None:
    """T-DOCS-0162: The NOTICE components equal the runtime SBOM content."""
    listed = {(name, version) for name, version, _licence in _notice_components()}
    assert listed == set(runtime_components(REPO / "uv.lock"))


# ---------------------------------------------------------------------------
# T-DOCS-0163
# ---------------------------------------------------------------------------
# id: T-DOCS-0163
# title: The NOTICE licences equal the licence manifest
# purpose: Each component licence equals its entry in THIRD_PARTY_NOTICES.txt.
# level: fast
# requirement: P31-T05
# input: NOTICE and the manifest
# expected: equal licence per component
# risk: RSK-J-05
# capability: none
@pytest.mark.fast
def test_T_DOCS_0163_notice_equals_licence_manifest() -> None:
    """T-DOCS-0163: The NOTICE licences equal the licence manifest."""
    manifest = licence_manifest(NOTICES_TXT)
    rows = _notice_components()
    assert rows
    for name, version, licence in rows:
        key = re.sub(r"[-_.]+", "-", name).lower()
        assert manifest[key] == (version, licence), name


# ---------------------------------------------------------------------------
# T-DOCS-0164
# ---------------------------------------------------------------------------
# id: T-DOCS-0164
# title: Every NOTICE licence is on the allowlist
# purpose: The licence gate accepts every component listed in NOTICE.
# level: fast
# requirement: P31-T05
# input: NOTICE rows
# expected: no licence violation
# risk: RSK-J-05
# capability: none
@pytest.mark.fast
def test_T_DOCS_0164_notice_licence_allowlisted() -> None:
    """T-DOCS-0164: Every NOTICE licence is on the allowlist."""
    packages = [
        {"name": name, "version": version, "license": licence}
        for name, version, licence in _notice_components()
    ]
    assert check_licenses(packages) == []


# ---------------------------------------------------------------------------
# T-DOCS-0165
# ---------------------------------------------------------------------------
# id: T-DOCS-0165
# title: The project licence is stated exactly as in LICENSE
# purpose: NOTICE starts with the LICENSE text and the data summary quotes it line by line.
# level: fast
# requirement: P31-T05
# input: LICENSE, NOTICE, docs/data-and-license.md
# expected: exact text
# risk: RSK-J-05
# capability: none
@pytest.mark.fast
def test_T_DOCS_0165_project_licence_exact() -> None:
    """T-DOCS-0165: The project licence is stated exactly as in LICENSE."""
    licence = (REPO / "LICENSE").read_text(encoding="utf-8").rstrip("\n")
    assert NOTICE.read_text(encoding="utf-8").startswith(licence + "\n")
    quoted = "\n".join(f"> {line}" if line else ">" for line in licence.splitlines())
    assert quoted in DATA.read_text(encoding="utf-8")
    assert "proprietary, all rights reserved" in DATA.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# T-DOCS-0166
# ---------------------------------------------------------------------------
# id: T-DOCS-0166
# title: The third-party notices file is committed and not ignored
# purpose: THIRD_PARTY_NOTICES.txt is tracked and no ignore entry names it.
# level: fast
# requirement: P31-T05
# input: git and .gitignore
# expected: tracked, not ignored
# risk: RSK-J-05
# capability: none
@pytest.mark.fast
def test_T_DOCS_0166_notices_file_committed() -> None:
    """T-DOCS-0166: The third-party notices file is committed and not ignored."""
    ignored = subprocess.run(
        ["git", "check-ignore", "-q", "docs/THIRD_PARTY_NOTICES.txt"], cwd=REPO, check=False
    )
    assert ignored.returncode == 1
    assert "docs/THIRD_PARTY_NOTICES.txt" not in (REPO / ".gitignore").read_text(encoding="utf-8")
    tracked = subprocess.run(
        ["git", "ls-files", "--error-unmatch", "docs/THIRD_PARTY_NOTICES.txt"],
        cwd=REPO,
        capture_output=True,
        check=False,
    )
    assert tracked.returncode == 0


# ---------------------------------------------------------------------------
# T-DOCS-0167
# ---------------------------------------------------------------------------
# id: T-DOCS-0167
# title: The data summary lists every registered source
# purpose: One row per Source Registry entry, with its label and status.
# level: fast
# requirement: P31-T05
# input: docs/data-and-license.md
# expected: row count equals the registry
# risk: RSK-J-06
# capability: none
@pytest.mark.fast
def test_T_DOCS_0167_data_summary_counts_registry() -> None:
    """T-DOCS-0167: The data summary lists every registered source."""
    import yaml

    sources = yaml.safe_load((REPO / "data/registry/sources.yaml").read_text(encoding="utf-8"))[
        "sources"
    ]
    text = DATA.read_text(encoding="utf-8")
    assert f"The Source Registry lists {len(sources)} sources." in text
    for source in sources:
        assert f"| {source['source_id']} | {source['label']} | {source['status']} |" in text


# ---------------------------------------------------------------------------
# T-DOCS-0168
# ---------------------------------------------------------------------------
# id: T-DOCS-0168
# title: The security summary contains no claim absent from the registers
# purpose: Identifiers resolve, no claim word appears, the finding count equals the register.
# level: fast
# requirement: P31-T05
# input: docs/security.md
# expected: no unsupported statement
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0168_security_summary_supported() -> None:
    """T-DOCS-0168: The security summary contains no claim absent from the registers."""
    assert check_security_summary(SECURITY.read_text(encoding="utf-8"), REPO) == []


# ---------------------------------------------------------------------------
# T-DOCS-0169
# ---------------------------------------------------------------------------
# id: T-DOCS-0169
# title: A security summary with an added claim fails
# purpose: An added assurance sentence and an unknown identifier are both reported.
# level: fast
# requirement: P31-T05
# input: the summary with two edits
# expected: two errors
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0169_added_claim_fails() -> None:
    """T-DOCS-0169: A security summary with an added claim fails."""
    text = SECURITY.read_text(encoding="utf-8")
    text += "\nThe system is secure against every attack (RSK-P-99).\n"
    errors = check_security_summary(text, REPO)
    assert any("RSK-P-99" in e for e in errors)
    assert any("secure" in e for e in errors)


# ---------------------------------------------------------------------------
# T-DOCS-0170
# ---------------------------------------------------------------------------
# id: T-DOCS-0170
# title: The security summary carries the fixed residual-risk statement
# purpose: The statement of the risk section is reproduced verbatim.
# level: fast
# requirement: P31-T05
# input: docs/security.md
# expected: statement present
# risk: residual risks hidden from readers
# capability: none
@pytest.mark.fast
def test_T_DOCS_0170_residual_statement_present() -> None:
    """T-DOCS-0170: The security summary carries the fixed residual-risk statement."""
    statement = (
        "Residual risks are listed in the register with their scores, controls and acceptance "
        "status. Scores are estimates made with the stated scales and are not measurements. This "
        "statement makes no claim of compliance, certification or conformity with any standard or "
        "regulation."
    )
    assert statement in SECURITY.read_text(encoding="utf-8")
