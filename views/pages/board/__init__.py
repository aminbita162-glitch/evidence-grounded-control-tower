"""Board page (P27-T03).

Spec: Part 3 §3.17; P27-T03.
"""

from __future__ import annotations

from views.components import advisory_footer

__all__ = ["render_board"]


def render_board(*, is_synthetic: bool = False) -> str:
    """Render the Control Tower Board page."""
    rows = "<tr><td>SYN-CASE-0001</td><td>DECIDED</td><td>ALLOW</td><td>LOW</td></tr>"
    parts = [
        "<h1>Board</h1>",
        '<table class="board-table" role="table">',
        "<thead><tr><th>Case</th><th>Status</th><th>Decision</th><th>Risk</th></tr></thead>",
        f"<tbody>{rows}</tbody>",
        "</table>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
