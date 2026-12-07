"""Regression test for DEF-0001: API version read from package metadata.

Test IDs: T-API-0073.
Covers: the OpenAPI document and the build-info endpoint report the version
of the installed package metadata instead of a hard-coded string.

Spec: Part 4 §4.6; P32-T01; docs/defects/DEF-0001.json.
"""

from __future__ import annotations

import sys
from collections.abc import Iterable
from importlib.metadata import Distribution, DistributionFinder
from importlib.metadata import version as metadata_version
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.app import API_PREFIX, AppPorts, create_app

PACKAGE_NAME = "amincustoms-control-tower"
_SENTINEL_VERSION = "9.8.7"


class _SentinelDistribution(Distribution):
    """Package metadata that reports a version no source file hard-codes."""

    def read_text(self, filename: str) -> str | None:
        if filename == "METADATA":
            return f"Metadata-Version: 2.1\nName: {PACKAGE_NAME}\nVersion: {_SENTINEL_VERSION}\n"
        return None

    def locate_file(self, path: str | object) -> Path:
        return Path(str(path))


class _SentinelFinder(DistributionFinder):
    """Meta-path finder that serves the sentinel distribution first."""

    def find_spec(self, *args: object, **kwargs: object) -> None:
        return None

    def find_distributions(
        self, context: DistributionFinder.Context | None = None
    ) -> Iterable[Distribution]:
        name = context.name if context is not None else None
        if name is None or name.replace("_", "-") == PACKAGE_NAME:
            return [_SentinelDistribution()]
        return []


# ---------------------------------------------------------------------------
# T-API-0073 — OpenAPI and build-info versions come from package metadata
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0073_version_from_package_metadata(monkeypatch: pytest.MonkeyPatch) -> None:
    """T-API-0073: OpenAPI and build-info versions come from package metadata.

    id: T-API-0073
    title: OpenAPI and build-info versions come from package metadata
    purpose: Regression test for DEF-0001; the API must not hard-code its version
    level: fast
    requirement: P32-T01, Part 4 §4.6
    input: package metadata reporting a sentinel version; app.openapi() and GET /api/v1/build-info
    expected: OpenAPI info.version and build-info version equal the package metadata version
    risk: a hard-coded version string diverges from the released package version
    capability: api-foundation
    """
    monkeypatch.setattr(sys, "meta_path", [_SentinelFinder(), *sys.meta_path])
    expected = metadata_version(PACKAGE_NAME)
    assert expected == _SENTINEL_VERSION

    app = create_app(AppPorts())
    info = app.openapi()["info"]
    assert info["version"] == expected

    resp = TestClient(app).get(f"{API_PREFIX}/build-info")
    assert resp.status_code == 200
    assert resp.json()["version"] == expected
