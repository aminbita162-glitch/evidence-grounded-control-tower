"""SYNTHETIC operator token issuance route (SYNTHETIC-TOKEN-ENDPOINT).

``POST /api/v1/auth/issue-synthetic-token`` issues an opaque SYNTHETIC
operator credential on the running server so the deployed Swagger can
obtain a credential stored in the server token store. No request body,
query, path or header field supplies identity: the credential is bound
only to the fixed SYNTHETIC operator principal and tenant defined in
``api/authentication.py``. The route carries no authentication of its
own; it is always available on this SYNTHETIC deployment.

Spec: Part 3 §3.15, §3.24; api/authentication.py; SYNTHETIC-TOKEN-ENDPOINT.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Request, status

from api.app import API_PREFIX
from api.authentication import issue_synthetic_operator_token
from kernel.auth.tokens import TokenError

__all__ = [
    "router",
]


def _example_documented() -> dict[int | str, dict[str, Any]]:
    """Return an OpenAPI responses fragment with a SYNTHETIC example."""
    return {
        200: {
            "description": (
                "The issued SYNTHETIC operator credential (SYNTHETIC demonstration data)."
            ),
            "content": {"application/json": {"example": {"token": "a1b2" * 16}}},
        }
    }


router = APIRouter(prefix=API_PREFIX, tags=["auth"])


@router.post(
    "/auth/issue-synthetic-token",
    summary="Issue a SYNTHETIC operator credential",
    description=(
        "Issues an opaque SYNTHETIC operator credential bound to the fixed "
        "SYNTHETIC operator principal and tenant and stores its hash in the "
        "server token store. No request field supplies identity. The "
        "credential lets Swagger exercise the protected routes of this "
        "SYNTHETIC deployment."
    ),
    responses=_example_documented(),
    status_code=status.HTTP_200_OK,
)
async def issue_synthetic_token(request: Request) -> dict[str, str]:
    """Issue a SYNTHETIC operator credential for Swagger testing.

    Reads the application ports from ``request.app.state.ports`` and calls
    only ``issue_synthetic_operator_token``. When no token service is
    configured the route answers 500 with detail ``TOKEN_ISSUE_FAILED``.
    """
    ports = request.app.state.ports
    try:
        token = await issue_synthetic_operator_token(ports)
    except TokenError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="TOKEN_ISSUE_FAILED",
        ) from None
    return {"token": token}
