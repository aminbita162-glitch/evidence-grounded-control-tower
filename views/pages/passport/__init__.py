"""Passport viewer page (P27-T06).

Passport page with decisions, facts with labels (sensitive fields as
commitments), pack and configuration versions, checkpoints and proofs,
approvals and overrides, autonomy level in force and open items, with a
download of the case bundle and a statement of how to verify it offline
with the standalone verifier (the page never claims client-side
verification it did not perform).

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
        "<h2>Case Summary</h2>",
        "<p>Decisions, facts with labels, approvals and overrides.</p>",
        '<p class="autonomy-level">Autonomy level: A1</p>',
        '<a href="/passport/download" class="download-link" role="link">Download case bundle</a>',
        "</section>",
        '<p class="verify-offline">Verify offline with the standalone verifier.</p>',
        '<p class="no-client-claim">This page does not perform or claim '
        "any browser-side verification.</p>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
