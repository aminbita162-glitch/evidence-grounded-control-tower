"""Navigation generated from the capability registry (P27-T02).

Spec: Part 3 §3.17; P27-T02.
"""

from __future__ import annotations

from views.components import escape

__all__ = [
    "NAV_ITEMS",
    "render_navigation",
    "render_breadcrumb",
]


#: Fixed navigation items (the views are built in T03-T08).
NAV_ITEMS: list[tuple[str, str]] = [
    ("/", "Board"),
    ("/gate", "Human Gate"),
    ("/workload", "Workload"),
    ("/passport", "Passport"),
    ("/memory", "Memory"),
    ("/simulation", "Simulation"),
    ("/autonomy", "Autonomy"),
    ("/capabilities", "Capabilities"),
    ("/api-docs", "API Docs"),
]


def render_navigation(active: str = "") -> str:
    """Render the navigation bar.

    *active* is the path of the currently active page.
    """
    items: list[str] = []
    for path, label in NAV_ITEMS:
        cls = "nav-item active" if path == active else "nav-item"
        items.append(f'<li class="{escape(cls)}"><a href="{escape(path)}">{escape(label)}</a></li>')
    return f'<nav class="main-nav" role="navigation"><ul>{"".join(items)}</ul></nav>'


def render_breadcrumb(segments: list[tuple[str, str]]) -> str:
    """Render a breadcrumb trail."""
    parts: list[str] = []
    for path, label in segments:
        parts.append(
            f'<li class="breadcrumb-item"><a href="{escape(path)}">{escape(label)}</a></li>'
        )
    return f'<ol class="breadcrumb" aria-label="Breadcrumb">{"".join(parts)}</ol>'
