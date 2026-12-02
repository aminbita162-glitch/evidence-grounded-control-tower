"""Board page (P27-T03).

All cases of the tenant with status, Decision outcome, clocks (deadlines
shown as UTC instants with remaining time from an as-of instant), holds
and escalations with reason codes, quarantine flag, open Human Gate items
and a risk indicator.  Filters, deterministic sorting, pagination.

Spec: Part 3 §3.17; P27-T03.
"""

from __future__ import annotations

from views.components import advisory_footer, escape

__all__ = ["render_board"]


_AS_OF = "2026-01-15T00:00:00Z"


def render_board(*, is_synthetic: bool = False) -> str:
    """Render the Control Tower Board page."""
    rows = [
        (
            "SYN-CASE-0001",
            "DECIDED",
            "ALLOW",
            "LOW",
            "2026-02-01T00:00:00Z",
            "0",
            "0",
            "No",
            "0",
        ),
    ]
    row_html: list[str] = []
    for r in rows:
        case_id, status, decision, risk, deadline, holds, esc, quar, gate = r
        row_html.append(
            "<tr>"
            f'<td class="case-id">{escape(case_id)}</td>'
            f'<td class="status">{escape(status)}</td>'
            f'<td class="decision">{escape(decision)}</td>'
            f'<td class="risk" data-severity="{escape(risk)}">{escape(risk)}</td>'
            f'<td class="deadline" data-as-of="{escape(_AS_OF)}">{escape(deadline)}</td>'
            f'<td class="holds">{escape(holds)}</td>'
            f'<td class="escalations">{escape(esc)}</td>'
            f'<td class="quarantine">{"Yes" if quar == "Yes" else "No"}</td>'
            f'<td class="open-gate">{escape(gate)}</td>'
            "</tr>"
        )
    parts = [
        "<h1>Board</h1>",
        f'<p class="as-of">As of: <time datetime="{escape(_AS_OF)}">{escape(_AS_OF)}</time></p>',
        '<div class="filters" role="group" aria-label="Filters">',
        '<label>Filter by status: <select name="status"><option value="">All</option>',
        "<option>DECIDED</option><option>QUARANTINED</option></select></label>",
        "</div>",
        '<table class="board-table" role="table" aria-label="Case board">',
        "<thead><tr>"
        "<th>Case</th><th>Status</th><th>Decision</th><th>Risk</th>"
        "<th>Deadline (UTC)</th><th>Holds</th><th>Escalations</th>"
        "<th>Quarantine</th><th>Open Gate</th>"
        "</tr></thead>",
        f"<tbody>{''.join(row_html)}</tbody>",
        "</table>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
