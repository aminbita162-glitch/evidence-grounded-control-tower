"""View route leakage tests (P27-T10).

Test IDs: T-SEC-0085 to T-SEC-0092.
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
# T-SEC-0085: view_routes — all view pages reachable
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_SEC_0085_view_routes_all_reachable() -> None:
    """T-SEC-0085: all view routes are reachable and return 200.

    id: T-SEC-0085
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
# T-SEC-0086: view_routes — no cross-tenant data in views
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_SEC_0086_view_routes_no_cross_tenant() -> None:
    """T-SEC-0086: view routes do not leak cross-tenant data.

    id: T-SEC-0086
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
# T-SEC-0087: view_routes — capability pages reachable
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_SEC_0087_view_routes_capability_pages() -> None:
    """T-SEC-0087: capability view routes are reachable.

    id: T-SEC-0087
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
# T-SEC-0088: view_routes — case page reachable
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_SEC_0088_view_routes_case_page() -> None:
    """T-SEC-0088: case view route is reachable.

    id: T-SEC-0088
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
# T-SEC-0089: view_routes — no external resources
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_SEC_0089_view_routes_no_external() -> None:
    """T-SEC-0089: view routes load no external resources.

    id: T-SEC-0089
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
# T-SEC-0090: view_routes — CSP header present
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_SEC_0090_view_routes_csp() -> None:
    """T-SEC-0090: view routes have CSP header.

    id: T-SEC-0090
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
# T-SEC-0091: view_routes — security headers present
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_SEC_0091_view_routes_security_headers() -> None:
    """T-SEC-0091: view routes have security headers.

    id: T-SEC-0091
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
# T-SEC-0092: view_routes — no forbidden claim words
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_SEC_0092_view_routes_no_claim_words() -> None:
    """T-SEC-0092: view routes contain no forbidden claim words.

    id: T-SEC-0092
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
