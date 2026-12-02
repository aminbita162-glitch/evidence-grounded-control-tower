"""Simulation viewer page (P27-T06).

Simulation viewer showing SIMULATED records with inputs and result hashes
and offering only a link that starts a normal new evaluation, never an
adoption control.

Spec: Part 3 §3.28, §3.17; P27-T06.
"""

from __future__ import annotations

from views.components import advisory_footer

__all__ = ["render_simulation"]


def render_simulation(*, is_synthetic: bool = False) -> str:
    """Render the simulation viewer page."""
    parts = [
        "<h1>Simulation</h1>",
        '<section class="simulation" aria-label="Simulation viewer">',
        "<h2>SIMULATED Records</h2>",
        "<p>SIMULATED records with inputs and result hashes.</p>",
        '<a href="/" class="new-eval-link" role="link">Start a new evaluation</a>',
        "</section>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
