"""Case timeline, evidence and decision page (P27-T04).

Spec: Part 3 §3.17; P27-T04.
"""

from __future__ import annotations

from views.components import advisory_footer, escape

__all__ = ["render_case"]


def render_case(case_id: str, *, is_synthetic: bool = False) -> str:
    """Render the case timeline and evidence page."""
    parts = [
        f"<h1>Case {escape(case_id)}</h1>",
        '<section class="timeline" aria-label="Timeline">',
        "<h2>Timeline</h2>",
        '<ol class="timeline-list">',
        '<li class="timeline-item">Intake — document recorded</li>',
        "</ol>",
        "</section>",
        '<section class="evidence" aria-label="Evidence">',
        "<h2>Evidence</h2>",
        "<p>No evidence records.</p>",
        "</section>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
