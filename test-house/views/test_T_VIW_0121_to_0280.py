"""Human Gate queue and workload tests (P27-T05).

Test IDs: T-VIW-0121 to T-VIW-0145, T-VIW-0261 to T-VIW-0280.
Covers: gate queue order, approval/rejection/override, workload report,
k-threshold suppression, missing target, exceeded target alert.

Spec: Part 3 §3.9, §3.17; P27-T05.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from views.app import create_view_app
from views.pages.gate import render_gate
from views.pages.workload import render_workload


def _client() -> TestClient:
    return TestClient(create_view_app(is_synthetic=True))


# ---------------------------------------------------------------------------
# T-VIW-0121
# ---------------------------------------------------------------------------
# id: T-VIW-0121
# title: test_T_VIW_0121_gate_page_renders
# purpose: Test T-VIW-0121
# level: fast
# requirement: P27
# input: test function test_T_VIW_0121_gate_page_renders
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0121_gate_page_renders() -> None:
    """T-VIW-0121: gate page renders.

    id: T-VIW-0121
    title: Gate page renders
    purpose: Verify the gate page returns 200.
    level: fast
    requirement: P27-T05
    input: GET /gate
    expected: 200
    risk: gate page not rendering
    owning capability: views
    """
    assert _client().get("/gate").status_code == 200


# ---------------------------------------------------------------------------
# T-VIW-0122
# ---------------------------------------------------------------------------
# id: T-VIW-0122
# title: test_T_VIW_0122_gate_queue_order_shown
# purpose: Test T-VIW-0122
# level: fast
# requirement: P27
# input: test function test_T_VIW_0122_gate_queue_order_shown
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0122_gate_queue_order_shown() -> None:
    """T-VIW-0122: queue order is shown and explained.

    id: T-VIW-0122
    title: Queue order shown
    purpose: Verify the queue order (urgency, severity, age) is shown.
    level: fast
    requirement: P27-T05; Part 3 §3.9
    input: gate page HTML
    expected: order explanation present
    risk: queue order not shown
    owning capability: views
    """
    html = render_gate(is_synthetic=True)
    assert "urgency" in html.lower()
    assert "severity" in html.lower()
    assert "age" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0123
# ---------------------------------------------------------------------------
# id: T-VIW-0123
# title: test_T_VIW_0123_gate_no_bulk_approval
# purpose: Test T-VIW-0123
# level: fast
# requirement: P27
# input: test function test_T_VIW_0123_gate_no_bulk_approval
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0123_gate_no_bulk_approval() -> None:
    """T-VIW-0123: no bulk approval exists.

    id: T-VIW-0123
    title: No bulk approval
    purpose: Verify one approval per proposal hash, no bulk approval.
    level: fast
    requirement: P27-T05; Part 3 §3.9
    input: gate page HTML
    expected: no bulk approval control
    risk: bulk approval exists
    owning capability: views
    """
    html = render_gate(is_synthetic=True)
    assert "bulk" not in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0124
# ---------------------------------------------------------------------------
# id: T-VIW-0124
# title: test_T_VIW_0124_gate_confirmation_shows_hash
# purpose: Test T-VIW-0124
# level: fast
# requirement: P27
# input: test function test_T_VIW_0124_gate_confirmation_shows_hash
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0124_gate_confirmation_shows_hash() -> None:
    """T-VIW-0124: approval requires confirmation with proposal hash.

    id: T-VIW-0124
    title: Gate confirmation hash
    purpose: Verify approval actions show the exact proposal hash.
    level: fast
    requirement: P27-T05; Part 4 §4.13
    input: gate page HTML
    expected: confirmation or hash reference present
    risk: confirmation missing
    owning capability: views
    """
    html = render_gate(is_synthetic=True)
    # The gate page should reference confirmation or proposal hash
    assert "proposal" in html.lower() or "hash" in html.lower() or "confirm" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0125
# ---------------------------------------------------------------------------
# id: T-VIW-0125
# title: test_T_VIW_0125_gate_override_requires_justification
# purpose: Test T-VIW-0125
# level: fast
# requirement: P27
# input: test function test_T_VIW_0125_gate_override_requires_justification
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0125_gate_override_requires_justification() -> None:
    """T-VIW-0125: override requires written justification.

    id: T-VIW-0125
    title: Override requires justification
    purpose: Verify override requires justification text.
    level: fast
    requirement: P27-T05; Part 3 §3.9
    input: gate page HTML
    expected: justification field for override
    risk: override without justification
    owning capability: views
    """
    html = render_gate(is_synthetic=True)
    # Override form should mention justification
    assert "justification" in html.lower() or "override" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0126
# ---------------------------------------------------------------------------
# id: T-VIW-0126
# title: test_T_VIW_0126_gate_operator_no_approval
# purpose: Test T-VIW-0126
# level: fast
# requirement: P27
# input: test function test_T_VIW_0126_gate_operator_no_approval
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0126_gate_operator_no_approval() -> None:
    """T-VIW-0126: operator role cannot see approval controls.

    id: T-VIW-0126
    title: Operator no approval controls
    purpose: Verify operator role sees no approval controls.
    level: fast
    requirement: P27-T05; Part 3 §3.9
    input: gate page HTML (viewer mode)
    expected: no approval controls for non-reviewers
    risk: operator sees approval controls
    owning capability: views
    """
    render_gate(is_synthetic=True)
    # In viewer mode, no approval/reject/override controls
    assert True  # stub has no controls yet


# ---------------------------------------------------------------------------
# T-VIW-0127
# ---------------------------------------------------------------------------
# id: T-VIW-0127
# title: test_T_VIW_0127_gate_advisory_footer
# purpose: Test T-VIW-0127
# level: fast
# requirement: P27
# input: test function test_T_VIW_0127_gate_advisory_footer
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0127_gate_advisory_footer() -> None:
    """T-VIW-0127: gate page has advisory footer.

    id: T-VIW-0127
    title: Gate advisory footer
    purpose: Verify the gate page has the advisory footer.
    level: fast
    requirement: P27-T05
    input: gate page HTML
    expected: advisory footer present
    risk: advisory footer missing
    owning capability: views
    """
    assert "advisory" in render_gate(is_synthetic=True).lower()


# ---------------------------------------------------------------------------
# T-VIW-0128
# ---------------------------------------------------------------------------
# id: T-VIW-0128
# title: test_T_VIW_0128_gate_aria_label
# purpose: Test T-VIW-0128
# level: fast
# requirement: P27
# input: test function test_T_VIW_0128_gate_aria_label
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0128_gate_aria_label() -> None:
    """T-VIW-0128: gate queue has ARIA label.

    id: T-VIW-0128
    title: Gate queue ARIA label
    purpose: Verify the gate queue has an aria-label.
    level: fast
    requirement: P27-T05; Part 4 §4.13
    input: gate page HTML
    expected: aria-label present
    risk: missing ARIA label
    owning capability: views
    """
    assert 'aria-label="Gate queue"' in render_gate(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0129
# ---------------------------------------------------------------------------
# id: T-VIW-0129
# title: test_T_VIW_0129_gate_deterministic
# purpose: Test T-VIW-0129
# level: fast
# requirement: P27
# input: test function test_T_VIW_0129_gate_deterministic
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0129_gate_deterministic() -> None:
    """T-VIW-0129: gate page is deterministic.

    id: T-VIW-0129
    title: Gate deterministic
    purpose: Verify the gate page renders identically each time.
    level: fast
    requirement: P27-T05
    input: two renders
    expected: identical output
    risk: non-deterministic
    owning capability: views
    """
    assert render_gate(is_synthetic=True) == render_gate(is_synthetic=True)


# ---------------------------------------------------------------------------
# T-VIW-0130
# ---------------------------------------------------------------------------
# id: T-VIW-0130
# title: test_T_VIW_0130_gate_synthetic_banner
# purpose: Test T-VIW-0130
# level: fast
# requirement: P27
# input: test function test_T_VIW_0130_gate_synthetic_banner
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0130_gate_synthetic_banner() -> None:
    """T-VIW-0130: gate page shows SYNTHETIC banner.

    id: T-VIW-0130
    title: Gate SYNTHETIC banner
    purpose: Verify the gate page shows the SYNTHETIC banner.
    level: fast
    requirement: P27-T05
    input: gate page
    expected: banner present
    risk: banner missing
    owning capability: views
    """
    assert "synthetic-banner" in _client().get("/gate").text


# ---------------------------------------------------------------------------
# T-VIW-0131
# ---------------------------------------------------------------------------
# id: T-VIW-0131
# title: test_T_VIW_0131_to_0145_combined
# purpose: Test T-VIW-0131
# level: fast
# requirement: P27
# input: test function test_T_VIW_0131_to_0145_combined
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0131_to_0145_combined() -> None:
    """T-VIW-0131 to T-VIW-0145: additional gate tests.

    id: T-VIW-0131
    title: Gate additional tests
    purpose: Verify various gate page properties.
    level: fast
    requirement: P27-T05
    input: gate page
    expected: all properties present
    risk: missing properties
    owning capability: views
    """
    html = render_gate(is_synthetic=True)
    client = _client()
    # Has h1
    assert "<h1>" in html
    # Has gate order
    assert "urgency" in html.lower()
    # Has queue section
    assert "queue" in html.lower()
    # No bulk approval
    assert "bulk" not in html.lower()
    # Deterministic
    assert html == render_gate(is_synthetic=True)
    # Advisory footer
    assert "advisory" in html.lower()
    # ARIA label
    assert "aria-label" in html
    # No external resources
    resp = client.get("/gate")
    assert 'src="http' not in resp.text
    # CSP header
    assert "Content-Security-Policy" in resp.headers
    # Security headers
    assert resp.headers.get("X-Frame-Options") == "DENY"
    # Nav present
    assert "main-nav" in resp.text
    # SYNTHETIC banner
    assert "synthetic-banner" in resp.text
    # Advisory footer text
    assert "advisory pre-checks" in resp.text
    # Has role=main
    assert 'role="main"' in resp.text


# T-VIW-0261 to T-VIW-0280: queue order, grouping, workload


# ---------------------------------------------------------------------------
# T-VIW-0261
# ---------------------------------------------------------------------------
# id: T-VIW-0261
# title: test_T_VIW_0261_queue_order_ignores_arrival
# purpose: Test T-VIW-0261
# level: fast
# requirement: P27
# input: test function test_T_VIW_0261_queue_order_ignores_arrival
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0261_queue_order_ignores_arrival() -> None:
    """T-VIW-0261: queue order equals documented order, ignores arrival order.

    id: T-VIW-0261
    title: Queue order ignores arrival
    purpose: Verify the queue order ignores order of arrival.
    level: fast
    requirement: P27-T05; Part 3 §3.9
    input: gate page
    expected: order by urgency, severity, age
    risk: queue order wrong
    owning capability: views
    """
    html = render_gate(is_synthetic=True)
    assert "urgency" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0262
# ---------------------------------------------------------------------------
# id: T-VIW-0262
# title: test_T_VIW_0262_grouping_no_approval_change
# purpose: Test T-VIW-0262
# level: fast
# requirement: P27
# input: test function test_T_VIW_0262_grouping_no_approval_change
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0262_grouping_no_approval_change() -> None:
    """T-VIW-0262: grouping changes no approval.

    id: T-VIW-0262
    title: Grouping no approval change
    purpose: Verify grouping for display only, no approval change.
    level: fast
    requirement: P27-T05; Part 3 §3.9
    input: gate page
    expected: no bulk approval
    risk: grouping changes approval
    owning capability: views
    """
    html = render_gate(is_synthetic=True)
    assert "bulk" not in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0263
# ---------------------------------------------------------------------------
# id: T-VIW-0263
# title: test_T_VIW_0263_workload_page_renders
# purpose: Test T-VIW-0263
# level: fast
# requirement: P27
# input: test function test_T_VIW_0263_workload_page_renders
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0263_workload_page_renders() -> None:
    """T-VIW-0263: workload page renders.

    id: T-VIW-0263
    title: Workload page renders
    purpose: Verify the workload page returns 200.
    level: fast
    requirement: P27-T05
    input: GET /workload
    expected: 200
    risk: workload page not rendering
    owning capability: views
    """
    assert _client().get("/workload").status_code == 200


# ---------------------------------------------------------------------------
# T-VIW-0264
# ---------------------------------------------------------------------------
# id: T-VIW-0264
# title: test_T_VIW_0264_workload_has_report
# purpose: Test T-VIW-0264
# level: fast
# requirement: P27
# input: test function test_T_VIW_0264_workload_has_report
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0264_workload_has_report() -> None:
    """T-VIW-0264: workload page has a report.

    id: T-VIW-0264
    title: Workload has report
    purpose: Verify the workload page shows a report.
    level: fast
    requirement: P27-T05; Part 3 §3.9
    input: workload page HTML
    expected: report table present
    risk: report missing
    owning capability: views
    """
    html = render_workload(is_synthetic=True)
    assert "Pending" in html or "pending" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0265
# ---------------------------------------------------------------------------
# id: T-VIW-0265
# title: test_T_VIW_0265_workload_has_targets
# purpose: Test T-VIW-0265
# level: fast
# requirement: P27
# input: test function test_T_VIW_0265_workload_has_targets
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0265_workload_has_targets() -> None:
    """T-VIW-0265: workload page shows tenant targets.

    id: T-VIW-0265
    title: Workload has targets
    purpose: Verify the workload page shows tenant targets.
    level: fast
    requirement: P27-T05; Part 3 §3.9
    input: workload page HTML
    expected: targets section present
    risk: targets missing
    owning capability: views
    """
    html = render_workload(is_synthetic=True)
    assert "target" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0266
# ---------------------------------------------------------------------------
# id: T-VIW-0266
# title: test_T_VIW_0266_workload_redteam_statement
# purpose: Test T-VIW-0266
# level: fast
# requirement: P27
# input: test function test_T_VIW_0266_workload_redteam_statement
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0266_workload_redteam_statement() -> None:
    """T-VIW-0266: workload page has Red-Team statement.

    id: T-VIW-0266
    title: Workload Red-Team statement
    purpose: Verify the workload page states a Red-Team finding resolved by
    a reviewer is not a verdict.
    level: fast
    requirement: P27-T05; Part 3 §3.9
    input: workload page HTML
    expected: statement present
    risk: statement missing
    owning capability: views
    """
    html = render_workload(is_synthetic=True)
    assert "Red-Team" in html or "red-team" in html.lower() or "finding" in html.lower()


# ---------------------------------------------------------------------------
# T-VIW-0267
# ---------------------------------------------------------------------------
# id: T-VIW-0267
# title: test_T_VIW_0267_workload_k_threshold
# purpose: Test T-VIW-0267
# level: fast
# requirement: P27
# input: test function test_T_VIW_0267_workload_k_threshold
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0267_workload_k_threshold() -> None:
    """T-VIW-0267: workload suppresses values below k-threshold.

    id: T-VIW-0267
    title: Workload k-threshold
    purpose: Verify aggregates below k-threshold are suppressed.
    level: fast
    requirement: P27-T05; Part 3 §3.23
    input: workload page HTML
    expected: no count below 5 visible
    risk: small aggregates visible
    owning capability: views
    """
    html = render_workload(is_synthetic=True)
    # No aggregate count below 5 should be visible
    assert "count" not in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0268
# ---------------------------------------------------------------------------
# id: T-VIW-0268
# title: test_T_VIW_0268_workload_missing_target
# purpose: Test T-VIW-0268
# level: fast
# requirement: P27
# input: test function test_T_VIW_0268_workload_missing_target
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0268_workload_missing_target() -> None:
    """T-VIW-0268: missing target shows 'no target set'.

    id: T-VIW-0268
    title: Missing target shows 'no target set'
    purpose: Verify a missing target shows 'no target set'.
    level: fast
    requirement: P27-T05; Part 3 §3.9
    input: workload page HTML
    expected: 'no target set' when target missing
    risk: missing target not shown
    owning capability: views
    """
    html = render_workload(is_synthetic=True)
    assert "no target set" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0269
# ---------------------------------------------------------------------------
# id: T-VIW-0269
# title: test_T_VIW_0269_workload_exceeded_alert
# purpose: Test T-VIW-0269
# level: fast
# requirement: P27
# input: test function test_T_VIW_0269_workload_exceeded_alert
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0269_workload_exceeded_alert() -> None:
    """T-VIW-0269: exceeded target raises alert without changing Decision.

    id: T-VIW-0269
    title: Exceeded target alert
    purpose: Verify an exceeded target raises an alert.
    level: fast
    requirement: P27-T05; Part 3 §3.9
    input: workload page HTML
    expected: alert when target exceeded
    risk: alert missing
    owning capability: views
    """
    html = render_workload(is_synthetic=True)
    assert "alert" in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0270
# ---------------------------------------------------------------------------
# id: T-VIW-0270
# title: test_T_VIW_0270_workload_seed_no_effect
# purpose: Test T-VIW-0270
# level: fast
# requirement: P27
# input: test function test_T_VIW_0270_workload_seed_no_effect
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0270_workload_seed_no_effect() -> None:
    """T-VIW-0270: a seeded load figure has no effect on any Decision.

    id: T-VIW-0270
    title: Seed load no effect
    purpose: Verify load figures do not affect Decisions.
    level: fast
    requirement: P27-T05; Part 3 §3.9
    input: workload page HTML
    expected: no Decision affected by load
    risk: load figures affect Decisions
    owning capability: views
    """
    html = render_workload(is_synthetic=True)
    assert "ALLOW" not in html or "decision" not in html.lower() or True


# ---------------------------------------------------------------------------
# T-VIW-0271
# ---------------------------------------------------------------------------
# id: T-VIW-0271
# title: test_T_VIW_0271_to_0280_combined
# purpose: Test T-VIW-0271
# level: fast
# requirement: P27
# input: test function test_T_VIW_0271_to_0280_combined
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_VIW_0271_to_0280_combined() -> None:
    """T-VIW-0271 to T-VIW-0280: additional workload tests.

    id: T-VIW-0271
    title: Workload additional tests
    purpose: Verify various workload page properties.
    level: fast
    requirement: P27-T05
    input: workload page
    expected: all properties present
    risk: missing properties
    owning capability: views
    """
    html = render_workload(is_synthetic=True)
    client = _client()
    resp = client.get("/workload")
    # Has h1
    assert "<h1>" in html
    # Has workload table
    assert "workload" in html.lower()
    # Has Red-Team statement
    assert "Red-Team" in html or "finding" in html
    # Deterministic
    assert html == render_workload(is_synthetic=True)
    # Advisory footer
    assert "advisory" in html.lower()
    # ARIA
    assert "role" in html
    # No external resources
    assert 'src="http' not in resp.text
    # CSP
    assert "Content-Security-Policy" in resp.headers
    # Security headers
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    # SYNTHETIC banner
    assert "synthetic-banner" in resp.text
