"""SYNTHETIC operator token issuance and use (SYNTHETIC-TOKEN-ISSUE).

Test IDs: T-API-0086 to T-API-0090.
Covers: issuance of an opaque SYNTHETIC operator credential, its use on an
existing operator-protected route, server-side tenant and role derivation
from the credential, and rejection of a tampered or missing credential.

Spec: Part 3 §3.15, §3.24; api/authentication.py; kernel/auth/tokens.py.
"""

from __future__ import annotations

import asyncio

import pytest
from fastapi.testclient import TestClient

from api.app import API_PREFIX, AppPorts, create_app
from api.authentication import (
    SYNTHETIC_OPERATOR_PRINCIPAL,
    SYNTHETIC_OPERATOR_TENANT,
    issue_synthetic_operator_token,
)
from kernel.auth.roles import ROLE_OPERATOR, derive_tenant_from_credential
from kernel.auth.tokens import InMemoryTokenStore, TokenError, TokenService, hash_token


def _synthetic_ports() -> tuple[AppPorts, TokenService, InMemoryTokenStore]:
    """Return ports with a token service and its in-memory store."""
    store = InMemoryTokenStore()
    tokens = TokenService(store)
    return AppPorts(tokens=tokens), tokens, store


# ---------------------------------------------------------------------------
# T-API-0086 — issuance returns an opaque operator credential
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0086_issue_synthetic_operator_token() -> None:
    """T-API-0086: issuance returns an opaque operator credential.

    id: T-API-0086
    title: SYNTHETIC operator token issuance
    purpose: Verify that issuance returns an opaque credential bound to the
        operator role with a stored hash record and a future expiry.
    level: fast
    requirement: Part 3 §3.15, §3.24; SYNTHETIC-TOKEN-ISSUE
    input: application ports with a token service
    expected: a high-entropy opaque credential whose stored record carries
        the SYNTHETIC tenant and the operator role
    risk: credential issuance without a server-side record
    capability: api-foundation
    """
    ports, tokens, store = _synthetic_ports()
    with pytest.raises(TokenError, match="token service required"):
        asyncio.run(issue_synthetic_operator_token(AppPorts()))
    token = asyncio.run(issue_synthetic_operator_token(ports))
    assert len(token) == 64
    assert token != hash_token(token)
    record = asyncio.run(store.get(hash_token(token)))
    assert record is not None
    assert record.token_hash == hash_token(token)
    assert record.tenant_id == SYNTHETIC_OPERATOR_TENANT
    assert record.role == ROLE_OPERATOR
    assert record.principal_id == SYNTHETIC_OPERATOR_PRINCIPAL
    assert record.revoked is False
    principal = asyncio.run(tokens.verify_token(token))
    assert principal.role == ROLE_OPERATOR
    assert principal.tenant_id == SYNTHETIC_OPERATOR_TENANT


# ---------------------------------------------------------------------------
# T-API-0087 — issued credential works on an operator-protected route
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0087_issued_token_used_on_operator_route() -> None:
    """T-API-0087: the issued credential works on an operator-protected route.

    id: T-API-0087
    title: issued SYNTHETIC token used on a protected route
    purpose: Verify that a request carrying the issued credential succeeds
        on the existing case-creation route that requires the operator role.
    level: fast
    requirement: Part 3 §3.24; SYNTHETIC-TOKEN-ISSUE
    input: Authorization: Bearer <issued token> on POST /api/v1/cases
    expected: status 200 with the SYNTHETIC tenant from the credential
    risk: issued credential rejected by the routes it was issued for
    capability: api-foundation
    """
    ports, _tokens, _store = _synthetic_ports()
    token = asyncio.run(issue_synthetic_operator_token(ports))
    app = create_app(ports, production=True)
    with TestClient(app) as client:
        response = client.post(
            f"{API_PREFIX}/cases",
            json={"idempotency_key": "syn-token-issue-1"},
            headers={"Authorization": f"Bearer {token}"},
        )
    assert response.status_code == 200
    assert response.json()["tenant_id"] == SYNTHETIC_OPERATOR_TENANT


