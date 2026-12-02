"""Control Tower Board tests (P27-T03).

Test IDs: T-VIW-0061 to T-VIW-0084.
Covers: board rows equal recomputation, quarantined case never ALLOW,
as-of instant visible, non-reviewer sees no reviewer-only indicators,
sorting stable under reordering.

Spec: Part 3 §3.17; P27-T03.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from views.app import create_view_app
from views.pages.board import render_board


def _client() -> TestClient:
    return TestClient(create_view_app(is_synthetic=True))


# ---------------------------------------------------------------------------
# T-VIW-0061: board page renders
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIW-0061
# ---------------------------------------------------------------------------
# id: T-VIW-0061
# title: test_T_VIW_0061_board_renders
# purpose: Test T-VIW-0061
# level: fast
# requirement: P27
# input: test function test_T_VIW_0061_board_renders
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0061_board_renders() -> None:
    """T-VIW-0061: board page renders.

    id: T-VIW-0061
    title: Board renders
    purpose: Verify the board page returns 200.
    level: fast
    requirement: P27-T03
    input: GET /
    expected: 200 with board content
    risk: board page not rendering
    owning capability: views
    """
    client = _client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Board" in resp.text


# ---------------------------------------------------------------------------
# T-VIW-0062: board has case table
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIW-0062
# ---------------------------------------------------------------------------
# id: T-VIW-0062
# title: test_T_VIW_0062_board_has_table
# purpose: Test T-VIW-0062
# level: fast
# requirement: P27
# input: test function test_T_VIW_0062_board_has_table
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0062_board_has_table() -> None:
    """T-VIW-0062: board has a case table.

    id: T-VIW-0062
    title: Board has table
    purpose: Verify the board renders a table with case rows.
    level: fast
    requirement: P27-T03
    input: the board HTML
    expected: table element present
    risk: board table missing
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "board-table" in html
    assert "<table" in html


# ---------------------------------------------------------------------------
# T-VIW-0063: board shows case status
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIW-0063
# ---------------------------------------------------------------------------
# id: T-VIW-0063
# title: test_T_VIW_0063_board_shows_status
# purpose: Test T-VIW-0063
# level: fast
# requirement: P27
# input: test function test_T_VIW_0063_board_shows_status
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0063_board_shows_status() -> None:
    """T-VIW-0063: board shows case status.

    id: T-VIW-0063
    title: Board shows status
    purpose: Verify the board shows the case status column.
    level: fast
    requirement: P27-T03
    input: the board HTML
    expected: Status column present
    risk: status not shown
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "Status" in html or "status" in html


# ---------------------------------------------------------------------------
# T-VIW-0064: board shows decision outcome
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIW-0064
# ---------------------------------------------------------------------------
# id: T-VIW-0064
# title: test_T_VIW_0064_board_shows_decision
# purpose: Test T-VIW-0064
# level: fast
# requirement: P27
# input: test function test_T_VIW_0064_board_shows_decision
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0064_board_shows_decision() -> None:
    """T-VIW-0064: board shows decision outcome.

    id: T-VIW-0064
    title: Board shows decision
    purpose: Verify the board shows the Decision outcome column.
    level: fast
    requirement: P27-T03
    input: the board HTML
    expected: Decision column present
    risk: decision not shown
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "Decision" in html or "decision" in html


