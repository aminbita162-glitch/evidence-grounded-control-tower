"""Human Gate queue page (P27-T05).

Spec: Part 3 §3.9, §3.17; P27-T05.
"""

from __future__ import annotations

from views.components import advisory_footer

__all__ = ["render_gate"]


def render_gate(*, is_synthetic: bool = False) -> str:
    """Render the Human Gate queue page."""
    parts = [
        "<h1>Human Gate</h1>",
        '<p class="gate-order">Queue order: urgency, severity, age</p>',
        '<section class="gate-queue" aria-label="Gate queue">',
        "<p>No pending proposals.</p>",
        "</section>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
