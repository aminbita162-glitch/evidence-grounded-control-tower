"""Autonomy console page (P27-T07).

Spec: Part 3 §3.30, §3.17; P27-T07.
"""

from __future__ import annotations

from views.components import advisory_footer

__all__ = ["render_autonomy"]


def render_autonomy(*, is_synthetic: bool = False) -> str:
    """Render the autonomy console page."""
    parts = [
        "<h1>Autonomy</h1>",
        '<section class="autonomy" aria-label="Autonomy console">',
        "<p>Autonomy levels: A0 (observe), A1 (propose), A2 (act on approval).</p>",
        "<p>No level above A2 can be selected.</p>",
        "</section>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
