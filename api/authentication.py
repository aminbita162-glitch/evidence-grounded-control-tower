"""Verify credentials and enforce permissions on tenant routes."""

from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from api.app import AppPorts
from api.openapi_docs import BEARER_ROLES_DESCRIPTION
from kernel.auth.roles import ROLE_OPERATOR, Principal, RoleError, enforce_role_boundary
from kernel.auth.sessions import COOKIE_NAME, SessionError, verify_session_cookie
from kernel.auth.tokens import TokenError

#: The HTTPBearer security scheme of the OpenAPI contract documents the
#: expected roles (operator, reviewer, auditor, system); it changes no
#: authentication or authorization behaviour.
_bearer = HTTPBearer(auto_error=False, description=BEARER_ROLES_DESCRIPTION)

#: SYNTHETIC identity bound to credentials issued for Swagger testing.
SYNTHETIC_OPERATOR_PRINCIPAL = "SYN-OPERATOR-001"
#: SYNTHETIC tenant bound to credentials issued for Swagger testing.
SYNTHETIC_OPERATOR_TENANT = "SYN-TEN-0001"
#: Lifetime (hours) of a SYNTHETIC operator credential.
SYNTHETIC_OPERATOR_TOKEN_TTL_HOURS = 24


async def issue_synthetic_operator_token(
    ports: AppPorts, *, ttl_hours: int = SYNTHETIC_OPERATOR_TOKEN_TTL_HOURS
) -> str:
    """Issue an opaque SYNTHETIC credential bound to the operator role.

    The credential is a high-entropy opaque string; the store keeps its
    SHA-256 hash with the tenant and role. Tenant and role are derived
    server-side from the stored record when the credential is presented;
    no request field, header or path parameter supplies identity.

    Args:
        ports: the application ports with a configured token service.
        ttl_hours: credential lifetime in hours.

    Returns:
        The cleartext credential for ``Authorization: Bearer <token>``.

    Raises:
        TokenError: if no token service is configured.
    """
    if ports.tokens is None:
        raise TokenError("token service required")
    expires = (
        (datetime.now(UTC) + timedelta(hours=ttl_hours))
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z")
    )
    token, record = ports.tokens.create_token(
        principal_id=SYNTHETIC_OPERATOR_PRINCIPAL,
        role=ROLE_OPERATOR,
        tenant_id=SYNTHETIC_OPERATOR_TENANT,
        expires_at=expires,
    )
    await ports.tokens.store.store(record)
    return token


async def tenant_principal(
    request: Request,
    bearer: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> Principal:
    """Derive the tenant and role from a verified credential."""
    ports: AppPorts = request.app.state.ports
    now = datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
    session = request.cookies.get(COOKIE_NAME)
    try:
        if bearer is not None and ports.tokens is not None:
            principal = await ports.tokens.verify_token(bearer.credentials, current_time=now)
        elif "authorization" not in request.headers and session and ports.session_signer:
            principal = verify_session_cookie(
                session, signer=ports.session_signer, current_time=now
            )
        else:
            raise TokenError("credential required")
    except TokenError, SessionError, RoleError:
        raise HTTPException(
            status_code=401, detail="AUTH_REQUIRED", headers={"WWW-Authenticate": "Bearer"}
        ) from None
    try:
        enforce_role_boundary(principal, request.url.path, is_tenant_scoped=True)
    except RoleError:
        raise HTTPException(status_code=403, detail="ROLE_DENIED") from None
    return principal


TenantPrincipal = Annotated[Principal, Depends(tenant_principal)]


def operator_principal(principal: TenantPrincipal) -> Principal:
    """Require permission to run an operator command."""
    if not principal.can_operate():
        raise HTTPException(status_code=403, detail="ROLE_DENIED")
    return principal


def reviewer_principal(principal: TenantPrincipal) -> Principal:
    """Require the reviewer role for approval."""
    if not principal.can_approve():
        raise HTTPException(status_code=403, detail="ROLE_DENIED")
    return principal
