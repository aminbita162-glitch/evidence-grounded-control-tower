"""View application factory (P27-T02).

Creates a FastAPI app that serves server-rendered HTML pages.  Every page
uses the base layout with CSP, security headers, and autoescaping.  State-
changing forms carry a CSRF token.  The view app is separate from the API
app and can be mounted alongside it.

Spec: Part 3 §3.17; P27-T02.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

from views.components import csrf_token, generate_nonce
from views.layout import SECURITY_HEADERS, render_layout

__all__ = [
    "create_view_app",
    "render_page",
]


def render_page(
    title: str,
    body: str,
    *,
    is_synthetic: bool = False,
    rtl: bool = False,
    active_nav: str = "",
) -> HTMLResponse:
    """Render a page with the base layout and return an HTMLResponse.

    Applies CSP, security headers, and a per-response nonce.
    """
    nonce = generate_nonce()
    token = csrf_token()
    html = render_layout(
        title=title,
        body=body,
        nonce=nonce,
        active_nav=active_nav,
        is_synthetic=is_synthetic,
        rtl=rtl,
        csrf_token=token,
    )
    headers = dict(SECURITY_HEADERS)
    headers["Content-Security-Policy"] = f"default-src 'none'; script-src 'self' 'nonce-{nonce}'"
    return HTMLResponse(content=html, headers=headers)


def create_view_app(*, is_synthetic: bool = True) -> FastAPI:
    """Create the view application with all page routes.

    Args:
        is_synthetic: Whether the demo runs on SYNTHETIC data (shows banner).

    Returns:
        A configured FastAPI instance serving HTML pages.
    """
    app = FastAPI(
        title="Control Tower Views",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.state.is_synthetic = is_synthetic

    @app.get("/", response_class=HTMLResponse)
    async def board_page(request: Request) -> HTMLResponse:
        """Control Tower Board page."""
        from views.pages.board import render_board

        body = render_board(is_synthetic=is_synthetic)
        return render_page("Board", body, is_synthetic=is_synthetic, active_nav="/")

    @app.get("/gate", response_class=HTMLResponse)
    async def gate_page(request: Request) -> HTMLResponse:
        """Human Gate queue page."""
        from views.pages.gate import render_gate

        body = render_gate(is_synthetic=is_synthetic)
        return render_page("Human Gate", body, is_synthetic=is_synthetic, active_nav="/gate")

    @app.get("/workload", response_class=HTMLResponse)
    async def workload_page(request: Request) -> HTMLResponse:
        """Workload report page."""
        from views.pages.workload import render_workload

        body = render_workload(is_synthetic=is_synthetic)
        return render_page("Workload", body, is_synthetic=is_synthetic, active_nav="/workload")

    @app.get("/passport", response_class=HTMLResponse)
    async def passport_page(request: Request) -> HTMLResponse:
        """Passport viewer page."""
        from views.pages.passport import render_passport

        body = render_passport(is_synthetic=is_synthetic)
        return render_page("Passport", body, is_synthetic=is_synthetic, active_nav="/passport")

    @app.get("/memory", response_class=HTMLResponse)
    async def memory_page(request: Request) -> HTMLResponse:
        """Memory inspector page."""
        from views.pages.memory import render_memory

        body = render_memory(is_synthetic=is_synthetic)
        return render_page("Memory", body, is_synthetic=is_synthetic, active_nav="/memory")

    @app.get("/simulation", response_class=HTMLResponse)
    async def simulation_page(request: Request) -> HTMLResponse:
        """Simulation viewer page."""
        from views.pages.simulation import render_simulation

        body = render_simulation(is_synthetic=is_synthetic)
        return render_page("Simulation", body, is_synthetic=is_synthetic, active_nav="/simulation")

    @app.get("/autonomy", response_class=HTMLResponse)
    async def autonomy_page(request: Request) -> HTMLResponse:
        """Autonomy console page."""
        from views.pages.autonomy import render_autonomy

        body = render_autonomy(is_synthetic=is_synthetic)
        return render_page("Autonomy", body, is_synthetic=is_synthetic, active_nav="/autonomy")

    @app.get("/capabilities", response_class=HTMLResponse)
    async def capabilities_page(request: Request) -> HTMLResponse:
        """Capability registry page."""
        from views.pages.capability import render_capabilities

        body = render_capabilities(is_synthetic=is_synthetic)
        return render_page(
            "Capabilities", body, is_synthetic=is_synthetic, active_nav="/capabilities"
        )

    @app.get("/capabilities/{cap_id}", response_class=HTMLResponse)
    async def capability_page(request: Request, cap_id: str) -> HTMLResponse:
        """Individual capability page."""
        from views.pages.capability import render_capability_detail

        body = render_capability_detail(cap_id, is_synthetic=is_synthetic)
        return render_page(
            f"Capability {cap_id}", body, is_synthetic=is_synthetic, active_nav="/capabilities"
        )

    @app.get("/cases/{case_id}", response_class=HTMLResponse)
    async def case_page(request: Request, case_id: str) -> HTMLResponse:
        """Case timeline and evidence page."""
        from views.pages.case import render_case

        body = render_case(case_id, is_synthetic=is_synthetic)
        return render_page(f"Case {case_id}", body, is_synthetic=is_synthetic, active_nav="/")

    @app.get("/api-docs", response_class=HTMLResponse)
    async def api_docs_page(request: Request) -> HTMLResponse:
        """Runtime route catalogue with OpenAPI annotations."""
        from fastapi.routing import APIRoute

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
            "API Documentation", body, is_synthetic=is_synthetic, active_nav="/api-docs"
        )

    return app
