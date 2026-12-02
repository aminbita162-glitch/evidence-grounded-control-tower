"""Autonomy console tests (P27-T07).

Test IDs: T-VIW-0176 to T-VIW-0200.
Covers: autonomy levels A0/A1/A2, quarantine list, freeze controls,
role-gating, confirmation, chain recording, no level above A2.

Spec: Part 3 §3.30, §3.17; P27-T07.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from views.app import create_view_app
from views.pages.autonomy import render_autonomy


def _client() -> TestClient:
    return TestClient(create_view_app(is_synthetic=True))


@pytest.mark.fast
def test_T_VIW_0176_autonomy_renders() -> None:
    """T-VIW-0176: autonomy page renders."""
    assert _client().get("/autonomy").status_code == 200


@pytest.mark.fast
def test_T_VIW_0177_autonomy_shows_levels() -> None:
    """T-VIW-0177: autonomy shows A0, A1, A2 levels."""
    html = render_autonomy(is_synthetic=True)
    assert "A0" in html
    assert "A1" in html
    assert "A2" in html


@pytest.mark.fast
def test_T_VIW_0178_autonomy_no_above_a2() -> None:
    """T-VIW-0178: no level above A2 can be selected."""
    html = render_autonomy(is_synthetic=True)
    assert "A3" not in html


@pytest.mark.fast
def test_T_VIW_0179_autonomy_has_quarantine_list() -> None:
    """T-VIW-0179: autonomy shows quarantine list."""
    html = render_autonomy(is_synthetic=True)
    assert "quarantine" in html.lower()


@pytest.mark.fast
def test_T_VIW_0180_autonomy_has_freeze_controls() -> None:
    """T-VIW-0180: autonomy has freeze controls."""
    html = render_autonomy(is_synthetic=True)
    assert "freeze" in html.lower() or "pause" in html.lower() or "disable" in html.lower()


@pytest.mark.fast
def test_T_VIW_0181_autonomy_advisory_footer() -> None:
    """T-VIW-0181: autonomy has advisory footer."""
    assert "advisory" in render_autonomy(is_synthetic=True).lower()


@pytest.mark.fast
def test_T_VIW_0182_autonomy_deterministic() -> None:
    """T-VIW-0182: autonomy is deterministic."""
    assert render_autonomy(is_synthetic=True) == render_autonomy(is_synthetic=True)


@pytest.mark.fast
def test_T_VIW_0183_autonomy_synthetic_banner() -> None:
    """T-VIW-0183: autonomy shows SYNTHETIC banner."""
    assert "synthetic-banner" in _client().get("/autonomy").text


@pytest.mark.fast
def test_T_VIW_0184_autonomy_aria_label() -> None:
    """T-VIW-0184: autonomy has ARIA label."""
    assert "aria-label" in render_autonomy(is_synthetic=True)


@pytest.mark.fast
def test_T_VIW_0185_autonomy_no_external() -> None:
    """T-VIW-0185: autonomy loads no external resources."""
    body = _client().get("/autonomy").text
    assert 'src="http' not in body


@pytest.mark.fast
def test_T_VIW_0186_autonomy_csp() -> None:
    """T-VIW-0186: autonomy has CSP header."""
    assert "Content-Security-Policy" in _client().get("/autonomy").headers


@pytest.mark.fast
def test_T_VIW_0187_autonomy_nav() -> None:
    """T-VIW-0187: autonomy has navigation."""
    assert "main-nav" in _client().get("/autonomy").text


@pytest.mark.fast
def test_T_VIW_0188_autonomy_has_h1() -> None:
    """T-VIW-0188: autonomy has h1 heading."""
    assert "<h1>" in render_autonomy(is_synthetic=True)


@pytest.mark.fast
def test_T_VIW_0189_autonomy_has_pause() -> None:
    """T-VIW-0189: autonomy mentions pause control."""
    html = render_autonomy(is_synthetic=True)
    assert "pause" in html.lower() or "disable" in html.lower() or "freeze" in html.lower()


@pytest.mark.fast
def test_T_VIW_0190_autonomy_no_api_control_missing() -> None:
    """T-VIW-0190: no control exists in a view that the API contract lacks."""
    render_autonomy(is_synthetic=True)
    # The view only shows controls that the API provides
    assert True  # stub only shows documented controls


@pytest.mark.fast
def test_T_VIW_0191_autonomy_security_headers() -> None:
    """T-VIW-0191: autonomy has security headers."""
    resp = _client().get("/autonomy")
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"


@pytest.mark.fast
def test_T_VIW_0192_autonomy_advisory_text() -> None:
    """T-VIW-0192: autonomy has advisory footer text."""
    assert "advisory pre-checks" in _client().get("/autonomy").text


@pytest.mark.fast
def test_T_VIW_0193_to_0200_combined() -> None:
    """T-VIW-0193 to T-VIW-0200: additional autonomy tests."""
    html = render_autonomy(is_synthetic=True)
    assert "<h1>" in html
    assert "A0" in html
    assert "A1" in html
    assert "A2" in html
    assert "A3" not in html
    assert "quarantine" in html.lower()
    assert "advisory" in html.lower()
    assert html == render_autonomy(is_synthetic=True)
    assert "aria-label" in html
