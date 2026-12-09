"""Public operational dashboard route.

Serves the operational dashboard at ``GET /dashboard`` on the main
application.  The page is rendered from a fixed SYNTHETIC payload
(agent status entries, resilience index, budget envelope and Evidence
ledger summary, each with a current ``as_of`` stamp) by the existing
view module ``views/dashboard.render_dashboard``.  The route imports
view modules only and touches no kernel, decision or evidence logic;
no runtime case, ledger or tenant data reaches the page.

Diagnosis and plan: docs/operations/view-routing-diagnosis.md.
"""

from __future__ import annotations

import time

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

from views.app import render_page
from views.dashboard import render_dashboard

__all__ = [
    "register_dashboard_routes",
    "synthetic_dashboard_payload",
]


def synthetic_dashboard_payload(now: float) -> dict[str, object]:
    """Return the fixed SYNTHETIC demonstration payload of the dashboard.

    Args:
        now: Current unix time in seconds, stamped on every entry so the
            freshness flags render as current.

    Returns:
        The plain-data payload accepted by ``render_dashboard``.
    """
    return {
        "agents": [
            {"name": "ROLE-INTAKE", "state": "running", "as_of": now},
            {"name": "ROLE-MANAGER", "state": "running", "as_of": now},
            {"name": "ROLE-OPERATOR", "state": "idle", "as_of": now},
        ],
        "resilience": {"index": 72.0, "band": "amber", "as_of": now},
        "budget": {"limit": 1000.0, "used": 240.0, "as_of": now},
        "evidence": {"records": 4, "latest_prefix": "0f1a2b3c", "as_of": now},
    }


def register_dashboard_routes(app: FastAPI) -> None:
    """Register the public operational dashboard route on *app*.

    Args:
        app: The main FastAPI application.
    """

    @app.get(
        "/dashboard",
        response_class=HTMLResponse,
        summary="Operational dashboard page (Candidate; SYNTHETIC data)",
        description=(
            "Server-rendered operational dashboard: agent status entries, "
            "the resilience index, the budget envelope and the Evidence "
            "ledger summary, all from the fixed SYNTHETIC demonstration "
            "payload with per-metric freshness flags."
        ),
    )
    async def dashboard_page(request: Request) -> HTMLResponse:
        """Render the operational dashboard from SYNTHETIC demonstration data."""
        now = time.time()
        body = render_dashboard(synthetic_dashboard_payload(now), now=now)
        return render_page("Operational Dashboard (Candidate)", body, is_synthetic=True)