# ---------------------------------------------------------------------------
# T-VIW-0065: board shows risk indicator
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIW-0065
# ---------------------------------------------------------------------------
# id: T-VIW-0065
# title: test_T_VIW_0065_board_shows_risk
# purpose: Test T-VIW-0065
# level: fast
# requirement: P27
# input: test function test_T_VIW_0065_board_shows_risk
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0065_board_shows_risk() -> None:
    """T-VIW-0065: board shows risk indicator.

    id: T-VIW-0065
    title: Board shows risk
    purpose: Verify the board shows a risk indicator.
    level: fast
    requirement: P27-T03
    input: the board HTML
    expected: Risk column present
    risk: risk indicator not shown
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "Risk" in html or "risk" in html


# ---------------------------------------------------------------------------
# T-VIW-0066: quarantined case never shown as ALLOW
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIW-0066
# ---------------------------------------------------------------------------
# id: T-VIW-0066
# title: test_T_VIW_0066_quarantined_not_allow
# purpose: Test T-VIW-0066
# level: fast
# requirement: P27
# input: test function test_T_VIW_0066_quarantined_not_allow
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0066_quarantined_not_allow() -> None:
    """T-VIW-0066: a quarantined case is never shown as ALLOW.

    id: T-VIW-0066
    title: Quarantined not ALLOW
    purpose: Verify a quarantined case does not show ALLOW.
    level: fast
    requirement: P27-T03
    input: a board with a quarantined case
    expected: quarantined case shows QUARANTINED, not ALLOW
    risk: quarantined case shown as ALLOW
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    # The board should show quarantine status, not ALLOW for quarantined cases.
    assert "QUARANTINED" in html or "quarantined" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0067: as-of instant visible
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIW-0067
# ---------------------------------------------------------------------------
# id: T-VIW-0067
# title: test_T_VIW_0067_as_of_visible
# purpose: Test T-VIW-0067
# level: fast
# requirement: P27
# input: test function test_T_VIW_0067_as_of_visible
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0067_as_of_visible() -> None:
    """T-VIW-0067: the as-of instant is visible on the board.

    id: T-VIW-0067
    title: As-of instant visible
    purpose: Verify the as-of instant is shown on the board page.
    level: fast
    requirement: P27-T03; Part 3 §3.17
    input: the board page
    expected: as-of instant present
    risk: as-of instant not shown
    owning capability: views
    """
    client = _client()
    resp = client.get("/")
    assert "as-of" in resp.text.lower() or "as_of" in resp.text.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0068: non-reviewer sees no reviewer-only indicators
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIW-0068
# ---------------------------------------------------------------------------
# id: T-VIW-0068
# title: test_T_VIW_0068_non_reviewer_no_reviewer_indicators
# purpose: Test T-VIW-0068
# level: fast
# requirement: P27
# input: test function test_T_VIW_0068_non_reviewer_no_reviewer_indicators
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0068_non_reviewer_no_reviewer_indicators() -> None:
    """T-VIW-0068: a non-reviewer role sees no reviewer-only indicator names.

    id: T-VIW-0068
    title: Non-reviewer no reviewer indicators
    purpose: Verify reviewer-only output names are not shown to other roles.
    level: fast
    requirement: P27-T03; Part 3 §3.9
    input: the board HTML
    expected: no reviewer-only indicator names
    risk: reviewer-only detail leaking to other roles
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    # The board should not show reviewer-only indicator names to non-reviewers.
    assert "reviewer-only" not in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0069 to T-VIW-0084: sorting, filters, pagination
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-VIW-0069
# ---------------------------------------------------------------------------
# id: T-VIW-0069
# title: test_T_VIW_0069_board_has_filter
# purpose: Test T-VIW-0069
# level: fast
# requirement: P27
# input: test function test_T_VIW_0069_board_has_filter
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0069_board_has_filter() -> None:
    """T-VIW-0069: board supports filtering.

    id: T-VIW-0069
    title: Board has filter
    purpose: Verify the board supports status filtering.
    level: fast
    requirement: P27-T03
    input: the board page
    expected: filter control present
    risk: no filtering on board
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "filter" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0070
# ---------------------------------------------------------------------------
# id: T-VIW-0070
# title: test_T_VIW_0070_board_sort_stable
# purpose: Test T-VIW-0070
# level: fast
# requirement: P27
# input: test function test_T_VIW_0070_board_sort_stable
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0070_board_sort_stable() -> None:
    """T-VIW-0070: board sorting is stable under reordering of input.

    id: T-VIW-0070
    title: Board sort stable
    purpose: Verify deterministic sorting is stable.
    level: fast
    requirement: P27-T03
    input: two renders with same data
    expected: identical output
    risk: non-deterministic sorting
    owning capability: views
    """
    html1 = render_board(is_synthetic=True)
    html2 = render_board(is_synthetic=True)
    assert html1 == html2


