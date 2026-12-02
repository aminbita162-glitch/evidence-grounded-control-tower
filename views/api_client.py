"""API client port for views (P27-T02).

Views import ``api/`` only — this module provides the client through which
every state change goes.  The architecture test enforces that views never
import kernel, capabilities, or other internal modules.

Spec: Part 3 §3.17; P27-T02.
"""

from __future__ import annotations

from typing import Any

from api.app import API_PREFIX

__all__ = [
    "ApiClient",
]


class ApiClient:
    """A port through which views call the API contract.

    Views use this client to read and change state.  Every call goes
    through the authenticated API contract — views never touch the
    ledger or repositories directly.
    """

    def __init__(
        self,
        base_url: str = "",
        token: str | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        """Initialize the client."""
        self._base_url = base_url.rstrip("/")
        self._token: str | None = token
        self._headers = headers or {}

    @property
    def prefix(self) -> str:
        """Return the API prefix."""
        return API_PREFIX

    def _url(self, path: str) -> str:
        """Build a full URL for *path*."""
        if path.startswith("/"):
            return f"{self._base_url}{self.prefix}{path}"
        return f"{self._base_url}{self.prefix}/{path}"

    def _auth_headers(self) -> dict[str, str]:
        """Return auth headers."""
        h = dict(self._headers)
        if self._token:
            h["Authorization"] = f"Bearer {self._token}"
        return h

    def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """GET *path* and return the JSON response."""
        import httpx

        resp = httpx.get(self._url(path), params=params, headers=self._auth_headers())
        resp.raise_for_status()
        result: dict[str, Any] = dict(resp.json())
        return result

    def post(self, path: str, json_body: dict[str, Any] | None = None) -> dict[str, Any]:
        """POST to *path* and return the JSON response."""
        import httpx

        resp = httpx.post(self._url(path), json=json_body, headers=self._auth_headers())
        resp.raise_for_status()
        result: dict[str, Any] = dict(resp.json())
        return result