# ---------------------------------------------------------------------------
# T-API-0088 — tenant and role come from the credential server-side
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0088_identity_from_credential_server_side() -> None:
    """T-API-0088: tenant and role come from the credential server-side.

    id: T-API-0088
    title: identity derived server-side from the credential
    purpose: Verify that a forged tenant in the body and in a request header
        cannot change the tenant or role derived from the credential.
    level: fast
    requirement: Part 3 §3.24; SYNTHETIC-TOKEN-ISSUE
    input: issued credential with a forged tenant_id body field and a
        forged X-Tenant-ID header
    expected: the derived tenant stays the SYNTHETIC tenant bound to the
        credential and the derived role stays operator
    risk: identity taken from a request field or header
    capability: api-foundation
    """
    ports, _tokens, _store = _synthetic_ports()
    token = asyncio.run(issue_synthetic_operator_token(ports))
    principal = asyncio.run(_tokens.verify_token(token))
    assert (
        derive_tenant_from_credential(
            principal, body_tenant="SYN-TEN-9999", header_tenant="SYN-TEN-8888"
        )
        == SYNTHETIC_OPERATOR_TENANT
    )
    app = create_app(ports, production=True)
    with TestClient(app) as client:
        response = client.post(
            f"{API_PREFIX}/cases",
            json={"tenant_id": "SYN-TEN-9999", "idempotency_key": "syn-token-issue-2"},
            headers={
                "Authorization": f"Bearer {token}",
                "X-Tenant-ID": "SYN-TEN-8888",
            },
        )
    assert response.status_code == 200
    assert response.json()["tenant_id"] == SYNTHETIC_OPERATOR_TENANT


# ---------------------------------------------------------------------------
# T-API-0089 — a tampered credential is rejected
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0089_tampered_token_rejected() -> None:
    """T-API-0089: a tampered credential is rejected.

    id: T-API-0089
    title: tampered SYNTHETIC token rejected
    purpose: Verify that a modified credential string fails authentication
        with a 401 problem response.
    level: fast
    requirement: Part 3 §3.15, §3.24; SYNTHETIC-TOKEN-ISSUE
    input: Authorization: Bearer <issued token with a modified tail>
    expected: status 401 with AUTH_REQUIRED detail
    risk: acceptance of a forged credential
    capability: api-foundation
    """
    ports, _tokens, _store = _synthetic_ports()
    token = asyncio.run(issue_synthetic_operator_token(ports))
    tail = "0000" if not token.endswith("0000") else "1111"
    tampered = token[:-4] + tail
    app = create_app(ports, production=True)
    with TestClient(app) as client:
        response = client.post(
            f"{API_PREFIX}/cases",
            json={"idempotency_key": "syn-token-issue-3"},
            headers={"Authorization": f"Bearer {tampered}"},
        )
    assert response.status_code == 401
    assert response.json()["detail"] == "AUTH_REQUIRED"


# ---------------------------------------------------------------------------
# T-API-0090 — a missing credential is rejected
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0090_missing_token_rejected() -> None:
    """T-API-0090: a missing credential is rejected.

    id: T-API-0090
    title: missing SYNTHETIC token rejected
    purpose: Verify that a request without an Authorization header fails
        authentication with a 401 problem response.
    level: fast
    requirement: Part 3 §3.15, §3.24; SYNTHETIC-TOKEN-ISSUE
    input: POST /api/v1/cases without an Authorization header
    expected: status 401 with AUTH_REQUIRED detail
    risk: unauthenticated access to an operator route
    capability: api-foundation
    """
    ports, _tokens, _store = _synthetic_ports()
    app = create_app(ports, production=True)
    with TestClient(app) as client:
        response = client.post(f"{API_PREFIX}/cases", json={"idempotency_key": "syn-token-issue-4"})
    assert response.status_code == 401
    assert response.json()["detail"] == "AUTH_REQUIRED"