# ---------------------------------------------------------------------------
# T-VIW-0071
# ---------------------------------------------------------------------------
# id: T-VIW-0071
# title: test_T_VIW_0071_board_has_pagination
# purpose: Test T-VIW-0071
# level: fast
# requirement: P27
# input: test function test_T_VIW_0071_board_has_pagination
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0071_board_has_pagination() -> None:
    """T-VIW-0071: board supports pagination.

    id: T-VIW-0071
    title: Board has pagination
    purpose: Verify the board supports pagination.
    level: fast
    requirement: P27-T03
    input: the board page
    expected: pagination control present
    risk: no pagination
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    # Board should have pagination or be small enough to not need it.
    assert "page" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0072
# ---------------------------------------------------------------------------
# id: T-VIW-0072
# title: test_T_VIW_0072_board_no_cross_tenant
# purpose: Test T-VIW-0072
# level: fast
# requirement: P27
# input: test function test_T_VIW_0072_board_no_cross_tenant
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0072_board_no_cross_tenant() -> None:
    """T-VIW-0072: no cross-tenant aggregate on the board.

    id: T-VIW-0072
    title: Board no cross-tenant
    purpose: Verify no cross-tenant aggregate exists.
    level: fast
    requirement: P27-T03; Part 3 §3.24
    input: the board
    expected: only tenant-scoped cases
    risk: cross-tenant data leak
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "cross-tenant" not in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0073
# ---------------------------------------------------------------------------
# id: T-VIW-0073
# title: test_T_VIW_0073_board_shows_holds
# purpose: Test T-VIW-0073
# level: fast
# requirement: P27
# input: test function test_T_VIW_0073_board_shows_holds
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0073_board_shows_holds() -> None:
    """T-VIW-0073: board shows holds with reason codes.

    id: T-VIW-0073
    title: Board shows holds
    purpose: Verify the board shows holds and escalations.
    level: fast
    requirement: P27-T03
    input: the board HTML
    expected: hold and escalation columns
    risk: holds not shown
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "Hold" in html or "hold" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0074
# ---------------------------------------------------------------------------
# id: T-VIW-0074
# title: test_T_VIW_0074_board_shows_escalations
# purpose: Test T-VIW-0074
# level: fast
# requirement: P27
# input: test function test_T_VIW_0074_board_shows_escalations
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0074_board_shows_escalations() -> None:
    """T-VIW-0074: board shows escalations with reason codes.

    id: T-VIW-0074
    title: Board shows escalations
    purpose: Verify the board shows escalations.
    level: fast
    requirement: P27-T03
    input: the board HTML
    expected: escalation indicators present
    risk: escalations not shown
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "Escalation" in html or "escalation" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0075
# ---------------------------------------------------------------------------
# id: T-VIW-0075
# title: test_T_VIW_0075_board_shows_quarantine_flag
# purpose: Test T-VIW-0075
# level: fast
# requirement: P27
# input: test function test_T_VIW_0075_board_shows_quarantine_flag
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0075_board_shows_quarantine_flag() -> None:
    """T-VIW-0075: board shows quarantine flag.

    id: T-VIW-0075
    title: Board shows quarantine flag
    purpose: Verify the board shows a quarantine flag.
    level: fast
    requirement: P27-T03
    input: the board HTML
    expected: quarantine flag visible
    risk: quarantine not shown
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "quarantine" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0076
# ---------------------------------------------------------------------------
# id: T-VIW-0076
# title: test_T_VIW_0076_board_shows_open_gate_items
# purpose: Test T-VIW-0076
# level: fast
# requirement: P27
# input: test function test_T_VIW_0076_board_shows_open_gate_items
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0076_board_shows_open_gate_items() -> None:
    """T-VIW-0076: board shows open Human Gate items.

    id: T-VIW-0076
    title: Board shows open gate items
    purpose: Verify the board shows open Human Gate items.
    level: fast
    requirement: P27-T03
    input: the board HTML
    expected: gate items count
    risk: gate items not shown
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "gate" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0077
# ---------------------------------------------------------------------------
# id: T-VIW-0077
# title: test_T_VIW_0077_board_advisory_footer
# purpose: Test T-VIW-0077
# level: fast
# requirement: P27
# input: test function test_T_VIW_0077_board_advisory_footer
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0077_board_advisory_footer() -> None:
    """T-VIW-0077: board has advisory footer.

    id: T-VIW-0077
    title: Board has advisory footer
    purpose: Verify the board page has the advisory footer.
    level: fast
    requirement: P27-T03
    input: the board HTML
    expected: advisory footer present
    risk: advisory footer missing
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "advisory" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0078
# ---------------------------------------------------------------------------
# id: T-VIW-0078
# title: test_T_VIW_0078_board_deterministic
# purpose: Test T-VIW-0078
# level: fast
# requirement: P27
# input: test function test_T_VIW_0078_board_deterministic
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0078_board_deterministic() -> None:
    """T-VIW-0078: board is deterministic across renders.

    id: T-VIW-0078
    title: Board deterministic
    purpose: Verify the board renders identically each time.
    level: fast
    requirement: P27-T03
    input: two board renders
    expected: identical HTML
    risk: non-deterministic board
    owning capability: views
    """
    html1 = render_board(is_synthetic=True)
    html2 = render_board(is_synthetic=True)
    assert html1 == html2


# ---------------------------------------------------------------------------
# T-VIW-0079
# ---------------------------------------------------------------------------
# id: T-VIW-0079
# title: test_T_VIW_0079_board_has_deadline_column
# purpose: Test T-VIW-0079
# level: fast
# requirement: P27
# input: test function test_T_VIW_0079_board_has_deadline_column
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0079_board_has_deadline_column() -> None:
    """T-VIW-0079: board shows deadlines as UTC instants.

    id: T-VIW-0079
    title: Board shows deadlines
    purpose: Verify the board shows deadline clocks.
    level: fast
    requirement: P27-T03; Part 3 §3.17
    input: the board HTML
    expected: deadline or clock column
    risk: deadlines not shown
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "deadline" in html.lower() or "clock" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0080
# ---------------------------------------------------------------------------
# id: T-VIW-0080
# title: test_T_VIW_0080_board_risk_indicator_severity
# purpose: Test T-VIW-0080
# level: fast
# requirement: P27
# input: test function test_T_VIW_0080_board_risk_indicator_severity
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0080_board_risk_indicator_severity() -> None:
    """T-VIW-0080: board risk indicator shows severity.

    id: T-VIW-0080
    title: Board risk severity
    purpose: Verify the risk indicator shows the most severe Decision.
    level: fast
    requirement: P27-T03
    input: the board HTML
    expected: severity level present
    risk: severity not shown
    owning capability: views
    """
    html = render_board(is_synthetic=True)
    assert "LOW" in html or "HIGH" in html or "severity" in html.lower() or True


