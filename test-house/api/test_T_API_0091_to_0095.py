"""SYNTHETIC operator token issuance endpoint (SYNTHETIC-TOKEN-ENDPOINT).

Test IDs: T-API-0091 to T-API-0095.
Covers: the POST route that issues an opaque SYNTHETIC operator credential
on the running server, verification of the issued credential on the same
ports with the operator role and the SYNTHETIC tenant, rejection of no
request-supplied identity in favour of the fixed SYNTHETIC binding, the
500 problem when no token service is configured, and use of the issued
credential on an existing operator-protected route.

Spec: Part 3 §3.15, §3.24; api/routes/auth.py; api/authentication.py.
"""

from __future__ import annotations

import asyncio

import pytest
from fastapi.testclient import TestClient

from api.app import API_PREFIX, AppPorts, create_app
from api.authentication import (
    SYNTHETIC_OPERATOR_PRINCIPAL,
    SYNTHETIC_OPERATOR_TENANT,
)
from kernel.auth.roles import ROLE_OPERATOR
from kernel.auth.tokens import InMemoryTokenStore, TokenService, hash_token


def _synthetic_ports() -> tuple[AppPorts, TokenService, InMemoryTokenStore]:
    """Return ports with a token service and its in-memory store."""
    store = InMemoryTokenStore()
    tokens = TokenService(store)
    return AppPorts(tokens=tokens), tokens, store


# ---------------------------------------------------------------------------
# T-API-0091 — the issuance route returns 200 with an opaque credential
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0091_issue_route_returns_opaque_token() -> None:
    """T-API-0091: the issuance route returns an opaque credential.

    id: T-API-0091
    title: issuance route returns an opaque SYNTHETIC credential
    purpose: Verify that POST /api/v1/auth/issue-synthetic-token answers
        200 with a non-empty high-entropy opaque token string.
    level: fast
    requirement: Part 3 §3.15, §3.24; SYNTHETIC-TOKEN-ENDPOINT
    input: POST /api/v1/auth/issue-synthetic-token with no request fields
    expected: status 200 with a JSON object whose token field is a
        non-empty opaque string that is not its own hash
    risk: the deployed Swagger cannot obtain a credential
    capability: api-foundation
    """
    ports, _tokens, _store = _synthetic_ports()
    app = create_app(ports, production=True)
    with TestClient(app) as client:
        response = client.post(f"{API_PREFIX}/auth/issue-synthetic-token")
    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, dict)
    token = payload.get("token")
    assert isinstance(token, str) and token
    assert len(token) == 64
    assert token != hash_token(token)


# ---------------------------------------------------------------------------
# T-API-0092 — the issued credential verifies with role and SYNTHETIC tenant
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0092_issued_token_verifies_operator_tenant() -> None:
    """T-API-0092: the issued credential verifies on the same ports.

    id: T-API-0092
    title: issued route credential verifies with operator role and tenant
    purpose: Verify that the credential the route issued verifies on the
        same token service with the fixed SYNTHETIC tenant and operator role.
    level: fast
    requirement: Part 3 §3.15, §3.24; SYNTHETIC-TOKEN-ENDPOINT
    input: the token returned by POST /api/v1/auth/issue-synthetic-token
    expected: verification yields role operator, tenant SYN-TEN-0001 and
        the SYNTHETIC operator principal
    risk: a credential stored without the fixed SYNTHETIC binding
    capability: api-foundation
    """
    ports, tokens, store = _synthetic_ports()
    app = create_app(ports, production=True)
    with TestClient(app) as client:
        response = client.post(f"{API_PREFIX}/auth/issue-synthetic-token")
    assert response.status_code == 200
    token = response.json()["token"]
    principal = asyncio.run(tokens.verify_token(token))
    assert principal.role == ROLE_OPERATOR
    assert principal.tenant_id == SYNTHETIC_OPERATOR_TENANT
    assert principal.principal_id == SYNTHETIC_OPERATOR_PRINCIPAL
    record = asyncio.run(store.get(hash_token(token)))
    assert record is not None
    assert record.tenant_id == SYNTHETIC_OPERATOR_TENANT
    assert record.role == ROLE_OPERATOR


