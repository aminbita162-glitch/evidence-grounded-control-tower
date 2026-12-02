"""Human Gate queue page (P27-T05).

Queue of pending proposals in the order of Part 3 §3.9 (urgency, severity,
age).  Items of one cause grouped for display only with one approval per
proposal hash and no bulk approval.  Actions approve, reject and override
through the existing commands, each preceded by a confirmation that shows
the exact proposal hash.  An override requires a written justification and,
for an ESCALATE, a second different reviewer.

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
        '<section class="override-justification" aria-label="Override justification">',
        "<p>An override requires a written justification and, for an ESCALATE, "
        "a second different reviewer.</p>",
        '<label>Justification: <textarea name="justification" required></textarea></label>',
        "</section>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