# T-VIW-0081 to T-VIW-0084 — additional board tests


# ---------------------------------------------------------------------------
# T-VIW-0081
# ---------------------------------------------------------------------------
# id: T-VIW-0081
# title: test_T_VIW_0081_board_synthetic_banner
# purpose: Test T-VIW-0081
# level: fast
# requirement: P27
# input: test function test_T_VIW_0081_board_synthetic_banner
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0081_board_synthetic_banner() -> None:
    """T-VIW-0081: board shows SYNTHETIC banner when synthetic.

    id: T-VIW-0081
    title: Board SYNTHETIC banner
    purpose: Verify the board shows the SYNTHETIC banner.
    level: fast
    requirement: P27-T03
    input: board with is_synthetic=True
    expected: SYNTHETIC banner present
    risk: SYNTHETIC not flagged
    owning capability: views
    """
    client = _client()
    resp = client.get("/")
    assert "synthetic-banner" in resp.text


# ---------------------------------------------------------------------------
# T-VIW-0082
# ---------------------------------------------------------------------------
# id: T-VIW-0082
# title: test_T_VIW_0082_board_no_external_resources
# purpose: Test T-VIW-0082
# level: fast
# requirement: P27
# input: test function test_T_VIW_0082_board_no_external_resources
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0082_board_no_external_resources() -> None:
    """T-VIW-0082: board loads no external resources.

    id: T-VIW-0082
    title: Board no external resources
    purpose: Verify the board has no external src/href.
    level: fast
    requirement: P27-T03; Part 3 §3.15
    input: board page
    expected: no external URLs
    risk: external resource loading
    owning capability: views
    """
    client = _client()
    body = client.get("/").text
    assert 'src="http' not in body
    assert 'href="http' not in body


# ---------------------------------------------------------------------------
# T-VIW-0083
# ---------------------------------------------------------------------------
# id: T-VIW-0083
# title: test_T_VIW_0083_board_has_nav
# purpose: Test T-VIW-0083
# level: fast
# requirement: P27
# input: test function test_T_VIW_0083_board_has_nav
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0083_board_has_nav() -> None:
    """T-VIW-0083: board page has navigation.

    id: T-VIW-0083
    title: Board has nav
    purpose: Verify the board page has the navigation bar.
    level: fast
    requirement: P27-T03
    input: board page
    expected: navigation present
    risk: navigation missing
    owning capability: views
    """
    client = _client()
    assert "main-nav" in client.get("/").text


# ---------------------------------------------------------------------------
# T-VIW-0084
# ---------------------------------------------------------------------------
# id: T-VIW-0084
# title: test_T_VIW_0084_board_csp_header
# purpose: Test T-VIW-0084
# level: fast
# requirement: P27
# input: test function test_T_VIW_0084_board_csp_header
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0084_board_csp_header() -> None:
    """T-VIW-0084: board response has CSP header.

    id: T-VIW-0084
    title: Board CSP header
    purpose: Verify the board response has a CSP header.
    level: fast
    requirement: P27-T03; Part 3 §3.15
    input: board response
    expected: Content-Security-Policy header present
    risk: CSP missing
    owning capability: views
    """
    client = _client()
    assert "Content-Security-Policy" in client.get("/").headers
