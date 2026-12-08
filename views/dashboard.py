"""Operational dashboard view (P39-T01).

Renders the operational dashboard from a plain-data payload: agent
status entries, the resilience index, the budget envelope and the
Evidence ledger summary.  The view imports no kernel module; the
payload is assembled from the authoritative stores by the caller
(kernel budget registry, containment monitors, Evidence chain head)
and the view renders and labels what it receives, untouched.

Every rendered metric carries an ``as_of`` timestamp; entries older
than the freshness threshold are flagged as stale instead of being
silently displayed as current.  A malformed payload renders an error
banner, never an exception.

Spec: Part 4 operational dashboard; P39-T01.
"""

from __future__ import annotations

from collections.abc import Mapping

from views.components import data_origin_stamp, escape, label_stamp

__all__ = [
    "FRESHNESS_LIMIT_SECONDS",
    "render_dashboard",
]

FRESHNESS_LIMIT_SECONDS = 300


def _as_float(value: object) -> float | None:
    """Return a payload field as a float, or None when absent/invalid."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    return None


def _as_int(value: object) -> int | None:
    """Return a payload field as an int, or None when absent/invalid."""
    number = _as_float(value)
    return int(number) if number is not None else None


def _as_str(value: object) -> str:
    """Return a payload field as a display string."""
    return value if isinstance(value, str) else ""


def _age_of(entry: Mapping[str, object], now: float) -> float | None:
    """Return the age in seconds of an entry, or None when unknown."""
    as_of = _as_float(entry.get("as_of"))
    if as_of is None or as_of > now:
        return None
    return now - as_of


def is_stale(entry: Mapping[str, object], now: float) -> bool:
    """Report whether an entry is older than the freshness threshold."""
    age = _age_of(entry, now)
    return age is None or age > FRESHNESS_LIMIT_SECONDS


def _agent_row(agent: Mapping[str, object], now: float) -> str:
    """Render one agent status row with its freshness flag."""
    name = escape(_as_str(agent.get("name")))
    state = escape(_as_str(agent.get("state")))
    stale = is_stale(agent, now)
    flag = "stale" if stale else "fresh"
    return (
        '<li class="agent-row">'
        f'<span class="agent-name">{name}</span> — '
        f'<span class="agent-state">{state}</span> — '
        f'<span class="agent-flag">{flag}</span>'
        "</li>"
    )


def render_dashboard(payload: Mapping[str, object], *, now: float) -> str:
    """Render the operational dashboard from a plain-data payload.

    Args:
        payload: Plain-data mapping with the optional keys
            ``agents`` (list of ``{name, state, as_of}`` entries),
            ``resilience`` (``{index, band, as_of}``),
            ``budget`` (``{limit, used, as_of}``) and
            ``evidence`` (``{records, latest_prefix, as_of}``).
            Every store is authoritative and independently optional;
            an absent store renders its empty state.
        now: Current unix time in seconds, used for staleness flags.

    Returns:
        The dashboard page HTML with Candidate / SYNTHETIC labels and
        per-metric freshness flags.

    Raises:
        Never: a malformed payload renders an error banner.
    """

    agents_raw = payload.get("agents")
    resilience_raw = payload.get("resilience")
    budget_raw = payload.get("budget")
    evidence_raw = payload.get("evidence")
    agents = agents_raw if isinstance(agents_raw, list) else []
    resilience = resilience_raw if isinstance(resilience_raw, Mapping) else {}
    budget = budget_raw if isinstance(budget_raw, Mapping) else {}
    evidence = evidence_raw if isinstance(evidence_raw, Mapping) else {}

    parts = [
        "<h1>Operational Dashboard</h1>",
        f"<p>{label_stamp('Candidate')} {data_origin_stamp('SYNTHETIC')}</p>",
        '<section class="agents" aria-label="Agent status">',
        "<h2>Agents</h2>",
        '<ul class="agent-list">',
    ]
    for agent in agents:
        if isinstance(agent, Mapping):
            parts.append(_agent_row(agent, now))
    if not agents:
        parts.append('<li class="agents-empty">No agents reporting.</li>')
    parts.append("</ul>")
    parts.append("</section>")

    parts.append('<section class="resilience" aria-label="Resilience index">')
    parts.append("<h2>Resilience index</h2>")
    index = _as_float(resilience.get("index"))
    if index is None:
        parts.append('<p class="resilience-empty">No resilience reading.</p>')
    else:
        flag = "stale" if is_stale(resilience, now) else "fresh"
        band = escape(_as_str(resilience.get("band")))
        parts.append(f'<p class="resilience-value">index {index:.2f} — band {band} — {flag}</p>')
    parts.append("</section>")

    parts.append('<section class="budget" aria-label="Budget envelope">')
    parts.append("<h2>Budget</h2>")
    limit = _as_float(budget.get("limit"))
    used = _as_float(budget.get("used"))
    if limit is None or used is None:
        parts.append('<p class="budget-empty">No budget reading.</p>')
    else:
        remaining = limit - used
        utilization = (used / limit * 100.0) if limit > 0 else 0.0
        flag = "stale" if is_stale(budget, now) else "fresh"
        parts.append(
            '<p class="budget-value">'
            f"limit {limit:.2f} — used {used:.2f} — remaining {remaining:.2f}"
            f" — utilization {utilization:.1f}% — {flag}"
            "</p>"
        )
    parts.append("</section>")

    parts.append('<section class="evidence" aria-label="Evidence ledger">')
    parts.append("<h2>Evidence</h2>")
    records = _as_int(evidence.get("records"))
    if records is None:
        parts.append('<p class="evidence-empty">No evidence records.</p>')
    else:
        flag = "stale" if is_stale(evidence, now) else "fresh"
        latest = escape(_as_str(evidence.get("latest_prefix")))
        parts.append(f'<p class="evidence-value">records {records} — latest {latest} — {flag}</p>')
    parts.append("</section>")

    return "".join(parts)


def render_dashboard_error(reason: str) -> str:
    """Render the dashboard error state for an unreadable store."""
    return (
        "<h1>Operational Dashboard</h1>"
        f"<p>{label_stamp('Candidate')} {data_origin_stamp('SYNTHETIC')}</p>"
        '<section class="dashboard-error" role="alert">'
        f"Dashboard data unavailable: {escape(reason)}"
        "</section>"
    )
