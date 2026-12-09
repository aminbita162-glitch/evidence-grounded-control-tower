"""Live agent observatory route (public).

Serves the observatory page at ``GET /observatory`` on the main
application.  The page is rendered from the SYNTHETIC demonstration
event stream only: no runtime case, ledger or tenant data reaches it.
The operation is excluded from the OpenAPI document because it serves
an HTML view, not an API operation.

Spec: Part 3 §3.17; views/observatory.py.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from views.app import render_page
from views.observatory import render_observatory, synthetic_events

__all__ = [
    "register_observatory_routes",
]


def register_observatory_routes(app: FastAPI) -> None:
    """Register the public observatory page route on *app*.

    Args:
        app: The main FastAPI application.
    """

    @app.get(
        "/observatory",
        response_class=HTMLResponse,
        summary="Agent Observatory page (Candidate; SYNTHETIC data)",
        description=(
            "Server-rendered observatory page: the agent step timeline, the "
            "Merkle root and one inclusion proof entry per step, replayed "
            "from a fixed SYNTHETIC demonstration event stream."
        ),
    )
    async def observatory_page() -> HTMLResponse:
        """Render the observatory page from the SYNTHETIC event stream."""
        from kernel.ledger.replay import build_observatory_trace, observatory_payload

        trace = build_observatory_trace(synthetic_events())
        body = render_observatory(observatory_payload(trace))
        return render_page("Agent Observatory (Candidate)", body, is_synthetic=True)
