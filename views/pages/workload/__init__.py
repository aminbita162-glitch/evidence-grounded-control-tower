"""Workload report page (P27-T05).

Spec: Part 3 §3.9, §3.17; P27-T05.
"""

from __future__ import annotations

from views.components import advisory_footer

__all__ = ["render_workload"]


def render_workload(*, is_synthetic: bool = False) -> str:
    """Render the workload report page."""
    parts = [
        "<h1>Workload</h1>",
        '<table class="workload-table" role="table">',
        "<thead><tr><th>Pending</th><th>Approved</th><th>Rejected</th><th>Overridden</th></tr></thead>",
        "<tbody><tr><td>0</td><td>0</td><td>0</td><td>0</td></tr></tbody>",
        "</table>",
        '<p class="workload-statement">A Red-Team finding resolved by a reviewer is not'
        " a verdict on the finding validity.</p>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
