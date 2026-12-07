"""Local release build (P32-T02).

``gate release-build`` performs every build step of the release workflow, so
the workflow only calls it: it builds the image from the lock file (base images
pinned by digest), saves the image archive, generates the CycloneDX SBOM with
the pinned syft, checks that the SBOM equals the lock file, writes a release
manifest and the SHA-256 checksums of every artifact.

Build provenance and signing need the hosting platform (V-12); a local build
cannot produce them, and the manifest records that. The release workflow
requests the provenance attestation after this command has run.

Artifacts are written to ``dist/release/`` (ignored by git).
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections.abc import Mapping
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Protocol

from packaging.utils import canonicalize_name

from tools.release import PACKAGE_NAME, project_version

__all__ = [
    "ARTIFACT_DIR",
    "ARTIFACTS",
    "CHECKSUMS",
    "IMAGE_ARCHIVE",
    "MANIFEST",
    "SBOM",
    "ReleaseBuildError",
    "base_image_digests",
    "build_release",
    "compare_sbom",
    "main",
    "sbom_packages",
    "verify_checksums",
    "write_checksums",
]

ARTIFACT_DIR = Path("dist") / "release"
IMAGE_ARCHIVE = "image.tar"
SBOM = "sbom.cdx.json"
MANIFEST = "release-manifest.json"
CHECKSUMS = "SHA256SUMS"
ARTIFACTS = (IMAGE_ARCHIVE, SBOM, MANIFEST)
PLATFORM = "linux/amd64"
RUNTIME_PREFIX = "/opt/runtime/"
_LOCATION = "syft:location:0:path"
_FROM_RE = re.compile(r"^FROM\s+(\S+)", re.MULTILINE)
_DIGEST_RE = re.compile(r"@sha256:[0-9a-f]{64}$")
_CHECKSUM_RE = re.compile(r"^([0-9a-f]{64})  (\S+)$")
_PROBE = (
    "import json, os, platform, sys; print(json.dumps({"
    "'implementation_name': sys.implementation.name, "
    "'implementation_version': platform.python_version(), "
    "'os_name': os.name, 'platform_machine': platform.machine(), "
    "'platform_python_implementation': platform.python_implementation(), "
    "'platform_release': platform.release(), 'platform_system': platform.system(), "
    "'platform_version': platform.version(), "
    "'python_full_version': platform.python_version(), "
    "'python_version': '.'.join(platform.python_version_tuple()[:2]), "
    "'sys_platform': sys.platform}))"
)


class Runner(Protocol):
    """Run one command in *cwd* and return its standard output."""

    def __call__(self, cwd: Path, *command: str, timeout: int = 300) -> str: ...


class ReleaseBuildError(Exception):
    """A release build step failed or an artifact check did not hold."""


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def base_image_digests(dockerfile: str) -> list[str]:
    """Return every ``FROM`` image reference; each must be pinned by digest."""
    images = _FROM_RE.findall(dockerfile)
    if not images:
        raise ReleaseBuildError("Dockerfile has no FROM line")
    unpinned = [image for image in images if not _DIGEST_RE.search(image)]
    if unpinned:
        raise ReleaseBuildError(f"base image not pinned by digest: {', '.join(unpinned)}")
    return sorted(set(images))


def sbom_packages(sbom: object) -> tuple[set[tuple[str, str]], set[tuple[str, str]]]:
    """Split the SBOM's Python packages into the application runtime and the rest.

    The application runtime is the environment under ``/opt/runtime/`` that
    ``uv sync --frozen`` installs from the lock file; the rest belongs to the
    digest-pinned base image (its own installer, for example).
    """
    if not isinstance(sbom, dict) or sbom.get("bomFormat") != "CycloneDX":
        raise ReleaseBuildError("expected a CycloneDX SBOM")
    components = sbom.get("components")
    if not isinstance(components, list):
        raise ReleaseBuildError("SBOM has no component list")
    runtime: set[tuple[str, str]] = set()
    other: set[tuple[str, str]] = set()
    for component in components:
        if not isinstance(component, dict):
            continue
        purl = component.get("purl")
        if not isinstance(purl, str) or not purl.startswith("pkg:pypi/"):
            continue
        name, version = component.get("name"), component.get("version")
        if not isinstance(name, str) or not isinstance(version, str):
            raise ReleaseBuildError(f"SBOM component without name or version: {purl}")
        location = ""
        properties = component.get("properties")
        if isinstance(properties, list):
            for item in properties:
                if isinstance(item, dict) and item.get("name") == _LOCATION:
                    location = str(item.get("value", ""))
        entry = (canonicalize_name(name), version)
        (runtime if location.startswith(RUNTIME_PREFIX) else other).add(entry)
    return runtime, other


def compare_sbom(sbom: object, locked: set[tuple[str, str]], version: str) -> list[str]:
    """Return the differences between the SBOM runtime and the lock file.

    The runtime must hold exactly the locked runtime packages plus the project
    itself at *version*: nothing missing and nothing more.
    """
    runtime, _ = sbom_packages(sbom)
    project = canonicalize_name(PACKAGE_NAME)
    own = {entry for entry in runtime if entry[0] == project}
    rest = runtime - own
    errors = [f"locked package missing from SBOM: {n} {v}" for n, v in sorted(locked - rest)]
    errors += [f"SBOM package not in the lock file: {n} {v}" for n, v in sorted(rest - locked)]
    if own != {(project, version)}:
        found = ", ".join(f"{n} {v}" for n, v in sorted(own)) or "none"
        errors.append(f"project package in SBOM is {found}, expected {project} {version}")
    return errors


def write_checksums(directory: Path, names: tuple[str, ...] = ARTIFACTS) -> Path:
    """Write ``SHA256SUMS`` (``<sha256>  <name>`` per line, sorted by name)."""
    lines = [f"{_sha256(directory / name)}  {name}" for name in sorted(names)]
    target = directory / CHECKSUMS
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def verify_checksums(directory: Path) -> list[str]:
    """Return the artifacts whose content no longer matches ``SHA256SUMS``."""
    path = directory / CHECKSUMS
    if not path.is_file():
        return [f"missing {CHECKSUMS}"]
    errors: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = _CHECKSUM_RE.match(line)
        if match is None:
            errors.append(f"malformed checksum line: {line!r}")
            continue
        artifact = directory / match.group(2)
        if not artifact.is_file():
            errors.append(f"missing artifact: {match.group(2)}")
        elif _sha256(artifact) != match.group(1):
            errors.append(f"checksum mismatch: {match.group(2)}")
    return errors


def _locked_runtime(export: str, environment: Mapping[str, str]) -> set[tuple[str, str]]:
    from tools.gate.gates.image import ImageGateError, locked_runtime

    try:
        return locked_runtime(export, dict(environment))
    except ImageGateError as exc:
        raise ReleaseBuildError(str(exc)) from exc


def build_release(root: Path, out: Path, run: Runner, syft: Path) -> dict[str, object]:
    """Build the release artifacts into *out* and return the manifest.

    *run* executes one command (``run(cwd, *command, timeout=...)``) and
    returns its standard output; it raises on a non-zero exit.
    """
    version = project_version(root)
    bases = base_image_digests((root / "Dockerfile").read_text(encoding="utf-8"))
    commit = run(root, "git", "rev-parse", "HEAD").strip()
    tag = f"control-tower-release:{commit}"
    out.mkdir(parents=True, exist_ok=True)
    for stale in (*ARTIFACTS, CHECKSUMS):
        (out / stale).unlink(missing_ok=True)
    run(
        root,
        "docker",
        "build",
        "--platform",
        PLATFORM,
        "--provenance=false",
        "--tag",
        tag,
        ".",
        timeout=900,
    )
    image_id = run(root, "docker", "image", "inspect", "--format", "{{.Id}}", tag).strip()
    environment = json.loads(
        run(root, "docker", "run", "--rm", "--network=none", tag, "python", "-c", _PROBE)
    )
    run(root, "docker", "save", "--output", str(out / IMAGE_ARCHIVE), tag, timeout=600)
    sbom_path = out / SBOM
    run(
        root,
        str(syft),
        "scan",
        f"docker-archive:{out / IMAGE_ARCHIVE}",
        "--output",
        f"cyclonedx-json={sbom_path}",
        timeout=600,
    )
    export = run(
        root,
        "uv",
        "export",
        "--frozen",
        "--no-dev",
        "--no-emit-project",
        "--no-hashes",
        "--no-annotate",
    )
    sbom = json.loads(sbom_path.read_text(encoding="utf-8"))
    errors = compare_sbom(sbom, _locked_runtime(export, environment), version)
    if errors:
        raise ReleaseBuildError("; ".join(errors))
    runtime, other = sbom_packages(sbom)
    manifest: dict[str, object] = {
        "version": version,
        "commit": commit,
        "platform": PLATFORM,
        "image_id": image_id,
        "base_images": bases,
        "runtime_packages": len(runtime),
        "base_image_python_packages": [f"{n} {v}" for n, v in sorted(other)],
        "sbom_equals_lock": True,
        "provenance": "not available in a local build; requested by the release workflow",
        "signing": "not available in a local build; recorded in the release record (V-12)",
        "artifacts": [
            {"name": name, "sha256": _sha256(out / name)} for name in (IMAGE_ARCHIVE, SBOM)
        ],
    }
    (out / MANIFEST).write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", "utf-8")
    write_checksums(out)
    problems = verify_checksums(out)
    if problems:
        raise ReleaseBuildError("; ".join(problems))
    return manifest


def _default_run(cwd: Path, *command: str, timeout: int = 300) -> str:
    from tools.gate.gates.image import ImageGateError, _run

    try:
        return _run(cwd, *command, timeout=timeout)
    except ImageGateError as exc:
        raise ReleaseBuildError(str(exc)) from exc


def main() -> int:
    """Run the local release build from the project root."""
    from tools.gate.gates.image import ImageGateError, _install

    root = Path.cwd().resolve()
    try:
        with TemporaryDirectory(prefix="control-tower-release-") as temporary:
            syft = _install("syft", Path(temporary))
            manifest = build_release(root, root / ARTIFACT_DIR, _default_run, syft)
    except (ReleaseBuildError, ImageGateError, OSError, ValueError) as exc:
        print(f"release-build: {exc}", file=sys.stderr)
        return 1
    print(
        f"release-build: version {manifest['version']} image {manifest['image_id']} "
        f"artifacts in {ARTIFACT_DIR}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
