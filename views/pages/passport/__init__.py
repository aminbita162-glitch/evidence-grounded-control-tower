"""Passport viewer page (P27-T06).

Spec: Part 3 §3.10, §3.17; P27-T06.
"""

from __future__ import annotations

from views.components import advisory_footer

__all__ = ["render_passport"]


def render_passport(*, is_synthetic: bool = False) -> str:
    """Render the passport viewer page."""
    parts = [
        "<h1>Passport</h1>",
        '<section class="passport" aria-label="Passport">',
        "<p>Case summary, decisions, facts, approvals and overrides.</p>",
        '<a href="/passport/download" class="download-link">Download case bundle</a>',
        "</section>",
        '<p class="verify-offline">Verify offline with the standalone verifier.</p>',
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
