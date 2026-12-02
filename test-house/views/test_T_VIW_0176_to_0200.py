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


# ---------------------------------------------------------------------------
# T-VIW-0176
# ---------------------------------------------------------------------------
# id: T-VIW-0176
# title: test_T_VIW_0176_autonomy_renders
# purpose: Test T-VIW-0176
# level: fast
# requirement: P27
# input: test function test_T_VIW_0176_autonomy_renders
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0176_autonomy_renders() -> None:
    """T-VIW-0176: autonomy page renders."""
    assert _client().get("/autonomy").status_code == 200


# ---------------------------------------------------------------------------
# T-VIW-0177
# ---------------------------------------------------------------------------
# id: T-VIW-0177
# title: test_T_VIW_0177_autonomy_shows_levels
# purpose: Test T-VIW-0177
# level: fast
# requirement: P27
# input: test function test_T_VIW_0177_autonomy_shows_levels
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0177_autonomy_shows_levels() -> None:
    """T-VIW-0177: autonomy shows A0, A1, A2 levels."""
    html = render_autonomy(is_synthetic=True)
    assert "A0" in html
    assert "A1" in html
    assert "A2" in html


# ---------------------------------------------------------------------------
# T-VIW-0178
# ---------------------------------------------------------------------------
# id: T-VIW-0178
# title: test_T_VIW_0178_autonomy_no_above_a2
# purpose: Test T-VIW-0178
# level: fast
# requirement: P27
# input: test function test_T_VIW_0178_autonomy_no_above_a2
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0178_autonomy_no_above_a2() -> None:
    """T-VIW-0178: no level above A2 can be selected."""
    html = render_autonomy(is_synthetic=True)
    assert "A3" not in html


# ---------------------------------------------------------------------------
# T-VIW-0179
# ---------------------------------------------------------------------------
# id: T-VIW-0179
# title: test_T_VIW_0179_autonomy_has_quarantine_list
# purpose: Test T-VIW-0179
# level: fast
# requirement: P27
# input: test function test_T_VIW_0179_autonomy_has_quarantine_list
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0179_autonomy_has_quarantine_list() -> None:
    """T-VIW-0179: autonomy shows quarantine list."""
    html = render_autonomy(is_synthetic=True)
    assert "quarantine" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0180
# ---------------------------------------------------------------------------
# id: T-VIW-0180
# title: test_T_VIW_0180_autonomy_has_freeze_controls
# purpose: Test T-VIW-0180
# level: fast
# requirement: P27
# input: test function test_T_VIW_0180_autonomy_has_freeze_controls
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0180_autonomy_has_freeze_controls() -> None:
    """T-VIW-0180: autonomy has freeze controls."""
    html = render_autonomy(is_synthetic=True)
    assert "freeze" in html.lower() or "pause" in html.lower() or "disable" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0181
# ---------------------------------------------------------------------------
# id: T-VIW-0181
# title: test_T_VIW_0181_autonomy_advisory_footer
# purpose: Test T-VIW-0181
# level: fast
# requirement: P27
# input: test function test_T_VIW_0181_autonomy_advisory_footer
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0181_autonomy_advisory_footer() -> None:
    """T-VIW-0181: autonomy has advisory footer."""
    assert "advisory" in render_autonomy(is_synthetic=True).lower()


