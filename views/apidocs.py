"""Runtime route catalogue view (P38-T05).

Renders the API documentation page from plain route data: one row per
runtime route with its method, path, operation id and OpenAPI summary,
plus the link to the interactive OpenAPI documentation of the API app.
The view imports no kernel module and no api module — it renders the
plain-data route list handed to it.

Spec: Part 3 §3.17; P38-T05.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from views.components import advisory_footer, escape

__all__ = [
    "render_api_catalogue",
]

#: Link to the interactive OpenAPI documentation of the API app.
INTERACTIVE_DOCS_URL = "/api/v1/docs"


def _field(route: Mapping[str, object], key: str) -> str:
    """Return a route payload field as a display string."""
    value = route.get(key)
    return value if isinstance(value, str) else ""


def render_api_catalogue(routes: Sequence[Mapping[str, object]]) -> str:
    """Render the runtime route catalogue page body.

    Args:
        routes: Route mappings with string ``method``, ``path``,
            ``operation_id`` and ``summary`` values, in route order.

    Returns:
        The HTML body of the catalogue page.
    """
    rows: list[str] = []
    for route in routes:
        rows.append(
            "<tr>"
            f"<td>{escape(_field(route, 'method'))}</td>"
            f"<td>{escape(_field(route, 'path'))}</td>"
            f"<td>{escape(_field(route, 'operation_id'))}</td>"
            f"<td>{escape(_field(route, 'summary'))}</td>"
            "</tr>"
        )
    return (
        "<h1>API Documentation</h1>"
        "<p>Every runtime route of this application, with its OpenAPI 3 "
        f'annotation. Interactive documentation: <a href="{escape(INTERACTIVE_DOCS_URL)}">'
        "OpenAPI docs</a>.</p>"
        '<table class="api-catalogue">'
        "<thead><tr><th>Method</th><th>Path</th><th>Operation</th>"
        "<th>Summary</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody>"
        "</table>"
        f"{advisory_footer()}"
    )
