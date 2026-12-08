"""Runtime route catalogue rendering tests (P38-T05).

Test IDs: T-VIW-0287 to T-VIW-0290.
Covers: the catalogue renders plain route data; the /api-docs page lists
every live view route; the page links to the interactive OpenAPI
documentation; the catalogue view imports no kernel or api module.

Spec: Part 3 §3.17; P38-T05.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from views.apidocs import INTERACTIVE_DOCS_URL, render_api_catalogue
from views.app import create_view_app

_REPO_ROOT = Path(__file__).resolve().parents[2]
_APIDOCS = _REPO_ROOT / "views" / "apidocs.py"


def _routes() -> list[dict[str, str]]:
    """Return the plain-data route list of the view app."""
    app = create_view_app()
    routes: list[dict[str, str]] = []
    for route in app.routes:
        if not isinstance(route, APIRoute):
            continue
        for method in route.methods or ():
            if method == "HEAD":
                continue
            routes.append(
                {
                    "method": method,
                    "path": route.path,
                    "operation_id": route.name,
                    "summary": route.summary or route.name,
                }
            )
    return routes


# ---------------------------------------------------------------------------
# T-VIW-0287 — catalogue renders plain route data
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0287_catalogue_renders_routes() -> None:
    """T-VIW-0287: catalogue renders routes.

    id: T-VIW-0287
    title: catalogue renders plain route data
    purpose: Verify the render function turns route data into a table
    level: fast
    requirement: P38-T05
    input: a two-entry route list
    expected: the rendered body contains both methods, paths and summaries
    risk: the catalogue drops or mangles route entries
    capability: views
    """
    body = render_api_catalogue(
        [
            {
                "method": "GET",
                "path": "/board",
                "operation_id": "board_page",
                "summary": "Control Tower Board page",
            },
            {
                "method": "GET",
                "path": "/cases/{case_id}",
                "operation_id": "case_page",
                "summary": "Case timeline and evidence page",
            },
        ]
    )
    assert "GET" in body
    assert "/board" in body
    assert "/cases/{case_id}" in body
    assert "board_page" in body
    assert "Case timeline and evidence page" in body


# ---------------------------------------------------------------------------
# T-VIW-0288 — the page lists every live view route
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0288_page_lists_live_routes() -> None:
    """T-VIW-0288: page lists live routes.

    id: T-VIW-0288
    title: the api-docs page lists every live view route
    purpose: Verify the rendered page covers the full live route table
    level: fast
    requirement: P38-T05
    input: a client of the view app requesting /api-docs
    expected: every live view route path appears in the rendered page
    risk: a runtime route is not rendered on the documentation page
    capability: views
    """
    client = TestClient(create_view_app())
    resp = client.get("/api-docs")
    assert resp.status_code == 200
    for route in _routes():
        assert route["path"] in resp.text, route["path"]
    assert resp.text.count("<tr>") >= len(_routes())


# ---------------------------------------------------------------------------
# T-VIW-0289 — the page links to the interactive OpenAPI documentation
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0289_page_links_interactive_docs() -> None:
    """T-VIW-0289: page links interactive docs.

    id: T-VIW-0289
    title: the api-docs page links to the interactive OpenAPI documentation
    purpose: Verify the page exposes the interactive documentation entry point
    level: fast
    requirement: P38-T05, Part 3 §3.17
    input: the rendered /api-docs page
    expected: a link to /api/v1/docs is present
    risk: a reader cannot reach the interactive contract
    capability: views
    """
    client = TestClient(create_view_app())
    resp = client.get("/api-docs")
    assert f'href="{INTERACTIVE_DOCS_URL}"' in resp.text


# ---------------------------------------------------------------------------
# T-VIW-0290 — the catalogue view imports no kernel or api module
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0290_catalogue_layering_clean() -> None:
    """T-VIW-0290: catalogue layering clean.

    id: T-VIW-0290
    title: the catalogue view imports no kernel or api module
    purpose: Verify the rendering layer stays above the layer boundary
    level: fast
    requirement: P38-T05, Part 3 §3.17
    input: the imports of views/apidocs.py
    expected: no import of kernel, api, tools or adapters
    risk: a view module reaches across the architecture boundary
    capability: views
    """
    tree = ast.parse(_APIDOCS.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or ""]
        else:
            continue
        for name in names:
            assert not name.startswith(("kernel", "api", "tools", "adapters")), name
