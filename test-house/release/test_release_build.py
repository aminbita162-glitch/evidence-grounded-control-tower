"""Release workflow and local release build tests (P32-T02).

Test IDs: T-REL-0009 to T-REL-0020.
Covers: the release workflow passes the CI workflow rules of P00, is triggered
only by a version tag, has minimal permissions and only calls
``gate release-build``; the local build produces the image archive, SBOM,
manifest and checksums; the SBOM must equal the lock file.

Spec: P32-T02; <<<P7-RELEASE>>>.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest
import yaml

from tools.release import PACKAGE_NAME, project_version
from tools.release.build import (
    ARTIFACTS,
    CHECKSUMS,
    IMAGE_ARCHIVE,
    MANIFEST,
    SBOM,
    ReleaseBuildError,
    base_image_digests,
    build_release,
    compare_sbom,
    verify_checksums,
    write_checksums,
)

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "release.yml"
_PROJECT = PACKAGE_NAME
_LOCKED = {("fastapi", "0.162.2"), ("pydantic", "2.14.3")}
_EXPORT = "fastapi==0.162.2\npydantic==2.14.3\n"


def _ci_rules() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "p00_ci_rules", ROOT / "test-house/gate/test_ci.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _workflow() -> dict[object, object]:
    data = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _steps() -> list[dict[str, object]]:
    jobs = _workflow()["jobs"]
    assert isinstance(jobs, dict)
    steps: list[dict[str, object]] = []
    for job in jobs.values():
        steps.extend(job["steps"])
    return steps


def _component(name: str, version: str, location: str) -> dict[str, object]:
    return {
        "name": name,
        "version": version,
        "purl": f"pkg:pypi/{name}@{version}",
        "properties": [{"name": "syft:location:0:path", "value": location}],
    }


def _sbom(packages: set[tuple[str, str]], project_version_: str) -> dict[str, object]:
    components = [
        _component(n, v, f"/opt/runtime/lib/python3.14/site-packages/{n}/METADATA")
        for n, v in sorted(packages)
    ]
    components.append(
        _component(_PROJECT, project_version_, "/opt/runtime/lib/python3.14/site-packages/x")
    )
    components.append(_component("pip", "26.2.2", "/usr/local/lib/python3.14/site-packages/pip"))
    return {"bomFormat": "CycloneDX", "components": components}


class _FakeRunner:
    """Records commands and writes the artifacts a real build would write."""

    def __init__(self, sbom: dict[str, object]) -> None:
        self.sbom = sbom
        self.commands: list[tuple[str, ...]] = []

    def __call__(self, cwd: Path, *command: str, timeout: int = 300) -> str:
        self.commands.append(command)
        if command[:2] == ("git", "rev-parse"):
            return "c" * 40 + "\n"
        if command[:3] == ("docker", "image", "inspect"):
            return "sha256:" + "d" * 64 + "\n"
        if command[:2] == ("docker", "run"):
            return json.dumps({"sys_platform": "linux", "python_version": "3.14"})
        if command[:2] == ("docker", "save"):
            Path(command[3]).write_bytes(b"image archive")
        if len(command) > 1 and command[1] == "scan":
            target = command[-1].split("=", 1)[1]
            Path(target).write_text(json.dumps(self.sbom), encoding="utf-8")
        if command[:2] == ("uv", "export"):
            return _EXPORT
        return ""


def _root(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    (root / "pyproject.toml").write_text(
        (ROOT / "pyproject.toml").read_text(encoding="utf-8"), encoding="utf-8"
    )
    (root / "Dockerfile").write_text(
        (ROOT / "Dockerfile").read_text(encoding="utf-8"), encoding="utf-8"
    )
    return root


# ---------------------------------------------------------------------------
# T-REL-0009 — The release workflow passes the CI workflow rules
# ---------------------------------------------------------------------------
# id: T-REL-0009
# title: The release workflow passes the CI workflow rules
# purpose: release.yml obeys the pinned-action and gate-command rules of P00
# level: fast
# requirement: P32-T02
# input: .github/workflows/release.yml and the rules of test-house/gate/test_ci.py
# expected: every action pinned by a commit hash; every run step an allowed command
# risk: an unpinned action or inline logic in the release path
# capability: none


@pytest.mark.fast
def test_t_rel_0009_workflow_passes_ci_rules() -> None:
    """Every step of release.yml satisfies the P00 workflow rules."""
    rules = _ci_rules()
    assert WORKFLOW in rules._workflow_files()
    for step in _steps():
        uses = step.get("uses")
        if isinstance(uses, str):
            assert rules._HASH_RE.match(uses.rsplit("@", 1)[1])
        run = step.get("run")
        if isinstance(run, str):
            assert not rules._SHELL_OPERATORS.search(run)
            assert run.strip().startswith(rules._ALLOWED_RUN_PREFIXES)


# ---------------------------------------------------------------------------
# T-REL-0010 — The release workflow runs only on a version tag
# ---------------------------------------------------------------------------
# id: T-REL-0010
# title: The release workflow runs only on a version tag
# purpose: the only trigger is a push of a v-prefixed semantic version tag
# level: fast
# requirement: P32-T02
# input: the on: block of release.yml
# expected: push with tags only; no branch, schedule or pull request trigger
# risk: a release is built from an untagged commit
# capability: none


@pytest.mark.fast
def test_t_rel_0010_tag_trigger_only() -> None:
    """release.yml is triggered only by pushed version tags."""
    data = _workflow()
    on = data.get("on", data.get(True))
    assert on == {"push": {"tags": ["v[0-9]+.[0-9]+.[0-9]+"]}}


# ---------------------------------------------------------------------------
# T-REL-0011 — The release workflow has minimal permissions
# ---------------------------------------------------------------------------
# id: T-REL-0011
# title: The release workflow has minimal permissions
# purpose: read-only by default; the job may only write contents and attestations
# level: fast
# requirement: P32-T02
# input: permissions blocks of release.yml
# expected: top level contents read; job contents, id-token and attestations write
# risk: an over-privileged token in the release job
# capability: none


@pytest.mark.fast
def test_t_rel_0011_minimal_permissions() -> None:
    """Permissions are read-only at the top and minimal for the job."""
    data = _workflow()
    assert data["permissions"] == {"contents": "read"}
    jobs = data["jobs"]
    assert isinstance(jobs, dict)
    assert set(jobs) == {"release"}
    assert jobs["release"]["permissions"] == {
        "contents": "write",
        "id-token": "write",
        "attestations": "write",
    }
    assert "secrets." not in WORKFLOW.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# T-REL-0012 — The workflow only calls gate release-build
# ---------------------------------------------------------------------------
# id: T-REL-0012
# title: The workflow only calls gate release-build
# purpose: the build logic lives in the gate command, not in the workflow
# level: fast
# requirement: P32-T02
# input: run steps of release.yml
# expected: setup steps plus exactly one build step, gate release-build
# risk: release logic drifts between the workflow and the local build
# capability: none


@pytest.mark.fast
def test_t_rel_0012_workflow_calls_gate_only() -> None:
    """The single build step is gate release-build; the rest is setup or upload."""
    runs = [str(s["run"]).strip() for s in _steps() if "run" in s]
    setup = {"pip install uv", "uv python install 3.14", "uv sync --frozen --extra dev"}
    builds = [r for r in runs if r not in setup]
    assert builds == ["uv run python -m tools.gate release-build"]
    uses = [str(s["uses"]).split("@")[0] for s in _steps() if "uses" in s]
    assert uses == [
        "actions/checkout",
        "actions/attest-build-provenance",
        "softprops/action-gh-release",
    ]


# ---------------------------------------------------------------------------
# T-REL-0013 — An SBOM equal to the lock file passes
# ---------------------------------------------------------------------------
# id: T-REL-0013
# title: An SBOM equal to the lock file passes
# purpose: the runtime packages equal the locked set plus the project
# level: fast
# requirement: P32-T02
# input: an SBOM with exactly the locked packages and the project version
# expected: no difference; base-image packages are not counted as runtime
# risk: a correct SBOM is rejected
# capability: none


@pytest.mark.fast
def test_t_rel_0013_sbom_equals_lock() -> None:
    """compare_sbom reports nothing for an exact SBOM."""
    version = project_version(ROOT)
    assert compare_sbom(_sbom(_LOCKED, version), _LOCKED, version) == []


# ---------------------------------------------------------------------------
# T-REL-0014 — A locked package missing from the SBOM fails
# ---------------------------------------------------------------------------
# id: T-REL-0014
# title: A locked package missing from the SBOM fails
# purpose: the SBOM must list every locked runtime package
# level: fast
# requirement: P32-T02
# input: an SBOM without one locked package
# expected: one missing-package difference
# risk: the SBOM under-reports the shipped components
# capability: none


@pytest.mark.fast
def test_t_rel_0014_sbom_missing_package() -> None:
    """A missing locked package is reported."""
    version = project_version(ROOT)
    sbom = _sbom({("fastapi", "0.162.2")}, version)
    assert compare_sbom(sbom, _LOCKED, version) == [
        "locked package missing from SBOM: pydantic 2.14.3"
    ]


# ---------------------------------------------------------------------------
# T-REL-0015 — An SBOM package outside the lock file fails
# ---------------------------------------------------------------------------
# id: T-REL-0015
# title: An SBOM package outside the lock file fails
# purpose: the SBOM lists nothing more than the lock file
# level: fast
# requirement: P32-T02
# input: an SBOM with an extra runtime package
# expected: one extra-package difference
# risk: an unlocked package ships in the image
# capability: none


@pytest.mark.fast
def test_t_rel_0015_sbom_extra_package() -> None:
    """An unlocked runtime package is reported."""
    version = project_version(ROOT)
    sbom = _sbom({*_LOCKED, ("requests", "2.0.0")}, version)
    assert compare_sbom(sbom, _LOCKED, version) == [
        "SBOM package not in the lock file: requests 2.0.0"
    ]


# ---------------------------------------------------------------------------
# T-REL-0016 — A project version mismatch in the SBOM fails
# ---------------------------------------------------------------------------
# id: T-REL-0016
# title: A project version mismatch in the SBOM fails
# purpose: the image carries the package metadata of the release version
# level: fast
# requirement: P32-T02
# input: an SBOM whose project component has another version
# expected: one project-version difference
# risk: the image reports another version than the release
# capability: none


@pytest.mark.fast
def test_t_rel_0016_sbom_project_version() -> None:
    """A wrong project version is reported."""
    errors = compare_sbom(_sbom(_LOCKED, "9.9.9"), _LOCKED, project_version(ROOT))
    assert len(errors) == 1
    assert errors[0].startswith("project package in SBOM is")


# ---------------------------------------------------------------------------
# T-REL-0017 — Checksums are written and a tampered artifact is detected
# ---------------------------------------------------------------------------
# id: T-REL-0017
# title: Checksums are written and a tampered artifact is detected
# purpose: SHA256SUMS lists every artifact and detects any change
# level: fast
# requirement: P32-T02
# input: three artifact files, then one edited
# expected: verification passes, then reports the edited artifact
# risk: a modified artifact passes as released
# capability: none


@pytest.mark.fast
def test_t_rel_0017_checksums(tmp_path: Path) -> None:
    """SHA256SUMS verifies and catches a changed artifact."""
    for name in ARTIFACTS:
        (tmp_path / name).write_bytes(name.encode())
    path = write_checksums(tmp_path)
    expected = hashlib.sha256(IMAGE_ARCHIVE.encode()).hexdigest()
    assert f"{expected}  {IMAGE_ARCHIVE}" in path.read_text(encoding="utf-8")
    assert verify_checksums(tmp_path) == []
    (tmp_path / SBOM).write_bytes(b"changed")
    assert verify_checksums(tmp_path) == [f"checksum mismatch: {SBOM}"]


# ---------------------------------------------------------------------------
# T-REL-0018 — Base images must be pinned by digest
# ---------------------------------------------------------------------------
# id: T-REL-0018
# title: Base images must be pinned by digest
# purpose: the release image is built only from digest-pinned base images
# level: fast
# requirement: P32-T02
# input: the repository Dockerfile and a seeded unpinned Dockerfile
# expected: the repository file passes; the unpinned one raises
# risk: a moving base image changes the release
# capability: none


@pytest.mark.fast
def test_t_rel_0018_base_image_digest() -> None:
    """The real Dockerfile is digest-pinned; a tag-only FROM is rejected."""
    bases = base_image_digests((ROOT / "Dockerfile").read_text(encoding="utf-8"))
    assert bases and all("@sha256:" in b for b in bases)
    with pytest.raises(ReleaseBuildError):
        base_image_digests("FROM python:3.14-slim\n")


# ---------------------------------------------------------------------------
# T-REL-0019 — The local build produces image, SBOM, manifest and checksums
# ---------------------------------------------------------------------------
# id: T-REL-0019
# title: The local build produces image, SBOM, manifest and checksums
# purpose: build_release runs the build steps and writes every artifact
# level: fast
# requirement: P32-T02
# input: a command runner that stands in for docker, syft, git and uv
# expected: four files exist, checksums verify, manifest names version and image id
# risk: the release build silently omits an artifact
# capability: none


@pytest.mark.fast
def test_t_rel_0019_build_produces_artifacts(tmp_path: Path) -> None:
    """A build with a stand-in runner writes all artifacts."""
    root = _root(tmp_path)
    version = project_version(root)
    runner = _FakeRunner(_sbom(_LOCKED, version))
    out = tmp_path / "out"
    manifest = build_release(root, out, runner, Path("syft"))
    for name in (*ARTIFACTS, CHECKSUMS):
        assert (out / name).is_file()
    assert verify_checksums(out) == []
    assert manifest["version"] == version
    assert manifest["image_id"] == "sha256:" + "d" * 64
    assert manifest["sbom_equals_lock"] is True
    assert json.loads((out / MANIFEST).read_text(encoding="utf-8")) == manifest
    builds = [c for c in runner.commands if c[:2] == ("docker", "build")]
    assert len(builds) == 1 and "--platform" in builds[0]


# ---------------------------------------------------------------------------
# T-REL-0020 — The local build fails when the SBOM differs from the lock
# ---------------------------------------------------------------------------
# id: T-REL-0020
# title: The local build fails when the SBOM differs from the lock
# purpose: no checksums or manifest are written for a differing SBOM
# level: fast
# requirement: P32-T02
# input: a stand-in runner whose SBOM has an extra package
# expected: ReleaseBuildError; no SHA256SUMS and no manifest
# risk: a release ships with an SBOM that does not match the lock file
# capability: none


@pytest.mark.fast
def test_t_rel_0020_build_fails_on_sbom_difference(tmp_path: Path) -> None:
    """A differing SBOM stops the build before checksums are written."""
    root = _root(tmp_path)
    runner = _FakeRunner(_sbom({*_LOCKED, ("requests", "2.0.0")}, project_version(root)))
    out = tmp_path / "out"
    with pytest.raises(ReleaseBuildError, match="not in the lock file"):
        build_release(root, out, runner, Path("syft"))
    assert not (out / CHECKSUMS).exists()
    assert not (out / MANIFEST).exists()
