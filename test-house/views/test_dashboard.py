"""Operational dashboard view tests (P39-T01).

Covers the correct-value render, the stale-data flag, the empty
states and the error state of ``views.dashboard.render_dashboard``.
"""

from __future__ import annotations

import pytest

from views.dashboard import FRESHNESS_LIMIT_SECONDS, render_dashboard, render_dashboard_error

# ---------------------------------------------------------------------------
# T-VIW-0291
# ---------------------------------------------------------------------------
# id: T-VIW-0291
# title: test_t_viw_0291_dashboard_correct_values
# purpose: Verify the dashboard renders agents, resilience, budget and evidence values.
# level: fast
# requirement: P39-T01
# input: a full payload with fresh timestamps and a matching now
# expected: all four sections render the exact values with fresh flags and labels
# risk: the dashboard displays wrong or missing operational metrics
# capability: operational-dashboard


@pytest.mark.fast
def test_t_viw_0291_dashboard_correct_values() -> None:
    payload = {
        "agents": [
            {"name": "intake-agent", "state": "running", "as_of": 1000.0},
            {"name": "review-agent", "state": "idle", "as_of": 1000.0},
        ],
        "resilience": {"index": 0.87, "band": "high", "as_of": 1000.0},
        "budget": {"limit": 100.0, "used": 25.0, "as_of": 1000.0},
        "evidence": {"records": 42, "latest_prefix": "deadbeef", "as_of": 1000.0},
    }
    html = render_dashboard(payload, now=1000.0 + 10)
    assert "intake-agent" in html
    assert "review-agent" in html
    assert "index 0.87" in html
    assert "band high" in html
    assert "limit 100.00" in html
    assert "used 25.00" in html
    assert "remaining 75.00" in html
    assert "utilization 25.0%" in html
    assert "records 42" in html
    assert "latest deadbeef" in html
    assert html.count("fresh") == 5
    assert "stale" not in html
    assert "Candidate" in html
    assert "SYNTHETIC" in html


# ---------------------------------------------------------------------------
# T-VIW-0292
# ---------------------------------------------------------------------------
# id: T-VIW-0292
# title: test_t_viw_0292_dashboard_stale_data_flagged
# purpose: Verify entries older than the freshness limit are flagged stale.
# level: fast
# requirement: P39-T01
# input: a payload whose as_of timestamps are older than the threshold
# expected: every section renders the stale flag, none renders fresh
# risk: outdated metrics are silently displayed as current
# capability: operational-dashboard


@pytest.mark.fast
def test_t_viw_0292_dashboard_stale_data_flagged() -> None:
    old = 1000.0
    now = old + FRESHNESS_LIMIT_SECONDS + 1
    payload = {
        "agents": [{"name": "intake-agent", "state": "running", "as_of": old}],
        "resilience": {"index": 0.5, "band": "medium", "as_of": old},
        "budget": {"limit": 100.0, "used": 10.0, "as_of": old},
        "evidence": {"records": 7, "latest_prefix": "aabb", "as_of": old},
    }
    html = render_dashboard(payload, now=now)
    assert ">stale<" in html
    assert ">fresh<" not in html


# ---------------------------------------------------------------------------
# T-VIW-0293
# ---------------------------------------------------------------------------
# id: T-VIW-0293
# title: test_t_viw_0293_dashboard_missing_timestamp_counts_stale
# purpose: Verify an entry without a usable as_of is treated as stale.
# level: fast
# requirement: P39-T01
# input: an agent entry lacking the as_of field
# expected: the agent row renders with the stale flag
# risk: untimestamped data is displayed as fresh
# capability: operational-dashboard


@pytest.mark.fast
def test_t_viw_0293_dashboard_missing_timestamp_counts_stale() -> None:
    payload = {"agents": [{"name": "ghost-agent", "state": "running"}]}
    html = render_dashboard(payload, now=2000.0)
    assert "ghost-agent" in html
    assert ">stale<" in html
    assert ">fresh<" not in html


# ---------------------------------------------------------------------------
# T-VIW-0294
# ---------------------------------------------------------------------------
# id: T-VIW-0294
# title: test_t_viw_0294_dashboard_empty_states
# purpose: Verify every section renders its empty state when data is absent.
# level: fast
# requirement: P39-T01
# input: an empty payload
# expected: all four empty-state strings render and no value strings appear
# risk: an empty store crashes the dashboard or hides the emptiness
# capability: operational-dashboard


@pytest.mark.fast
def test_t_viw_0294_dashboard_empty_states() -> None:
    html = render_dashboard({}, now=1000.0)
    assert "No agents reporting." in html
    assert "No resilience reading." in html
    assert "No budget reading." in html
    assert "No evidence records." in html
    assert "Candidate" in html


# ---------------------------------------------------------------------------
# T-VIW-0295
# ---------------------------------------------------------------------------
# id: T-VIW-0295
# title: test_t_viw_0295_dashboard_partial_empty_sections
# purpose: Verify present sections still render when other sections are absent.
# level: fast
# requirement: P39-T01
# input: a payload with only the evidence store populated
# expected: evidence values render while the other sections show empty states
# risk: one missing store blanks the whole dashboard
# capability: operational-dashboard


@pytest.mark.fast
def test_t_viw_0295_dashboard_partial_empty_sections() -> None:
    payload = {"evidence": {"records": 3, "latest_prefix": "cafe", "as_of": 1000.0}}
    html = render_dashboard(payload, now=1000.0 + 5)
    assert "records 3" in html
    assert "latest cafe" in html
    assert "No agents reporting." in html
    assert "No resilience reading." in html
    assert "No budget reading." in html


# ---------------------------------------------------------------------------
# T-VIW-0296
# ---------------------------------------------------------------------------
# id: T-VIW-0296
# title: test_t_viw_0296_dashboard_error_state
# purpose: Verify an unreadable store renders the error banner without raising.
# level: fast
# requirement: P39-T01
# input: render_dashboard_error with a reason string
# expected: the alert section renders the escaped reason and no metrics
# risk: a failing store raises an exception instead of an error page
# capability: operational-dashboard


@pytest.mark.fast
def test_t_viw_0296_dashboard_error_state() -> None:
    html = render_dashboard_error("store <unreadable>")
    assert "Dashboard data unavailable" in html
    assert "store &lt;unreadable&gt;" in html
    assert 'role="alert"' in html
    assert "Candidate" in html
    assert "SYNTHETIC" in html
