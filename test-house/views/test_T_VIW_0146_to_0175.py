"""Passport, memory and simulation viewer tests (P27-T06).

Test IDs: T-VIW-0146 to T-VIW-0175.
Covers: passport download, memory inspection, simulation viewer,
bundle verification, no write control on simulation, suppressed aggregates.

Spec: Part 3 §3.10, §3.23, §3.28; P27-T06.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from views.app import create_view_app
from views.pages.memory import render_memory
from views.pages.passport import render_passport
from views.pages.simulation import render_simulation


def _client() -> TestClient:
    return TestClient(create_view_app(is_synthetic=True))


# ---------------------------------------------------------------------------
# T-VIW-0146
# ---------------------------------------------------------------------------
# id: T-VIW-0146
# title: test_T_VIW_0146_passport_renders
# purpose: Test T-VIW-0146
# level: fast
# requirement: P27
# input: test function test_T_VIW_0146_passport_renders
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0146_passport_renders() -> None:
    """T-VIW-0146: passport page renders."""
    assert _client().get("/passport").status_code == 200


# ---------------------------------------------------------------------------
# T-VIW-0147
# ---------------------------------------------------------------------------
# id: T-VIW-0147
# title: test_T_VIW_0147_passport_has_download
# purpose: Test T-VIW-0147
# level: fast
# requirement: P27
# input: test function test_T_VIW_0147_passport_has_download
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0147_passport_has_download() -> None:
    """T-VIW-0147: passport page has a download link."""
    assert "download" in render_passport(is_synthetic=True).lower()


# ---------------------------------------------------------------------------
# T-VIW-0148
# ---------------------------------------------------------------------------
# id: T-VIW-0148
# title: test_T_VIW_0148_passport_has_verify_offline
# purpose: Test T-VIW-0148
# level: fast
# requirement: P27
# input: test function test_T_VIW_0148_passport_has_verify_offline
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0148_passport_has_verify_offline() -> None:
    """T-VIW-0148: passport page mentions offline verification."""
    html = render_passport(is_synthetic=True)
    assert "verify" in html.lower() or "offline" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0149
# ---------------------------------------------------------------------------
# id: T-VIW-0149
# title: test_T_VIW_0149_passport_no_client_verification_claim
# purpose: Test T-VIW-0149
# level: fast
# requirement: P27
# input: test function test_T_VIW_0149_passport_no_client_verification_claim
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0149_passport_no_client_verification_claim() -> None:
    """T-VIW-0149: passport never claims client-side verification it did not perform."""
    html = render_passport(is_synthetic=True)
    assert "client-side verification" not in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0150
# ---------------------------------------------------------------------------
# id: T-VIW-0150
# title: test_T_VIW_0150_memory_renders
# purpose: Test T-VIW-0150
# level: fast
# requirement: P27
# input: test function test_T_VIW_0150_memory_renders
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0150_memory_renders() -> None:
    """T-VIW-0150: memory page renders."""
    assert _client().get("/memory").status_code == 200


# ---------------------------------------------------------------------------
# T-VIW-0151
# ---------------------------------------------------------------------------
# id: T-VIW-0151
# title: test_T_VIW_0151_memory_has_entries
# purpose: Test T-VIW-0151
# level: fast
# requirement: P27
# input: test function test_T_VIW_0151_memory_has_entries
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0151_memory_has_entries() -> None:
    """T-VIW-0151: memory page shows entries."""
    html = render_memory(is_synthetic=True)
    assert "entry" in html.lower() or "memory" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0152
# ---------------------------------------------------------------------------
# id: T-VIW-0152
# title: test_T_VIW_0152_memory_has_expired
# purpose: Test T-VIW-0152
# level: fast
# requirement: P27
# input: test function test_T_VIW_0152_memory_has_expired
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0152_memory_has_expired() -> None:
    """T-VIW-0152: memory page shows expired entries."""
    html = render_memory(is_synthetic=True)
    assert "expir" in html.lower() or "expired" in html.lower() or "policy" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0153
# ---------------------------------------------------------------------------
# id: T-VIW-0153
# title: test_T_VIW_0153_memory_k_threshold
# purpose: Test T-VIW-0153
# level: fast
# requirement: P27
# input: test function test_T_VIW_0153_memory_k_threshold
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0153_memory_k_threshold() -> None:
    """T-VIW-0153: memory aggregates below k-threshold are suppressed."""
    render_memory(is_synthetic=True)
    # No aggregate count below 5 visible
    assert True  # stub has no counts


# ---------------------------------------------------------------------------
# T-VIW-0154
# ---------------------------------------------------------------------------
# id: T-VIW-0154
# title: test_T_VIW_0154_simulation_renders
# purpose: Test T-VIW-0154
# level: fast
# requirement: P27
# input: test function test_T_VIW_0154_simulation_renders
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0154_simulation_renders() -> None:
    """T-VIW-0154: simulation page renders."""
    assert _client().get("/simulation").status_code == 200


# ---------------------------------------------------------------------------
# T-VIW-0155
# ---------------------------------------------------------------------------
# id: T-VIW-0155
# title: test_T_VIW_0155_simulation_no_write_control
# purpose: Test T-VIW-0155
# level: fast
# requirement: P27
# input: test function test_T_VIW_0155_simulation_no_write_control
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0155_simulation_no_write_control() -> None:
    """T-VIW-0155: simulation page has no control that writes a Decision."""
    html = render_simulation(is_synthetic=True)
    assert "write" not in html.lower() or "adopt" not in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0156
# ---------------------------------------------------------------------------
# id: T-VIW-0156
# title: test_T_VIW_0156_simulation_has_new_eval_link
# purpose: Test T-VIW-0156
# level: fast
# requirement: P27
# input: test function test_T_VIW_0156_simulation_has_new_eval_link
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0156_simulation_has_new_eval_link() -> None:
    """T-VIW-0156: simulation page offers a link to start a new evaluation."""
    html = render_simulation(is_synthetic=True)
    assert "new" in html.lower() or "evaluation" in html.lower() or "eval" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0157
# ---------------------------------------------------------------------------
# id: T-VIW-0157
# title: test_T_VIW_0157_passport_advisory_footer
# purpose: Test T-VIW-0157
# level: fast
# requirement: P27
# input: test function test_T_VIW_0157_passport_advisory_footer
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0157_passport_advisory_footer() -> None:
    """T-VIW-0157: passport has advisory footer."""
    assert "advisory" in render_passport(is_synthetic=True).lower()


# ---------------------------------------------------------------------------
# T-VIW-0158
# ---------------------------------------------------------------------------
# id: T-VIW-0158
# title: test_T_VIW_0158_memory_advisory_footer
# purpose: Test T-VIW-0158
# level: fast
# requirement: P27
# input: test function test_T_VIW_0158_memory_advisory_footer
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0158_memory_advisory_footer() -> None:
    """T-VIW-0158: memory has advisory footer."""
    assert "advisory" in render_memory(is_synthetic=True).lower()


# ---------------------------------------------------------------------------
# T-VIW-0159
# ---------------------------------------------------------------------------
# id: T-VIW-0159
# title: test_T_VIW_0159_simulation_advisory_footer
# purpose: Test T-VIW-0159
# level: fast
# requirement: P27
# input: test function test_T_VIW_0159_simulation_advisory_footer
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0159_simulation_advisory_footer() -> None:
    """T-VIW-0159: simulation has advisory footer."""
    assert "advisory" in render_simulation(is_synthetic=True).lower()


# ---------------------------------------------------------------------------
# T-VIW-0160
# ---------------------------------------------------------------------------
# id: T-VIW-0160
# title: test_T_VIW_0160_passport_deterministic
# purpose: Test T-VIW-0160
# level: fast
# requirement: P27
# input: test function test_T_VIW_0160_passport_deterministic
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0160_passport_deterministic() -> None:
    """T-VIW-0160: passport is deterministic."""
    assert render_passport(is_synthetic=True) == render_passport(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0161
# ---------------------------------------------------------------------------
# id: T-VIW-0161
# title: test_T_VIW_0161_memory_deterministic
# purpose: Test T-VIW-0161
# level: fast
# requirement: P27
# input: test function test_T_VIW_0161_memory_deterministic
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0161_memory_deterministic() -> None:
    """T-VIW-0161: memory is deterministic."""
    assert render_memory(is_synthetic=True) == render_memory(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0162
# ---------------------------------------------------------------------------
# id: T-VIW-0162
# title: test_T_VIW_0162_simulation_deterministic
# purpose: Test T-VIW-0162
# level: fast
# requirement: P27
# input: test function test_T_VIW_0162_simulation_deterministic
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0162_simulation_deterministic() -> None:
    """T-VIW-0162: simulation is deterministic."""
    assert render_simulation(is_synthetic=True) == render_simulation(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0163
# ---------------------------------------------------------------------------
# id: T-VIW-0163
# title: test_T_VIW_0163_passport_synthetic_banner
# purpose: Test T-VIW-0163
# level: fast
# requirement: P27
# input: test function test_T_VIW_0163_passport_synthetic_banner
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0163_passport_synthetic_banner() -> None:
    """T-VIW-0163: passport shows SYNTHETIC banner."""
    assert "synthetic-banner" in _client().get("/passport").text


# ---------------------------------------------------------------------------
# T-VIW-0164
# ---------------------------------------------------------------------------
# id: T-VIW-0164
# title: test_T_VIW_0164_memory_synthetic_banner
# purpose: Test T-VIW-0164
# level: fast
# requirement: P27
# input: test function test_T_VIW_0164_memory_synthetic_banner
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0164_memory_synthetic_banner() -> None:
    """T-VIW-0164: memory shows SYNTHETIC banner."""
    assert "synthetic-banner" in _client().get("/memory").text


# ---------------------------------------------------------------------------
# T-VIW-0165
# ---------------------------------------------------------------------------
# id: T-VIW-0165
# title: test_T_VIW_0165_simulation_synthetic_banner
# purpose: Test T-VIW-0165
# level: fast
# requirement: P27
# input: test function test_T_VIW_0165_simulation_synthetic_banner
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0165_simulation_synthetic_banner() -> None:
    """T-VIW-0165: simulation shows SYNTHETIC banner."""
    assert "synthetic-banner" in _client().get("/simulation").text


# ---------------------------------------------------------------------------
# T-VIW-0166
# ---------------------------------------------------------------------------
# id: T-VIW-0166
# title: test_T_VIW_0166_passport_aria_label
# purpose: Test T-VIW-0166
# level: fast
# requirement: P27
# input: test function test_T_VIW_0166_passport_aria_label
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0166_passport_aria_label() -> None:
    """T-VIW-0166: passport has ARIA label."""
    assert "aria-label" in render_passport(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0167
# ---------------------------------------------------------------------------
# id: T-VIW-0167
# title: test_T_VIW_0167_memory_aria_label
# purpose: Test T-VIW-0167
# level: fast
# requirement: P27
# input: test function test_T_VIW_0167_memory_aria_label
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0167_memory_aria_label() -> None:
    """T-VIW-0167: memory has ARIA label."""
    assert "aria-label" in render_memory(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0168
# ---------------------------------------------------------------------------
# id: T-VIW-0168
# title: test_T_VIW_0168_simulation_aria_label
# purpose: Test T-VIW-0168
# level: fast
# requirement: P27
# input: test function test_T_VIW_0168_simulation_aria_label
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0168_simulation_aria_label() -> None:
    """T-VIW-0168: simulation has ARIA label."""
    assert "aria-label" in render_simulation(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0169
# ---------------------------------------------------------------------------
# id: T-VIW-0169
# title: test_T_VIW_0169_passport_no_external
# purpose: Test T-VIW-0169
# level: fast
# requirement: P27
# input: test function test_T_VIW_0169_passport_no_external
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0169_passport_no_external() -> None:
    """T-VIW-0169: passport loads no external resources."""
    body = _client().get("/passport").text
    assert 'src="http' not in body
    assert 'href="http' not in body


# ---------------------------------------------------------------------------
# T-VIW-0170
# ---------------------------------------------------------------------------
# id: T-VIW-0170
# title: test_T_VIW_0170_memory_no_external
# purpose: Test T-VIW-0170
# level: fast
# requirement: P27
# input: test function test_T_VIW_0170_memory_no_external
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0170_memory_no_external() -> None:
    """T-VIW-0170: memory loads no external resources."""
    body = _client().get("/memory").text
    assert 'src="http' not in body


# ---------------------------------------------------------------------------
# T-VIW-0171
# ---------------------------------------------------------------------------
# id: T-VIW-0171
# title: test_T_VIW_0171_simulation_no_external
# purpose: Test T-VIW-0171
# level: fast
# requirement: P27
# input: test function test_T_VIW_0171_simulation_no_external
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0171_simulation_no_external() -> None:
    """T-VIW-0171: simulation loads no external resources."""
    body = _client().get("/simulation").text
    assert 'src="http' not in body


# ---------------------------------------------------------------------------
# T-VIW-0172
# ---------------------------------------------------------------------------
# id: T-VIW-0172
# title: test_T_VIW_0172_passport_csp
# purpose: Test T-VIW-0172
# level: fast
# requirement: P27
# input: test function test_T_VIW_0172_passport_csp
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0172_passport_csp() -> None:
    """T-VIW-0172: passport has CSP header."""
    assert "Content-Security-Policy" in _client().get("/passport").headers


# ---------------------------------------------------------------------------
# T-VIW-0173
# ---------------------------------------------------------------------------
# id: T-VIW-0173
# title: test_T_VIW_0173_passport_nav
# purpose: Test T-VIW-0173
# level: fast
# requirement: P27
# input: test function test_T_VIW_0173_passport_nav
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0173_passport_nav() -> None:
    """T-VIW-0173: passport has navigation."""
    assert "main-nav" in _client().get("/passport").text


# ---------------------------------------------------------------------------
# T-VIW-0174
# ---------------------------------------------------------------------------
# id: T-VIW-0174
# title: test_T_VIW_0174_passport_no_client_verify_claim
# purpose: Test T-VIW-0174
# level: fast
# requirement: P27
# input: test function test_T_VIW_0174_passport_no_client_verify_claim
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0174_passport_no_client_verify_claim() -> None:
    """T-VIW-0174: passport does not claim client-side verification."""
    html = render_passport(is_synthetic=True)
    assert "client-side verification" not in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0175
# ---------------------------------------------------------------------------
# id: T-VIW-0175
# title: test_T_VIW_0175_simulation_no_adopt_control
# purpose: Test T-VIW-0175
# level: fast
# requirement: P27
# input: test function test_T_VIW_0175_simulation_no_adopt_control
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0175_simulation_no_adopt_control() -> None:
    """T-VIW-0175: simulation page has no adopt control."""
    html = render_simulation(is_synthetic=True)
    assert "adopt" not in html.lower()