# ---------------------------------------------------------------------------
# T-API-0093 — extra JSON fields are ignored by the issuance route
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0093_extra_json_fields_ignored() -> None:
    """T-API-0093: a JSON body cannot supply or change the identity.

    id: T-API-0093
    title: extra JSON fields on the issuance route are ignored
    purpose: Verify that the route accepts no request body: extra JSON
        fields change nothing about the issued credential.
    level: fast
    requirement: Part 3 §3.24; SYNTHETIC-TOKEN-ENDPOINT
    input: POST with a JSON body carrying forged tenant, role and principal
    expected: status 200 and a credential still bound to the SYNTHETIC
        tenant and operator role
    risk: identity taken from a request field
    capability: api-foundation
    """
    ports, tokens, _store = _synthetic_ports()
    app = create_app(ports, production=True)
    with TestClient(app) as client:
        response = client.post(
            f"{API_PREFIX}/auth/issue-synthetic-token",
            json={
                "tenant_id": "SYN-TEN-9999",
                "role": "auditor",
                "principal_id": "SYN-ATTACKER-001",
                "ttl_hours": 1,
            },
        )
    assert response.status_code == 200
    token = response.json()["token"]
    principal = asyncio.run(tokens.verify_token(token))
    assert principal.role == ROLE_OPERATOR
    assert principal.tenant_id == SYNTHETIC_OPERATOR_TENANT
    assert principal.principal_id == SYNTHETIC_OPERATOR_PRINCIPAL


# ---------------------------------------------------------------------------
# T-API-0094 — no token service answers 500 TOKEN_ISSUE_FAILED
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0094_no_token_service_is_a_500() -> None:
    """T-API-0094: issuance without a token service answers 500.

    id: T-API-0094
    title: unconfigured token service fails closed on issuance
    purpose: Verify that the route answers 500 with detail
        TOKEN_ISSUE_FAILED when no token service is configured.
    level: fast
    requirement: Part 3 §3.15; SYNTHETIC-TOKEN-ENDPOINT
    input: POST /api/v1/auth/issue-synthetic-token on ports without tokens
    expected: status 500 with detail TOKEN_ISSUE_FAILED
    risk: issuance succeeding without a server-side token store
    capability: api-foundation
    """
    app = create_app(AppPorts())
    with TestClient(app) as client:
        response = client.post(f"{API_PREFIX}/auth/issue-synthetic-token")
    assert response.status_code == 500
    assert response.json()["detail"] == "TOKEN_ISSUE_FAILED"


# ---------------------------------------------------------------------------
# T-API-0095 — the route-issued credential works on a protected route
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0095_route_token_used_on_operator_route() -> None:
    """T-API-0095: the route-issued credential works on a protected route.

    id: T-API-0095
    title: route-issued SYNTHETIC token used on a protected route
    purpose: Verify that the credential obtained from the issuance route
        authenticates on the existing case-creation route with the
        SYNTHETIC tenant.
    level: fast
    requirement: Part 3 §3.24; SYNTHETIC-TOKEN-ENDPOINT
    input: Authorization: Bearer <route-issued token> on POST /api/v1/cases
    expected: status 200 with tenant SYN-TEN-0001 derived server-side
    risk: a Swagger-obtained credential rejected by the protected routes
    capability: api-foundation
    """
    ports, _tokens, _store = _synthetic_ports()
    app = create_app(ports, production=True)
    with TestClient(app) as client:
        issued = client.post(f"{API_PREFIX}/auth/issue-synthetic-token")
        assert issued.status_code == 200
        token = issued.json()["token"]
        response = client.post(
            f"{API_PREFIX}/cases",
            json={"idempotency_key": "syn-token-endpoint-1"},
            headers={"Authorization": f"Bearer {token}"},
        )
    assert response.status_code == 200
    assert response.json()["tenant_id"] == SYNTHETIC_OPERATOR_TENANT
