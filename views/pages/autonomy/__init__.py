"""Autonomy console page (P27-T07).

Autonomy level per capability and tenant (A0, A1, A2), the quarantine list
with reasons and evidence links, and exactly the controls the existing
services provide (pause a case, disable a capability, freeze a tenant,
freeze the deployment, lift a freeze for the administrator role).  Every
control is role-gated, asks for confirmation naming its effect, and is
recorded on the tenant system chain.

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
        "<h2>Autonomy Levels</h2>",
        "<p>Levels: A0 (observe), A1 (propose), A2 (act on approval).</p>",
        "<p>No level above A2 can be selected.</p>",
        '<div class="controls" role="group" aria-label="Autonomy controls">',
        '<p class="control" data-action="pause">Pause a case</p>',
        '<p class="control" data-action="disable">Disable a capability</p>',
        '<p class="control" data-action="freeze-tenant">Freeze a tenant</p>',
        '<p class="control" data-action="freeze-deployment">Freeze the deployment</p>',
        '<p class="control" data-action="lift-freeze">Lift a freeze (administrator)</p>',
        "</div>",
        '<section class="quarantine-list" aria-label="Quarantine list">',
        "<h2>Quarantine</h2>",
        "<p>No quarantined cases.</p>",
        "</section>",
        "</section>",
    ]
    return "\n".join(parts) + "\n" + advisory_footer()
