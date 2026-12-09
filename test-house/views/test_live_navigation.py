"""Live navigation and dashboard smoke tests (live interface completion).

Test IDs: T-VIW-0300 to T-VIW-0311.
Covers: every navigation target of the Observatory page (Board, Human
Gate, Workload, Passport, Memory, Simulation, Autonomy, Capabilities,
API Docs) served by the live application returns HTTP 200 with the
Candidate label and the SYNTHETIC data-origin stamp; the Observatory
page renders the navigation bar with every link; the public dashboard
route returns HTTP 200 with the Candidate label and the SYNTHETIC
banner; the dashboard payload is the fixed SYNTHETIC demonstration
payload.

Spec: Part 3 §3.17; docs/operations/view-routing-diagnosis.md.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.app import AppPorts, create_app


def _client() -> TestClient:
    """Return a test client of the live application with every route."""
    return TestClient(create_app(AppPorts()))


# ---------------------------------------------------------------------------
# T-VIW-0300
# ---------------------------------------------------------------------------
# id: T-VIW-0300
# title: test_T_VIW_0300_board_route_serves_candidate_page
# purpose: the Board navigation target serves the labeled Candidate page
# level: fast
# requirement: live interface completion task 5, Part 3 §3.17
# input: GET request to the / route of the live application
# expected: 200 HTML page with the Candidate title and the SYNTHETIC stamp
# risk: the Board link points at a path the live application does not serve
# capability: views
@pytest.mark.fast
def test_T_VIW_0300_board_route_serves_candidate_page() -> None:
    """T-VIW-0300: the Board route serves the labeled Candidate page."""
    with _client() as client:
        response = client.get("/")
    assert response.status_code == 200
    assert "Board (Candidate)" in response.text
    assert "SYNTHETIC" in response.text


# ---------------------------------------------------------------------------
# T-VIW-0301
# ---------------------------------------------------------------------------
# id: T-VIW-0301
# title: test_T_VIW_0301_gate_route_serves_candidate_page
# purpose: the Human Gate navigation target serves the labeled Candidate page
# level: fast
# requirement: live interface completion task 5, Part 3 §3.17
# input: GET request to the /gate route of the live application
# expected: 200 HTML page with the Candidate title and the SYNTHETIC stamp
# risk: the Human Gate link points at a path the live application does not serve
# capability: views
@pytest.mark.fast
def test_T_VIW_0301_gate_route_serves_candidate_page() -> None:
    """T-VIW-0301: the Human Gate route serves the labeled Candidate page."""
    with _client() as client:
        response = client.get("/gate")
    assert response.status_code == 200
    assert "Human Gate (Candidate)" in response.text
    assert "SYNTHETIC" in response.text


# ---------------------------------------------------------------------------
# T-VIW-0302
# ---------------------------------------------------------------------------
# id: T-VIW-0302
# title: test_T_VIW_0302_workload_route_serves_candidate_page
# purpose: the Workload navigation target serves the labeled Candidate page
# level: fast
# requirement: live interface completion task 5, Part 3 §3.17
# input: GET request to the /workload route of the live application
# expected: 200 HTML page with the Candidate title and the SYNTHETIC stamp
# risk: the Workload link points at a path the live application does not serve
# capability: views
@pytest.mark.fast
def test_T_VIW_0302_workload_route_serves_candidate_page() -> None:
    """T-VIW-0302: the Workload route serves the labeled Candidate page."""
    with _client() as client:
        response = client.get("/workload")
    assert response.status_code == 200
    assert "Workload (Candidate)" in response.text
    assert "SYNTHETIC" in response.text


# ---------------------------------------------------------------------------
# T-VIW-0303
# ---------------------------------------------------------------------------
# id: T-VIW-0303
# title: test_T_VIW_0303_passport_route_serves_candidate_page
# purpose: the Passport navigation target serves the labeled Candidate page
# level: fast
# requirement: live interface completion task 5, Part 3 §3.17
# input: GET request to the /passport route of the live application
# expected: 200 HTML page with the Candidate title and the SYNTHETIC stamp
# risk: the Passport link points at a path the live application does not serve
# capability: views
@pytest.mark.fast
def test_T_VIW_0303_passport_route_serves_candidate_page() -> None:
    """T-VIW-0303: the Passport route serves the labeled Candidate page."""
    with _client() as client:
        response = client.get("/passport")
    assert response.status_code == 200
    assert "Passport (Candidate)" in response.text
    assert "SYNTHETIC" in response.text


# ---------------------------------------------------------------------------
# T-VIW-0304
# ---------------------------------------------------------------------------
# id: T-VIW-0304
# title: test_T_VIW_0304_memory_route_serves_candidate_page
# purpose: the Memory navigation target serves the labeled Candidate page
# level: fast
# requirement: live interface completion task 5, Part 3 §3.17
# input: GET request to the /memory route of the live application
# expected: 200 HTML page with the Candidate title and the SYNTHETIC stamp
# risk: the Memory link points at a path the live application does not serve
# capability: views
@pytest.mark.fast
def test_T_VIW_0304_memory_route_serves_candidate_page() -> None:
    """T-VIW-0304: the Memory route serves the labeled Candidate page."""
    with _client() as client:
        response = client.get("/memory")
    assert response.status_code == 200
    assert "Memory (Candidate)" in response.text
    assert "SYNTHETIC" in response.text


# ---------------------------------------------------------------------------
# T-VIW-0305
# ---------------------------------------------------------------------------
# id: T-VIW-0305
# title: test_T_VIW_0305_simulation_route_serves_candidate_page
# purpose: the Simulation navigation target serves the labeled Candidate page
# level: fast
# requirement: live interface completion task 5, Part 3 §3.17
# input: GET request to the /simulation route of the live application
# expected: 200 HTML page with the Candidate title and the SYNTHETIC stamp
# risk: the Simulation link points at a path the live application does not serve
# capability: views
@pytest.mark.fast
def test_T_VIW_0305_simulation_route_serves_candidate_page() -> None:
    """T-VIW-0305: the Simulation route serves the labeled Candidate page."""
    with _client() as client:
        response = client.get("/simulation")
    assert response.status_code == 200
    assert "Simulation (Candidate)" in response.text
    assert "SYNTHETIC" in response.text


# ---------------------------------------------------------------------------
# T-VIW-0306
# ---------------------------------------------------------------------------
# id: T-VIW-0306
# title: test_T_VIW_0306_autonomy_route_serves_candidate_page
# purpose: the Autonomy navigation target serves the labeled Candidate page
# level: fast
# requirement: live interface completion task 5, Part 3 §3.17
# input: GET request to the /autonomy route of the live application
# expected: 200 HTML page with the Candidate title and the SYNTHETIC stamp
# risk: the Autonomy link points at a path the live application does not serve
# capability: views
@pytest.mark.fast
def test_T_VIW_0306_autonomy_route_serves_candidate_page() -> None:
    """T-VIW-0306: the Autonomy route serves the labeled Candidate page."""
    with _client() as client:
        response = client.get("/autonomy")
    assert response.status_code == 200
    assert "Autonomy (Candidate)" in response.text
    assert "SYNTHETIC" in response.text


# ---------------------------------------------------------------------------
# T-VIW-0307
# ---------------------------------------------------------------------------
# id: T-VIW-0307
# title: test_T_VIW_0307_capabilities_route_serves_candidate_page
# purpose: the Capabilities navigation target serves the labeled Candidate page
# level: fast
# requirement: live interface completion task 5, Part 3 §3.17
# input: GET request to the /capabilities route of the live application
# expected: 200 HTML page with the Candidate title and the SYNTHETIC stamp
# risk: the Capabilities link points at a path the live application does not serve
# capability: views
@pytest.mark.fast
def test_T_VIW_0307_capabilities_route_serves_candidate_page() -> None:
    """T-VIW-0307: the Capabilities route serves the labeled Candidate page."""
    with _client() as client:
        response = client.get("/capabilities")
    assert response.status_code == 200
    assert "Capabilities (Candidate)" in response.text
    assert "SYNTHETIC" in response.text


# ---------------------------------------------------------------------------
# T-VIW-0308
# ---------------------------------------------------------------------------
# id: T-VIW-0308
# title: test_T_VIW_0308_api_docs_route_serves_candidate_page
# purpose: the API Docs navigation target serves the labeled Candidate page
# level: fast
# requirement: live interface completion task 5, Part 3 §3.17
# input: GET request to the /api-docs route of the live application
# expected: 200 HTML page with the Candidate title and the SYNTHETIC stamp
# risk: the API Docs link points at a path the live application does not serve
# capability: views
@pytest.mark.fast
def test_T_VIW_0308_api_docs_route_serves_candidate_page() -> None:
    """T-VIW-0308: the API Docs route serves the labeled Candidate page."""
    with _client() as client:
        response = client.get("/api-docs")
    assert response.status_code == 200
    assert "API Documentation (Candidate)" in response.text
    assert "SYNTHETIC" in response.text


# ---------------------------------------------------------------------------
# T-VIW-0309
# ---------------------------------------------------------------------------
# id: T-VIW-0309
# title: test_T_VIW_0309_observatory_renders_navigation_links
# purpose: the Observatory page renders the navigation bar with every link
# level: fast
# requirement: live interface completion task 5, Part 3 §3.17
# input: GET request to the /observatory route of the live application
# expected: 200 HTML page whose body contains the href of every navigation
#           target of the navigation bar
# risk: a navigation link points at a path the live application does not serve
# capability: views
@pytest.mark.fast
def test_T_VIW_0309_observatory_renders_navigation_links() -> None:
    """T-VIW-0309: the Observatory page lists every navigation link."""
    paths = (
        "/",
        "/gate",
        "/workload",
        "/passport",
        "/memory",
        "/simulation",
        "/autonomy",
        "/capabilities",
        "/api-docs",
    )
    with _client() as client:
        response = client.get("/observatory")
    assert response.status_code == 200
    for path in paths:
        assert f'<a href="{path}">' in response.text


# ---------------------------------------------------------------------------
# T-VIW-0310
# ---------------------------------------------------------------------------
# id: T-VIW-0310
# title: test_T_VIW_0310_dashboard_route_serves_candidate_page
# purpose: the public dashboard route serves the labeled Candidate page
# level: fast
# requirement: live interface completion task 5, Part 3 §3.17
# input: GET request to the /dashboard route of the live application
# expected: 200 HTML page with the Candidate title, the SYNTHETIC banner,
#           the agent rows and the fresh per-metric freshness flags
# risk: the dashboard route serves a page without the synthetic-data labels
# capability: views
@pytest.mark.fast
def test_T_VIW_0310_dashboard_route_serves_candidate_page() -> None:
    """T-VIW-0310: the dashboard route serves the labeled Candidate page."""
    with _client() as client:
        response = client.get("/dashboard")
    assert response.status_code == 200
    page = response.text
    assert "Operational Dashboard (Candidate)" in page
    assert "SYNTHETIC" in page
    assert "ROLE-INTAKE" in page
    assert "Resilience index" in page
    assert "fresh" in page


# ---------------------------------------------------------------------------
# T-VIW-0311
# ---------------------------------------------------------------------------
# id: T-VIW-0311
# title: test_T_VIW_0311_dashboard_uses_only_synthetic_payload
# purpose: the dashboard route renders the fixed SYNTHETIC payload
# level: fast
# requirement: live interface completion task 5, Part 3 §3.17
# input: the synthetic dashboard payload
# expected: the rendered page carries the payload values and the per-metric
#           freshness flags of the SYNTHETIC demonstration data
# risk: the dashboard route renders anything other than the synthetic payload
# capability: views
@pytest.mark.fast
def test_T_VIW_0311_dashboard_uses_only_synthetic_payload() -> None:
    """T-VIW-0311: the dashboard renders only the SYNTHETIC payload."""
    from views.dashboard import render_dashboard

    from api.routes.dashboard import synthetic_dashboard_payload

    now = 1_700_000_000.0
    body = render_dashboard(synthetic_dashboard_payload(now), now=now)
    assert "ROLE-OPERATOR" in body
    assert "index 72.00" in body
    assert "utilization 24.0%" in body
    assert "records 4" in body
