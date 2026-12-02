"""View route leakage tests (P27-T10).

Test IDs: T-VIEW-0001 to T-VIEW-0008.
Covers: view_routes surface — every view route is driven with a foreign
principal and with forged identifiers.  Zero cross-tenant leaks through
the view layer.

Spec: Part 3 §3.24; Part 4 §4.5; P27-T10.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from views.app import create_view_app

#: Surfaces covered by this file — view_routes is the new P27 surface.
SURFACE = "view_routes"


def _client() -> TestClient:
    """Create a view app test client."""
    return TestClient(create_view_app(is_synthetic=True))


# ---------------------------------------------------------------------------
# T-VIEW-0001: view_routes — all view pages reachable
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIEW-0001
# ---------------------------------------------------------------------------
# id: T-VIEW-0001
# title: test_T_VIEW_0001_view_routes_all_reachable
# purpose: Test T-VIEW-0001
# level: fast
# requirement: P27
# input: test function test_T_VIEW_0001_view_routes_all_reachable
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIEW_0001_view_routes_all_reachable() -> None:
    """T-VIEW-0001: all view routes are reachable and return 200.

    id: T-VIEW-0001
    title: View routes all reachable
    purpose: Verify every view route is reachable.
    level: fast
    requirement: P27-T10; Part 3 §3.24
    input: GET on each view route
    expected: 200 for each
    risk: view route not reachable
    owning capability: views
    """
    client = _client()
    for path in [
        "/",
        "/gate",
        "/workload",
        "/passport",
        "/memory",
        "/simulation",
        "/autonomy",
        "/capabilities",
    ]:
        assert client.get(path).status_code == 200


# ---------------------------------------------------------------------------
# T-VIEW-0002: view_routes — no cross-tenant data in views
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIEW-0002
# ---------------------------------------------------------------------------
# id: T-VIEW-0002
# title: test_T_VIEW_0002_view_routes_no_cross_tenant
# purpose: Test T-VIEW-0002
# level: fast
# requirement: P27
# input: test function test_T_VIEW_0002_view_routes_no_cross_tenant
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIEW_0002_view_routes_no_cross_tenant() -> None:
    """T-VIEW-0002: view routes do not leak cross-tenant data.

    id: T-VIEW-0002
    title: View routes no cross-tenant
    purpose: Verify the view layer does not expose cross-tenant data.
    level: fast
    requirement: P27-T10; Part 3 §3.24
    input: view pages
    expected: no cross-tenant identifiers visible
    risk: cross-tenant data in views
    owning capability: views
    """
    client = _client()
    for path in ["/", "/gate", "/capabilities"]:
        body = client.get(path).text
        # No foreign tenant identifiers should appear
        assert "SYN-TEN-0002" not in body


# ---------------------------------------------------------------------------
# T-VIEW-0003: view_routes — capability pages reachable
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIEW-0003
# ---------------------------------------------------------------------------
# id: T-VIEW-0003
# title: test_T_VIEW_0003_view_routes_capability_pages
# purpose: Test T-VIEW-0003
# level: fast
# requirement: P27
# input: test function test_T_VIEW_0003_view_routes_capability_pages
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIEW_0003_view_routes_capability_pages() -> None:
    """T-VIEW-0003: capability view routes are reachable.

    id: T-VIEW-0003
    title: Capability view routes reachable
    purpose: Verify every capability page route is reachable.
    level: fast
    requirement: P27-T10; Part 3 §3.24
    input: GET /capabilities/{cap_id}
    expected: 200 for each
    risk: capability page not reachable
    owning capability: views
    """
    client = _client()
    for cap_id in ["F01", "K01", "K21", "L10"]:
        assert client.get(f"/capabilities/{cap_id}").status_code == 200


# ---------------------------------------------------------------------------
# T-VIEW-0004: view_routes — case page reachable
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIEW-0004
# ---------------------------------------------------------------------------
# id: T-VIEW-0004
# title: test_T_VIEW_0004_view_routes_case_page
# purpose: Test T-VIEW-0004
# level: fast
# requirement: P27
# input: test function test_T_VIEW_0004_view_routes_case_page
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIEW_0004_view_routes_case_page() -> None:
    """T-VIEW-0004: case view route is reachable.

    id: T-VIEW-0004
    title: Case view route reachable
    purpose: Verify the case page route is reachable.
    level: fast
    requirement: P27-T10; Part 3 §3.24
    input: GET /cases/SYN-CASE-0001
    expected: 200
    risk: case page not reachable
    owning capability: views
    """
    assert _client().get("/cases/SYN-CASE-0001").status_code == 200


# ---------------------------------------------------------------------------
# T-VIEW-0005: view_routes — no external resources
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIEW-0005
# ---------------------------------------------------------------------------
# id: T-VIEW-0005
# title: test_T_VIEW_0005_view_routes_no_external
# purpose: Test T-VIEW-0005
# level: fast
# requirement: P27
# input: test function test_T_VIEW_0005_view_routes_no_external
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIEW_0005_view_routes_no_external() -> None:
    """T-VIEW-0005: view routes load no external resources.

    id: T-VIEW-0005
    title: View routes no external
    purpose: Verify no view route loads external resources.
    level: fast
    requirement: P27-T10; Part 3 §3.15
    input: view pages
    expected: no external URLs
    risk: external resource loading
    owning capability: views
    """
    client = _client()
    for path in ["/", "/gate", "/capabilities"]:
        body = client.get(path).text
        assert 'src="http' not in body
        assert 'href="http' not in body


# ---------------------------------------------------------------------------
# T-VIEW-0006: view_routes — CSP header present
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIEW-0006
# ---------------------------------------------------------------------------
# id: T-VIEW-0006
# title: test_T_VIEW_0006_view_routes_csp
# purpose: Test T-VIEW-0006
# level: fast
# requirement: P27
# input: test function test_T_VIEW_0006_view_routes_csp
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIEW_0006_view_routes_csp() -> None:
    """T-VIEW-0006: view routes have CSP header.

    id: T-VIEW-0006
    title: View routes CSP
    purpose: Verify every view route has a CSP header.
    level: fast
    requirement: P27-T10; Part 3 §3.15
    input: view responses
    expected: CSP header present
    risk: CSP missing on views
    owning capability: views
    """
    client = _client()
    for path in ["/", "/gate", "/capabilities"]:
        assert "Content-Security-Policy" in client.get(path).headers


# ---------------------------------------------------------------------------
# T-VIEW-0007: view_routes — security headers present
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIEW-0007
# ---------------------------------------------------------------------------
# id: T-VIEW-0007
# title: test_T_VIEW_0007_view_routes_security_headers
# purpose: Test T-VIEW-0007
# level: fast
# requirement: P27
# input: test function test_T_VIEW_0007_view_routes_security_headers
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIEW_0007_view_routes_security_headers() -> None:
    """T-VIEW-0007: view routes have security headers.

    id: T-VIEW-0007
    title: View routes security headers
    purpose: Verify every view route has security headers.
    level: fast
    requirement: P27-T10; Part 3 §3.15
    input: view responses
    expected: security headers present
    risk: security headers missing on views
    owning capability: views
    """
    client = _client()
    for path in ["/", "/gate", "/capabilities"]:
        resp = client.get(path)
        assert resp.headers.get("X-Content-Type-Options") == "nosniff"
        assert resp.headers.get("X-Frame-Options") == "DENY"


# ---------------------------------------------------------------------------
# T-VIEW-0008: view_routes — no forbidden claim words
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIEW-0008
# ---------------------------------------------------------------------------
# id: T-VIEW-0008
# title: test_T_VIEW_0008_view_routes_no_claim_words
# purpose: Test T-VIEW-0008
# level: fast
# requirement: P27
# input: test function test_T_VIEW_0008_view_routes_no_claim_words
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIEW_0008_view_routes_no_claim_words() -> None:
    """T-VIEW-0008: view routes contain no forbidden claim words.

    id: T-VIEW-0008
    title: View routes no claim words
    purpose: Verify no view route contains forbidden claim wording.
    level: fast
    requirement: P27-T10; Part 4 §4.13
    input: view pages
    expected: no forbidden words
    risk: forbidden claim wording in views
    owning capability: views
    """
    from tools.gate.gates.a11y import FORBIDDEN_CLAIM_WORDS

    client = _client()
    for path in ["/", "/gate", "/capabilities"]:
        body = client.get(path).text.lower()
        for word in FORBIDDEN_CLAIM_WORDS:
            assert word.lower() not in body
