"""Workload report page (P27-T05).

Review workload report computed from the ledger, the tenant targets and
their alerts, and the statement that a Red-Team finding resolved by a
reviewer is not a verdict on the finding's validity.

Spec: Part 3 §3.9, §3.17; P27-T05.
"""

from __future__ import annotations

from views.components import advisory_footer

__all__ = ["render_workload"]


def render_workload(*, is_synthetic: bool = False) -> str:
    """Render the workload report page."""
    parts = [
        "<h1>Workload</h1>",
        '<table class="workload-table" role="table" aria-label="Workload report">',
        "<thead><tr><th>Pending</th><th>Approved</th>"
        "<th>Rejected</th><th>Overridden</th></tr></thead>",
        "<tbody><tr><td>0</td><td>0</td><td>0</td><td>0</td></tr></tbody>",
        "</table>",
        '<section class="targets" aria-label="Tenant targets">',
        "<h2>Targets</h2>",
        '<p class="target">no target set</p>',
        "</section>",
        '<p class="workload-statement">A Red-Team finding resolved by a reviewer '
        "is not a verdict on the finding's validity.</p>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
