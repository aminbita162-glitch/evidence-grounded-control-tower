"""Views package — server-rendered Control Tower views (P27-T02).

Views import ``api/`` only.  Every state change goes through the API client
port.  The architecture test enforces this boundary.

Spec: Part 3 §3.17; P27-T02.
"""

from __future__ import annotations

from views.app import create_view_app

__all__ = [
    "create_view_app",
]
