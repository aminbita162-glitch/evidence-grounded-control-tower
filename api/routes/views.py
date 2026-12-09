"""Public view routes for the live application.

Serves the nine navigation targets of the Observatory page (Board,
Human Gate, Workload, Passport, Memory, Simulation, Autonomy,
Capabilities and API Docs) on the main application.  Every page is
rendered by the existing view modules of the view layer through the
shared page layout, with the Candidate title, the Candidate /
SYNTHETIC stamps and the SYNTHETIC banner.  No runtime case, ledger
or tenant data reaches any page; the routes import view modules only
and touch no kernel, decision or evidence logic.

Each route is published in the OpenAPI document with an operationId
and a summary, matching the published-contract checks.

Diagnosis and plan: docs/operations/view-routing-diagnosis.md.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.routing import APIRoute

from views.app import render_page
from views.components import data_origin_stamp, label_stamp

__all__ = [
    "register_view_routes",
]


def _candidate_body(body: str) -> str:
    """Prefix a page body with the Candidate / SYNTHETIC stamps."""
    return f"<p>{label_stamp('Candidate')} {data_origin_stamp('SYNTHETIC')}</p>{body}"


def register_view_routes(app: FastAPI) -> None:
    """Register the public navigation view routes on *app*.

    Args:
        app: The main FastAPI application.
    """

    @app.get(
        "/",
        response_class=HTMLResponse,
        summary="Board page (Candidate; SYNTHETIC data)",
        description=(
            "Server-rendered Control Tower Board page: the SYNTHETIC "
            "demonstration case table with the advisory footer."
        ),
    )
    async def board_page(request: Request) -> HTMLResponse:
        """Render the Board page from SYNTHETIC demonstration data."""
        from views.pages.board import render_board

        body = render_board(is_synthetic=True)
        return render_page(
            "Board (Candidate)", _candidate_body(body), is_synthetic=True, active_nav="/"
        )

    @app.get(
        "/gate",
        response_class=HTMLResponse,
        summary="Human Gate queue page (Candidate; SYNTHETIC data)",
        description=(
            "Server-rendered Human Gate queue page: the SYNTHETIC "
            "demonstration queue of decisions awaiting human confirmation."
        ),
    )
    async def gate_page(request: Request) -> HTMLResponse:
        """Render the Human Gate page from SYNTHETIC demonstration data."""
        from views.pages.gate import render_gate

        body = render_gate(is_synthetic=True)
        return render_page(
            "Human Gate (Candidate)", _candidate_body(body), is_synthetic=True, active_nav="/gate"
        )

    @app.get(
        "/workload",
        response_class=HTMLResponse,
        summary="Workload report page (Candidate; SYNTHETIC data)",
        description=(
            "Server-rendered workload report page over the SYNTHETIC "
            "demonstration workload."
        ),
    )
    async def workload_page(request: Request) -> HTMLResponse:
        """Render the Workload page from SYNTHETIC demonstration data."""
        from views.pages.workload import render_workload

        body = render_workload(is_synthetic=True)
        return render_page(
            "Workload (Candidate)",
            _candidate_body(body),
            is_synthetic=True,
            active_nav="/workload",
        )

    @app.get(
        "/passport",
        response_class=HTMLResponse,
        summary="Passport viewer page (Candidate; SYNTHETIC data)",
        description=(
            "Server-rendered selective-disclosure passport viewer page over "
            "the SYNTHETIC demonstration decision."
        ),
    )
    async def passport_page(request: Request) -> HTMLResponse:
        """Render the Passport page from SYNTHETIC demonstration data."""
        from views.pages.passport import render_passport

        body = render_passport(is_synthetic=True)
        return render_page(
            "Passport (Candidate)",
            _candidate_body(body),
            is_synthetic=True,
            active_nav="/passport",
        )

    @app.get(
        "/memory",
        response_class=HTMLResponse,
        summary="Memory inspector page (Candidate; SYNTHETIC data)",
        description=(
            "Server-rendered memory inspector page over the SYNTHETIC "
            "demonstration memory records."
        ),
    )
    async def memory_page(request: Request) -> HTMLResponse:
        """Render the Memory page from SYNTHETIC demonstration data."""
        from views.pages.memory import render_memory

        body = render_memory(is_synthetic=True)
        return render_page(
            "Memory (Candidate)", _candidate_body(body), is_synthetic=True, active_nav="/memory"
        )

    @app.get(
        "/simulation",
        response_class=HTMLResponse,
        summary="Simulation viewer page (Candidate; SYNTHETIC data)",
        description=(
            "Server-rendered simulation viewer page over the SYNTHETIC "
            "demonstration simulation results."
        ),
    )
    async def simulation_page(request: Request) -> HTMLResponse:
        """Render the Simulation page from SYNTHETIC demonstration data."""
        from views.pages.simulation import render_simulation

        body = render_simulation(is_synthetic=True)
        return render_page(
            "Simulation (Candidate)",
            _candidate_body(body),
            is_synthetic=True,
            active_nav="/simulation",
        )

    @app.get(
        "/autonomy",
        response_class=HTMLResponse,
        summary="Autonomy console page (Candidate; SYNTHETIC data)",
        description=(
            "Server-rendered autonomy console page over the SYNTHETIC "
            "demonstration autonomy limits."
        ),
    )
    async def autonomy_page(request: Request) -> HTMLResponse:
        """Render the Autonomy page from SYNTHETIC demonstration data."""
        from views.pages.autonomy import render_autonomy

        body = render_autonomy(is_synthetic=True)
        return render_page(
            "Autonomy (Candidate)",
            _candidate_body(body),
            is_synthetic=True,
            active_nav="/autonomy",
        )

    @app.get(
        "/capabilities",
        response_class=HTMLResponse,
        summary="Capability registry page (Candidate; SYNTHETIC data)",
        description=(
            "Server-rendered capability registry page over the SYNTHETIC "
            "demonstration registry."
        ),
    )
    async def capabilities_page(request: Request) -> HTMLResponse:
        """Render the Capabilities page from SYNTHETIC demonstration data."""
        from views.pages.capability import render_capabilities

        body = render_capabilities(is_synthetic=True)
        return render_page(
            "Capabilities (Candidate)",
            _candidate_body(body),
            is_synthetic=True,
            active_nav="/capabilities",
        )

    @app.get(
        "/api-docs",
        response_class=HTMLResponse,
        summary="Runtime route catalogue page (Candidate)",
        description=(
            "Server-rendered catalogue of the live application routes with "
            "their methods, paths and OpenAPI annotations."
        ),
    )
    async def api_docs_page(request: Request) -> HTMLResponse:
        """Render the runtime route catalogue page."""
        from views.apidocs import render_api_catalogue

        routes: list[dict[str, str]] = []
        for route in app.routes:
            if not isinstance(route, APIRoute):
                continue
            for method in route.methods or ():
                if method == "HEAD":
                    continue
                routes.append(
                    {
                        "method": method,
                        "path": route.path,
                        "operation_id": route.name,
                        "summary": (route.summary or route.name),
                    }
                )
        body = render_api_catalogue(routes)
        return render_page(
            "API Documentation (Candidate)",
            _candidate_body(body),
            is_synthetic=True,
            active_nav="/api-docs",
        )