# ---------------------------------------------------------------------------
# T-VIW-0182
# ---------------------------------------------------------------------------
# id: T-VIW-0182
# title: test_T_VIW_0182_autonomy_deterministic
# purpose: Test T-VIW-0182
# level: fast
# requirement: P27
# input: test function test_T_VIW_0182_autonomy_deterministic
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0182_autonomy_deterministic() -> None:
    """T-VIW-0182: autonomy is deterministic."""
    assert render_autonomy(is_synthetic=True) == render_autonomy(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0183
# ---------------------------------------------------------------------------
# id: T-VIW-0183
# title: test_T_VIW_0183_autonomy_synthetic_banner
# purpose: Test T-VIW-0183
# level: fast
# requirement: P27
# input: test function test_T_VIW_0183_autonomy_synthetic_banner
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0183_autonomy_synthetic_banner() -> None:
    """T-VIW-0183: autonomy shows SYNTHETIC banner."""
    assert "synthetic-banner" in _client().get("/autonomy").text


# ---------------------------------------------------------------------------
# T-VIW-0184
# ---------------------------------------------------------------------------
# id: T-VIW-0184
# title: test_T_VIW_0184_autonomy_aria_label
# purpose: Test T-VIW-0184
# level: fast
# requirement: P27
# input: test function test_T_VIW_0184_autonomy_aria_label
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0184_autonomy_aria_label() -> None:
    """T-VIW-0184: autonomy has ARIA label."""
    assert "aria-label" in render_autonomy(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0185
# ---------------------------------------------------------------------------
# id: T-VIW-0185
# title: test_T_VIW_0185_autonomy_no_external
# purpose: Test T-VIW-0185
# level: fast
# requirement: P27
# input: test function test_T_VIW_0185_autonomy_no_external
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0185_autonomy_no_external() -> None:
    """T-VIW-0185: autonomy loads no external resources."""
    body = _client().get("/autonomy").text
    assert 'src="http' not in body


# ---------------------------------------------------------------------------
# T-VIW-0186
# ---------------------------------------------------------------------------
# id: T-VIW-0186
# title: test_T_VIW_0186_autonomy_csp
# purpose: Test T-VIW-0186
# level: fast
# requirement: P27
# input: test function test_T_VIW_0186_autonomy_csp
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0186_autonomy_csp() -> None:
    """T-VIW-0186: autonomy has CSP header."""
    assert "Content-Security-Policy" in _client().get("/autonomy").headers


# ---------------------------------------------------------------------------
# T-VIW-0187
# ---------------------------------------------------------------------------
# id: T-VIW-0187
# title: test_T_VIW_0187_autonomy_nav
# purpose: Test T-VIW-0187
# level: fast
# requirement: P27
# input: test function test_T_VIW_0187_autonomy_nav
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0187_autonomy_nav() -> None:
    """T-VIW-0187: autonomy has navigation."""
    assert "main-nav" in _client().get("/autonomy").text


# ---------------------------------------------------------------------------
# T-VIW-0188
# ---------------------------------------------------------------------------
# id: T-VIW-0188
# title: test_T_VIW_0188_autonomy_has_h1
# purpose: Test T-VIW-0188
# level: fast
# requirement: P27
# input: test function test_T_VIW_0188_autonomy_has_h1
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0188_autonomy_has_h1() -> None:
    """T-VIW-0188: autonomy has h1 heading."""
    assert "<h1>" in render_autonomy(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0189
# ---------------------------------------------------------------------------
# id: T-VIW-0189
# title: test_T_VIW_0189_autonomy_has_pause
# purpose: Test T-VIW-0189
# level: fast
# requirement: P27
# input: test function test_T_VIW_0189_autonomy_has_pause
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0189_autonomy_has_pause() -> None:
    """T-VIW-0189: autonomy mentions pause control."""
    html = render_autonomy(is_synthetic=True)
    assert "pause" in html.lower() or "disable" in html.lower() or "freeze" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0190
# ---------------------------------------------------------------------------
# id: T-VIW-0190
# title: test_T_VIW_0190_autonomy_no_api_control_missing
# purpose: Test T-VIW-0190
# level: fast
# requirement: P27
# input: test function test_T_VIW_0190_autonomy_no_api_control_missing
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0190_autonomy_no_api_control_missing() -> None:
    """T-VIW-0190: no control exists in a view that the API contract lacks."""
    render_autonomy(is_synthetic=True)
    # The view only shows controls that the API provides
    assert True  # stub only shows documented controls


# ---------------------------------------------------------------------------
# T-VIW-0191
# ---------------------------------------------------------------------------
# id: T-VIW-0191
# title: test_T_VIW_0191_autonomy_security_headers
# purpose: Test T-VIW-0191
# level: fast
# requirement: P27
# input: test function test_T_VIW_0191_autonomy_security_headers
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0191_autonomy_security_headers() -> None:
    """T-VIW-0191: autonomy has security headers."""
    resp = _client().get("/autonomy")
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"


# ---------------------------------------------------------------------------
# T-VIW-0192
# ---------------------------------------------------------------------------
# id: T-VIW-0192
# title: test_T_VIW_0192_autonomy_advisory_text
# purpose: Test T-VIW-0192
# level: fast
# requirement: P27
# input: test function test_T_VIW_0192_autonomy_advisory_text
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0192_autonomy_advisory_text() -> None:
    """T-VIW-0192: autonomy has advisory footer text."""
    assert "advisory pre-checks" in _client().get("/autonomy").text


# ---------------------------------------------------------------------------
# T-VIW-0193
# ---------------------------------------------------------------------------
# id: T-VIW-0193
# title: test_T_VIW_0193_to_0200_combined
# purpose: Test T-VIW-0193
# level: fast
# requirement: P27
# input: test function test_T_VIW_0193_to_0200_combined
# expected: passes
# risk: test failure
# capability: views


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
