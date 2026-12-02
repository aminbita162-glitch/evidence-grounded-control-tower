"""Simulation viewer page (P27-T06).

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
        "<p>SIMULATED records with inputs and result hashes.</p>",
        '<a href="/" class="new-eval-link">Start a new evaluation</a>',
        "</section>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
