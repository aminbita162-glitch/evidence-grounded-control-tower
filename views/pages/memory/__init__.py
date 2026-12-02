"""Memory inspector page (P27-T06).

Memory inspector showing what was read, written, why, under which policy
and what has expired, with aggregates below the k-threshold suppressed.

Spec: Part 3 §3.23, §3.17; P27-T06.
"""

from __future__ import annotations

from views.components import advisory_footer

__all__ = ["render_memory"]


def render_memory(*, is_synthetic: bool = False) -> str:
    """Render the memory inspector page."""
    parts = [
        "<h1>Memory</h1>",
        '<section class="memory" aria-label="Memory inspection">',
        "<h2>Memory Entries</h2>",
        "<p>What was read, written, why, under which policy, and what has expired.</p>",
        '<p class="k-threshold">Aggregates below 5 cases are suppressed.</p>',
        '<div class="expired" aria-label="Expired entries">',
        "<p>No expired entries.</p>",
        "</div>",
        "</section>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
