"""OpenAPI matches live routes (P38-T05).

Test IDs: T-API-0082 to T-API-0085.
Covers: every live runtime route of the API app appears in the OpenAPI
document with every method; every documented operation carries an
operationId and a summary; the evidence stream route is documented with
its error responses; the interactive documentation and the raw OpenAPI
document are served.

Spec: Part 3 §3.17; P38-T05.
"""

from __future__ import annotations

from pathlib import Path
from typing import cast

import pytest
from fastapi import FastAPI
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from api.app import API_PREFIX, AppPorts, create_app
from api.stream import register_stream_routes

_REPO_ROOT = Path(__file__).resolve().parents[2]


def _app() -> FastAPI:
    """Return the runtime API app with every route registered."""
    app = create_app(AppPorts())
    register_stream_routes(app)
    return app


def _api_routes(app: FastAPI) -> list[APIRoute]:
    """Return the API routes of *app*."""
    return [r for r in app.routes if isinstance(r, APIRoute)]


def _spec(app: FastAPI) -> dict[str, object]:
    """Return the OpenAPI spec of *app*."""
    return cast("dict[str, object]", app.openapi())


# ---------------------------------------------------------------------------
# T-API-0082 — every live route is documented
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0082_live_routes_in_openapi() -> None:
    """T-API-0082: live routes in OpenAPI.

    id: T-API-0082
    title: every live runtime route appears in the OpenAPI document
    purpose: Verify the OpenAPI document matches the live route table
    level: fast
    requirement: P38-T05, Part 3 §3.17
    input: the runtime API app with all routes registered
    expected: every (method, path) of every APIRoute exists in the OpenAPI paths
    risk: a live route is missing from the published contract
    capability: api-foundation
    """
    app = _app()
    spec = _spec(app)
    paths = cast("dict[str, dict[str, object]]", spec.get("paths", {}))
    missing: list[str] = []
    for route in _api_routes(app):
        assert route.path in paths, route.path
        for method in route.methods or ():
            if method == "HEAD":
                continue
            operation = paths[route.path]
            if method.lower() not in operation:
                missing.append(f"{method} {route.path}")
    assert missing == []


# ---------------------------------------------------------------------------
# T-API-0083 — every operation carries an operationId and a summary
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0083_operations_annotated() -> None:
    """T-API-0083: operations annotated.

    id: T-API-0083
    title: every OpenAPI operation carries an operationId and a summary
    purpose: Verify the OpenAPI 3 annotations are complete on every operation
    level: fast
    requirement: P38-T05, Part 3 §3.17
    input: the OpenAPI document of the runtime app
    expected: each operation has a non-empty operationId and summary
    risk: an undocumented operation is unusable for client generation
    capability: api-foundation
    """
    spec = _spec(_app())
    paths = cast("dict[str, dict[str, object]]", spec.get("paths", {}))
    annotated = 0
    for path, item in paths.items():
        for key, operation in item.items():
            if key in ("parameters", "servers"):
                continue
            assert isinstance(operation, dict), (path, key)
            op_id = operation.get("operationId")
            summary = operation.get("summary")
            assert isinstance(op_id, str) and op_id, (path, key)
            assert isinstance(summary, str) and summary, (path, key)
            annotated += 1
    assert annotated > 0


# ---------------------------------------------------------------------------
# T-API-0084 — the evidence stream route is documented with error responses
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0084_stream_route_documented() -> None:
    """T-API-0084: stream route documented.

    id: T-API-0084
    title: the evidence stream route is documented with its error responses
    purpose: Verify the P38-T01 stream route is part of the published contract
    level: fast
    requirement: P38-T05, P38-T01
    input: the OpenAPI document of the runtime app
    expected: the stream path documents GET, operationId, 400 and 404 responses
    risk: the stream route ships without a contract
    capability: api-foundation
    """
    spec = _spec(_app())
    paths = cast("dict[str, dict[str, object]]", spec.get("paths", {}))
    stream_path = f"{API_PREFIX}/cases/{{case_id}}/evidence/stream"
    assert stream_path in paths
    get = paths[stream_path]
    operation = cast("dict[str, object]", get.get("get"))
    assert operation is not None
    assert operation["operationId"] == "stream_case_evidence"
    responses = cast("dict[str, object]", operation.get("responses"))
    assert "400" in responses
    assert "404" in responses


# ---------------------------------------------------------------------------
# T-API-0085 — interactive documentation is served
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0085_docs_served() -> None:
    """T-API-0085: docs served.

    id: T-API-0085
    title: interactive documentation and raw OpenAPI document are served
    purpose: Verify the Swagger UI and the OpenAPI JSON are reachable
    level: fast
    requirement: P38-T05, Part 3 §3.17
    input: a client of the runtime app
    expected: GET /api/v1/docs and GET /api/v1/openapi.json return 200
    risk: the interactive documentation is unreachable
    capability: api-foundation
    """
    client = TestClient(_app())
    docs = client.get(f"{API_PREFIX}/docs")
    assert docs.status_code == 200
    assert "swagger" in docs.text.lower()
    raw = client.get(f"{API_PREFIX}/openapi.json")
    assert raw.status_code == 200
    assert raw.json()["openapi"].startswith("3.")
