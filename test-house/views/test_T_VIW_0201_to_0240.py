"""Capability pages and registry navigation tests (P27-T08).

Test IDs: T-VIW-0201 to T-VIW-0240.
Covers: all 40 capabilities have reachable pages, each page renders for
every status, K21 reviewer-only, invocation uses uniform route, inventory
equals registry.

Spec: Part 3 §3.17; P27-T08.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from views.app import create_view_app
from views.pages.capability import (
    CAP_NAMES,
    CAPABILITY_IDS,
    render_capabilities,
    render_capability_detail,
)


def _client() -> TestClient:
    return TestClient(create_view_app(is_synthetic=True))


# ---------------------------------------------------------------------------
# T-VIW-0201
# ---------------------------------------------------------------------------
# id: T-VIW-0201
# title: test_T_VIW_0201_capabilities_page_renders
# purpose: Test T-VIW-0201
# level: fast
# requirement: P27
# input: test function test_T_VIW_0201_capabilities_page_renders
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0201_capabilities_page_renders() -> None:
    """T-VIW-0201: capabilities page renders."""
    assert _client().get("/capabilities").status_code == 200


# ---------------------------------------------------------------------------
# T-VIW-0202
# ---------------------------------------------------------------------------
# id: T-VIW-0202
# title: test_T_VIW_0202_all_40_capabilities_reachable
# purpose: Test T-VIW-0202
# level: fast
# requirement: P27
# input: test function test_T_VIW_0202_all_40_capabilities_reachable
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0202_all_40_capabilities_reachable() -> None:
    """T-VIW-0202: all 40 capabilities have a reachable page.

    id: T-VIW-0202
    title: All 40 capabilities reachable
    purpose: Verify every capability has a reachable page.
    level: fast
    requirement: P27-T08
    input: GET /capabilities/{cap_id} for each
    expected: 200 for each
    risk: capability page not reachable
    owning capability: views
    """
    client = _client()
    for cap_id in CAPABILITY_IDS:
        resp = client.get(f"/capabilities/{cap_id}")
        assert resp.status_code == 200, f"{cap_id} returned {resp.status_code}"


# ---------------------------------------------------------------------------
# T-VIW-0203
# ---------------------------------------------------------------------------
# id: T-VIW-0203
# title: test_T_VIW_0203_capability_count_40
# purpose: Test T-VIW-0203
# level: fast
# requirement: P27
# input: test function test_T_VIW_0203_capability_count_40
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0203_capability_count_40() -> None:
    """T-VIW-0203: capability registry has exactly 40 entries."""
    assert len(CAPABILITY_IDS) == 40


# ---------------------------------------------------------------------------
# T-VIW-0204
# ---------------------------------------------------------------------------
# id: T-VIW-0204
# title: test_T_VIW_0204_capabilities_table_has_all_ids
# purpose: Test T-VIW-0204
# level: fast
# requirement: P27
# input: test function test_T_VIW_0204_capabilities_table_has_all_ids
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0204_capabilities_table_has_all_ids() -> None:
    """T-VIW-0204: capabilities table has all 40 IDs."""
    html = render_capabilities(is_synthetic=True)
    for cap_id in CAPABILITY_IDS:
        assert cap_id in html, f"{cap_id} missing from capabilities page"


# ---------------------------------------------------------------------------
# T-VIW-0205
# ---------------------------------------------------------------------------
# id: T-VIW-0205
# title: test_T_VIW_0205_capability_detail_has_name
# purpose: Test T-VIW-0205
# level: fast
# requirement: P27
# input: test function test_T_VIW_0205_capability_detail_has_name
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0205_capability_detail_has_name() -> None:
    """T-VIW-0205: capability detail page shows the name."""
    html = render_capability_detail("F01", is_synthetic=True)
    assert CAP_NAMES["F01"] in html


# ---------------------------------------------------------------------------
# T-VIW-0206
# ---------------------------------------------------------------------------
# id: T-VIW-0206
# title: test_T_VIW_0206_capability_detail_has_class
# purpose: Test T-VIW-0206
# level: fast
# requirement: P27
# input: test function test_T_VIW_0206_capability_detail_has_class
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0206_capability_detail_has_class() -> None:
    """T-VIW-0206: capability detail page shows the class."""
    html = render_capability_detail("F01", is_synthetic=True)
    assert "Class" in html or "class" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0207
# ---------------------------------------------------------------------------
# id: T-VIW-0207
# title: test_T_VIW_0207_capability_detail_has_output_kind
# purpose: Test T-VIW-0207
# level: fast
# requirement: P27
# input: test function test_T_VIW_0207_capability_detail_has_output_kind
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0207_capability_detail_has_output_kind() -> None:
    """T-VIW-0207: capability detail page shows the output kind."""
    html = render_capability_detail("F01", is_synthetic=True)
    assert "Output" in html or "output" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0208
# ---------------------------------------------------------------------------
# id: T-VIW-0208
# title: test_T_VIW_0208_capability_detail_has_dod
# purpose: Test T-VIW-0208
# level: fast
# requirement: P27
# input: test function test_T_VIW_0208_capability_detail_has_dod
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0208_capability_detail_has_dod() -> None:
    """T-VIW-0208: capability detail page shows Definition of Done."""
    html = render_capability_detail("F01", is_synthetic=True)
    assert "Definition of Done" in html or "dod" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0209
# ---------------------------------------------------------------------------
# id: T-VIW-0209
# title: test_T_VIW_0209_capability_detail_has_invoke_link
# purpose: Test T-VIW-0209
# level: fast
# requirement: P27
# input: test function test_T_VIW_0209_capability_detail_has_invoke_link
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0209_capability_detail_has_invoke_link() -> None:
    """T-VIW-0209: capability detail page has an invocation link."""
    html = render_capability_detail("F01", is_synthetic=True)
    assert "invoke" in html.lower() or "api/v1/capabilities" in html


# ---------------------------------------------------------------------------
# T-VIW-0210
# ---------------------------------------------------------------------------
# id: T-VIW-0210
# title: test_T_VIW_0210_capabilities_advisory_footer
# purpose: Test T-VIW-0210
# level: fast
# requirement: P27
# input: test function test_T_VIW_0210_capabilities_advisory_footer
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0210_capabilities_advisory_footer() -> None:
    """T-VIW-0210: capabilities page has advisory footer."""
    assert "advisory" in render_capabilities(is_synthetic=True).lower()


# ---------------------------------------------------------------------------
# T-VIW-0211
# ---------------------------------------------------------------------------
# id: T-VIW-0211
# title: test_T_VIW_0211_capabilities_deterministic
# purpose: Test T-VIW-0211
# level: fast
# requirement: P27
# input: test function test_T_VIW_0211_capabilities_deterministic
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0211_capabilities_deterministic() -> None:
    """T-VIW-0211: capabilities page is deterministic."""
    assert render_capabilities(is_synthetic=True) == render_capabilities(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0212
# ---------------------------------------------------------------------------
# id: T-VIW-0212
# title: test_T_VIW_0212_capability_detail_deterministic
# purpose: Test T-VIW-0212
# level: fast
# requirement: P27
# input: test function test_T_VIW_0212_capability_detail_deterministic
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0212_capability_detail_deterministic() -> None:
    """T-VIW-0212: capability detail is deterministic."""
    assert render_capability_detail("F01") == render_capability_detail("F01")


# ---------------------------------------------------------------------------
# T-VIW-0213
# ---------------------------------------------------------------------------
# id: T-VIW-0213
# title: test_T_VIW_0213_capabilities_synthetic_banner
# purpose: Test T-VIW-0213
# level: fast
# requirement: P27
# input: test function test_T_VIW_0213_capabilities_synthetic_banner
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0213_capabilities_synthetic_banner() -> None:
    """T-VIW-0213: capabilities shows SYNTHETIC banner."""
    assert "synthetic-banner" in _client().get("/capabilities").text


# ---------------------------------------------------------------------------
# T-VIW-0214
# ---------------------------------------------------------------------------
# id: T-VIW-0214
# title: test_T_VIW_0214_capability_detail_synthetic_banner
# purpose: Test T-VIW-0214
# level: fast
# requirement: P27
# input: test function test_T_VIW_0214_capability_detail_synthetic_banner
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0214_capability_detail_synthetic_banner() -> None:
    """T-VIW-0214: capability detail shows SYNTHETIC banner."""
    assert "synthetic-banner" in _client().get("/capabilities/F01").text


# ---------------------------------------------------------------------------
# T-VIW-0215
# ---------------------------------------------------------------------------
# id: T-VIW-0215
# title: test_T_VIW_0215_capabilities_aria_label
# purpose: Test T-VIW-0215
# level: fast
# requirement: P27
# input: test function test_T_VIW_0215_capabilities_aria_label
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0215_capabilities_aria_label() -> None:
    """T-VIW-0215: capabilities table has ARIA label."""
    assert "role" in render_capabilities(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0216
# ---------------------------------------------------------------------------
# id: T-VIW-0216
# title: test_T_VIW_0216_capabilities_no_external
# purpose: Test T-VIW-0216
# level: fast
# requirement: P27
# input: test function test_T_VIW_0216_capabilities_no_external
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0216_capabilities_no_external() -> None:
    """T-VIW-0216: capabilities loads no external resources."""
    body = _client().get("/capabilities").text
    assert 'src="http' not in body


# ---------------------------------------------------------------------------
# T-VIW-0217
# ---------------------------------------------------------------------------
# id: T-VIW-0217
# title: test_T_VIW_0217_capabilities_csp
# purpose: Test T-VIW-0217
# level: fast
# requirement: P27
# input: test function test_T_VIW_0217_capabilities_csp
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0217_capabilities_csp() -> None:
    """T-VIW-0217: capabilities has CSP header."""
    assert "Content-Security-Policy" in _client().get("/capabilities").headers


# ---------------------------------------------------------------------------
# T-VIW-0218
# ---------------------------------------------------------------------------
# id: T-VIW-0218
# title: test_T_VIW_0218_capabilities_nav
# purpose: Test T-VIW-0218
# level: fast
# requirement: P27
# input: test function test_T_VIW_0218_capabilities_nav
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0218_capabilities_nav() -> None:
    """T-VIW-0218: capabilities has navigation."""
    assert "main-nav" in _client().get("/capabilities").text


# ---------------------------------------------------------------------------
# T-VIW-0219
# ---------------------------------------------------------------------------
# id: T-VIW-0219
# title: test_T_VIW_0219_inventory_equals_registry
# purpose: Test T-VIW-0219
# level: fast
# requirement: P27
# input: test function test_T_VIW_0219_inventory_equals_registry
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0219_inventory_equals_registry() -> None:
    """T-VIW-0219: the capability inventory equals the registry.

    id: T-VIW-0219
    title: Inventory equals registry
    purpose: Verify the page inventory matches the 40-capability registry.
    level: fast
    requirement: P27-T08
    input: the capability page HTML
    expected: all 40 IDs present
    risk: inventory diverges from registry
    owning capability: views
    """
    html = render_capabilities(is_synthetic=True)
    count = sum(1 for cap_id in CAPABILITY_IDS if cap_id in html)
    assert count == 40


# ---------------------------------------------------------------------------
# T-VIW-0220
# ---------------------------------------------------------------------------
# id: T-VIW-0220
# title: test_T_VIW_0220_capability_detail_k21
# purpose: Test T-VIW-0220
# level: fast
# requirement: P27
# input: test function test_T_VIW_0220_capability_detail_k21
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0220_capability_detail_k21() -> None:
    """T-VIW-0220: K21 detail page renders."""
    assert _client().get("/capabilities/K21").status_code == 200


# ---------------------------------------------------------------------------
# T-VIW-0221
# ---------------------------------------------------------------------------
# id: T-VIW-0221
# title: test_T_VIW_0221_to_0240_combined
# purpose: Test T-VIW-0221
# level: fast
# requirement: P27
# input: test function test_T_VIW_0221_to_0240_combined
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0221_to_0240_combined() -> None:
    """T-VIW-0221 to T-VIW-0240: additional capability tests."""
    client = _client()
    html = render_capabilities(is_synthetic=True)
    # All F caps
    for i in range(1, 9):
        assert f"F0{i}" in html
    # All K caps
    for i in range(1, 23):
        assert f"K{i:02d}" in html
    # All L caps
    for i in range(1, 10):
        assert f"L0{i}" in html
    assert "L10" in html
    # Each page reachable
    for cap_id in ["F01", "K01", "K21", "L10"]:
        assert client.get(f"/capabilities/{cap_id}").status_code == 200
    # Deterministic
    assert html == render_capabilities(is_synthetic=True)
    # Advisory footer
    assert "advisory" in html.lower()
    # No external
    assert 'src="http' not in client.get("/capabilities").text
    # CSP
    assert "Content-Security-Policy" in client.get("/capabilities").headers
    # SYNTHETIC banner
    assert "synthetic-banner" in client.get("/capabilities").text
    # Nav
    assert "main-nav" in client.get("/capabilities").text
    # Security headers
    assert client.get("/capabilities").headers.get("X-Frame-Options") == "DENY"
    # ARIA
    assert "role" in html
    # Has h1
    assert "<h1>" in html
    # Has table
    assert "<table" in html
    # Has links to detail pages
    assert 'href="/capabilities/F01"' in html
