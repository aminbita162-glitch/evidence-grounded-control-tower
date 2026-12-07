"""Release version and changelog tests (P32-T01).

Test IDs: T-REL-0001 to T-REL-0008.
Covers: the version is identical in package metadata, build-info and the OpenAPI
document; no application source hard-codes it; the changelog validates; the
LICENSE hash matches its recorded hash; NOTICE equals its regeneration.

Spec: P32-T01; Part 1 §11.2; <<<P7-RELEASE>>>.
"""

from __future__ import annotations

import hashlib
import json
import re
from importlib.metadata import version as metadata_version
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.app import API_PREFIX, AppPorts, create_app
from tools.docs.notices import render_notice
from tools.release import PACKAGE_NAME, project_version, release_month
from tools.release.changelog import validate_changelog

ROOT = Path(__file__).resolve().parents[2]
_APP_DIRS = ("api", "cli", "views")


# ---------------------------------------------------------------------------
# T-REL-0001 — Package metadata version equals pyproject version
# ---------------------------------------------------------------------------
# id: T-REL-0001
# title: Package metadata version equals pyproject version
# purpose: The installed package metadata carries the project version
# level: fast
# requirement: P32-T01
# input: pyproject.toml and importlib.metadata
# expected: both versions are equal and semantic
# risk: the released package reports another version than the source
# capability: none


@pytest.mark.fast
def test_t_rel_0001_metadata_equals_pyproject() -> None:
    """The metadata version equals [project].version."""
    expected = project_version(ROOT)
    assert re.fullmatch(r"\d+\.\d+\.\d+", expected)
    assert metadata_version(PACKAGE_NAME) == expected


# ---------------------------------------------------------------------------
# T-REL-0002 — Build-info reports the package version
# ---------------------------------------------------------------------------
# id: T-REL-0002
# title: Build-info reports the package version
# purpose: GET build-info returns the package metadata version
# level: fast
# requirement: P32-T01
# input: GET /api/v1/build-info
# expected: version equals the metadata version
# risk: build-info shows a stale version
# capability: none


@pytest.mark.fast
def test_t_rel_0002_build_info_version() -> None:
    """Build-info carries the package metadata version."""
    resp = TestClient(create_app(AppPorts())).get(f"{API_PREFIX}/build-info")
    assert resp.status_code == 200
    assert resp.json()["version"] == metadata_version(PACKAGE_NAME)


# ---------------------------------------------------------------------------
# T-REL-0003 — OpenAPI document reports the package version
# ---------------------------------------------------------------------------
# id: T-REL-0003
# title: OpenAPI document reports the package version
# purpose: info.version of the OpenAPI document equals the package version
# level: fast
# requirement: P32-T01
# input: app.openapi()
# expected: info.version equals the metadata version
# risk: the API contract carries a stale version
# capability: none


@pytest.mark.fast
def test_t_rel_0003_openapi_version() -> None:
    """OpenAPI info.version carries the package metadata version."""
    info = create_app(AppPorts()).openapi()["info"]
    assert info["version"] == metadata_version(PACKAGE_NAME)


# ---------------------------------------------------------------------------
# T-REL-0004 — No application source hard-codes the version
# ---------------------------------------------------------------------------
# id: T-REL-0004
# title: No application source hard-codes the version
# purpose: api, cli and views read the version only from package metadata
# level: fast
# requirement: P32-T01
# input: every Python file under api/, cli/ and views/
# expected: no quoted literal of the project version
# risk: a hard-coded version diverges at the next release
# capability: none


@pytest.mark.fast
def test_t_rel_0004_no_hard_coded_version() -> None:
    """The project version appears in no application source file."""
    literal = re.compile(r"[\"']" + re.escape(project_version(ROOT)) + r"[\"']")
    hits = [
        str(p.relative_to(ROOT))
        for d in _APP_DIRS
        for p in sorted((ROOT / d).rglob("*.py"))
        if "__pycache__" not in p.parts and literal.search(p.read_text(encoding="utf-8"))
    ]
    assert hits == []


# ---------------------------------------------------------------------------
# T-REL-0005 — The changelog validates
# ---------------------------------------------------------------------------
# id: T-REL-0005
# title: The changelog validates
# purpose: CHANGELOG.md has the release section of the version and month
# level: fast
# requirement: P32-T01
# input: CHANGELOG.md, pyproject.toml, run parameters
# expected: no violation
# risk: the release ships without a changelog section
# capability: none


@pytest.mark.fast
def test_t_rel_0005_changelog_validates() -> None:
    """The repository changelog has no violation."""
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert validate_changelog(text, project_version(ROOT), release_month(ROOT)) == []


# ---------------------------------------------------------------------------
# T-REL-0006 — The changelog check rejects seeded defects
# ---------------------------------------------------------------------------
# id: T-REL-0006
# title: The changelog check rejects seeded defects
# purpose: missing release section, exact date and empty section each fail
# level: fast
# requirement: P32-T01
# input: three seeded changelog texts
# expected: each text yields a violation; the clean text yields none
# risk: an invalid changelog passes the release
# capability: none


@pytest.mark.fast
def test_t_rel_0006_changelog_rejects_defects() -> None:
    """Each seeded changelog defect is reported."""
    clean = "# Changelog\n\n## [Unreleased]\n\n## [2.3.4] - May 2031\n\n- entry\n"
    assert validate_changelog(clean, "2.3.4", "May 2031") == []
    assert validate_changelog(clean, "2.3.5", "May 2031")
    assert validate_changelog(clean.replace("May 2031", "2031-05-02"), "2.3.4", "May 2031")
    assert validate_changelog(clean.replace("- entry\n", ""), "2.3.4", "May 2031")
    assert validate_changelog(clean, "2.3.4", "June 2031")


# ---------------------------------------------------------------------------
# T-REL-0007 — LICENSE equals its recorded hash
# ---------------------------------------------------------------------------
# id: T-REL-0007
# title: LICENSE equals its recorded hash
# purpose: the licence text is unchanged since it was recorded
# level: fast
# requirement: P32-T01
# input: LICENSE, docs/state/protected-hashes.json
# expected: SHA-256 of LICENSE equals the recorded value
# risk: a changed licence ships in the release
# capability: none


@pytest.mark.fast
def test_t_rel_0007_license_hash() -> None:
    """The LICENSE hash matches the protected hash record."""
    recorded = json.loads((ROOT / "docs/state/protected-hashes.json").read_text("utf-8"))
    actual = hashlib.sha256((ROOT / "LICENSE").read_bytes()).hexdigest()
    assert recorded["LICENSE"] == actual


# ---------------------------------------------------------------------------
# T-REL-0008 — NOTICE equals its regeneration
# ---------------------------------------------------------------------------
# id: T-REL-0008
# title: NOTICE equals its regeneration
# purpose: NOTICE is regenerated from LICENSE and the lock file
# level: fast
# requirement: P32-T01
# input: NOTICE, LICENSE, uv.lock, docs/THIRD_PARTY_NOTICES.txt
# expected: NOTICE equals render_notice output
# risk: NOTICE lists components that are not in the release
# capability: none


@pytest.mark.fast
def test_t_rel_0008_notice_regenerated() -> None:
    """The committed NOTICE equals the generator output."""
    assert (ROOT / "NOTICE").read_text(encoding="utf-8") == render_notice(ROOT)
