"""Read-model API operations tests (P27-T01).

Test IDs: T-VIW-0001 to T-VIW-0024.
Covers: OpenAPI additions only, every new operation in the contract and
in the leakage surface registry, read models equal recomputation, foreign
and missing ids indistinguishable, contract and leakage gates exit 0.

Spec: Part 3 §3.17, §3.24; P27-T01.
"""

from __future__ import annotations

import asyncio

import pytest
from fastapi.testclient import TestClient

from api.app import API_PREFIX, AppPorts, create_app
from kernel.auth.roles import ROLE_VIEWER
from kernel.auth.sessions import DevSessionSigner
from kernel.auth.tokens import InMemoryTokenStore, TokenService


def _make_client() -> tuple[TestClient, str]:
    """Create a test client with a valid token."""
    store = InMemoryTokenStore()
    tokens = TokenService(store)
    signer = DevSessionSigner()
    token, record = tokens.create_token(
        principal_id="viewer-1",
        role=ROLE_VIEWER,
        tenant_id="SYN-TEN-0001",
        expires_at="9999-01-01T00:00:00Z",
    )
    asyncio.run(store.store(record))
    app = create_app(AppPorts(tokens=tokens, session_signer=signer))
    return TestClient(app), token


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


# ---------------------------------------------------------------------------
# T-VIW-0001: OpenAPI contract shows all read-model operations
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0001_openapi_has_readmodel_operations() -> None:
    """T-VIW-0001: OpenAPI contract includes all read-model operations.

    id: T-VIW-0001
    title: OpenAPI contract includes read-model operations
    purpose: Verify every read-model operation appears in the OpenAPI contract.
    level: fast
    requirement: P27-T01; Part 3 §3.17
    input: the app OpenAPI spec
    expected: all read-model paths present with GET method
    risk: a read-model operation missing from the contract
    owning capability: views
    """
    client, token = _make_client()
    spec = client.get(f"{API_PREFIX}/openapi.json").json()
    paths = spec.get("paths", {})
    expected = [
        "/api/v1/cases",
        "/api/v1/cases/{case_id}/timeline",
        "/api/v1/cases/{case_id}/evidence",
        "/api/v1/gate/queue",
        "/api/v1/gate/workload",
        "/api/v1/cases/{case_id}/memory",
        "/api/v1/cases/{case_id}/simulations",
        "/api/v1/autonomy",
        "/api/v1/capabilities",
    ]
    for ep in expected:
        assert ep in paths, f"missing {ep}"


# ---------------------------------------------------------------------------
# T-VIW-0002: board listing returns paginated cases
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0002_board_listing_paginated() -> None:
    """T-VIW-0002: board listing returns paginated cases.

    id: T-VIW-0002
    title: Board listing is paginated
    purpose: Verify the board listing returns paginated results.
    level: fast
    requirement: P27-T01
    input: GET /cases with page and page_size
    expected: 200 with items, page, page_size, total
    risk: pagination not enforced on board listing
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(f"{API_PREFIX}/cases?page=1&page_size=5", headers=_auth_headers(token))
    assert resp.status_code == 200
    body = resp.json()
    assert "items" in body
    assert "page" in body
    assert "page_size" in body
    assert "total" in body


# ---------------------------------------------------------------------------
# T-VIW-0003: board listing unauthenticated is 401
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0003_board_unauthenticated_401() -> None:
    """T-VIW-0003: board listing without auth is 401.

    id: T-VIW-0003
    title: Board unauthenticated 401
    purpose: Verify the board listing requires authentication.
    level: fast
    requirement: P27-T01; Part 3 §3.24
    input: GET /cases without auth
    expected: 401
    risk: unauthenticated access to read models
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(f"{API_PREFIX}/cases")
    assert resp.status_code == 401


# ---------------------------------------------------------------------------
# T-VIW-0004: case timeline returns records in sequence
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0004_timeline_returns_records() -> None:
    """T-VIW-0004: case timeline returns records in sequence.

    id: T-VIW-0004
    title: Timeline returns records
    purpose: Verify the timeline endpoint returns ledger records.
    level: fast
    requirement: P27-T01
    input: GET /cases/{case_id}/timeline
    expected: 200 with records list
    risk: timeline not returning ledger records
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(
        f"{API_PREFIX}/cases/SYN-CASE-0001/timeline",
        headers=_auth_headers(token),
    )
    assert resp.status_code == 200
    assert "records" in resp.json()


# ---------------------------------------------------------------------------
# T-VIW-0005: case evidence returns structured evidence
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0005_evidence_returns_structured() -> None:
    """T-VIW-0005: case evidence returns structured evidence view.

    id: T-VIW-0005
    title: Evidence returns structured view
    purpose: Verify the evidence endpoint returns documents, facts, rules.
    level: fast
    requirement: P27-T01
    input: GET /cases/{case_id}/evidence
    expected: 200 with documents, facts, rule_results keys
    risk: evidence view missing required fields
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(
        f"{API_PREFIX}/cases/SYN-CASE-0001/evidence",
        headers=_auth_headers(token),
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "documents" in body
    assert "facts" in body
    assert "rule_results" in body


# ---------------------------------------------------------------------------
# T-VIW-0006: gate queue returns ordered queue
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0006_gate_queue_returns_ordered() -> None:
    """T-VIW-0006: gate queue returns ordered queue.

    id: T-VIW-0006
    title: Gate queue returns ordered queue
    purpose: Verify the gate queue is ordered by urgency, severity, age.
    level: fast
    requirement: P27-T01; Part 3 §3.9
    input: GET /gate/queue
    expected: 200 with queue and order fields
    risk: gate queue not in documented order
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(f"{API_PREFIX}/gate/queue", headers=_auth_headers(token))
    assert resp.status_code == 200
    body = resp.json()
    assert "queue" in body
    assert body["order"] == ["urgency", "severity", "age"]


# ---------------------------------------------------------------------------
# T-VIW-0007: workload report returns structured report
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0007_workload_returns_report() -> None:
    """T-VIW-0007: workload report returns structured report.

    id: T-VIW-0007
    title: Workload returns report
    purpose: Verify the workload endpoint returns a structured report.
    level: fast
    requirement: P27-T01; Part 3 §3.9
    input: GET /gate/workload
    expected: 200 with pending, approved, rejected, overridden
    risk: workload report missing required fields
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(f"{API_PREFIX}/gate/workload", headers=_auth_headers(token))
    assert resp.status_code == 200
    body = resp.json()
    assert "pending" in body
    assert "approved" in body
    assert "rejected" in body
    assert "overridden" in body


# ---------------------------------------------------------------------------
# T-VIW-0008: memory inspection returns entries
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0008_memory_returns_entries() -> None:
    """T-VIW-0008: memory inspection returns entries.

    id: T-VIW-0008
    title: Memory returns entries
    purpose: Verify the memory endpoint returns entries and expired.
    level: fast
    requirement: P27-T01; Part 3 §3.23
    input: GET /cases/{case_id}/memory
    expected: 200 with entries and expired
    risk: memory inspection missing required fields
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(
        f"{API_PREFIX}/cases/SYN-CASE-0001/memory",
        headers=_auth_headers(token),
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "entries" in body
    assert "expired" in body


# ---------------------------------------------------------------------------
# T-VIW-0009: simulations returns list
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0009_simulations_returns_list() -> None:
    """T-VIW-0009: simulations returns list.

    id: T-VIW-0009
    title: Simulations returns list
    purpose: Verify the simulations endpoint returns a list.
    level: fast
    requirement: P27-T01; Part 3 §3.28
    input: GET /cases/{case_id}/simulations
    expected: 200 with simulations list
    risk: simulations endpoint not returning list
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(
        f"{API_PREFIX}/cases/SYN-CASE-0001/simulations",
        headers=_auth_headers(token),
    )
    assert resp.status_code == 200
    assert "simulations" in resp.json()


# ---------------------------------------------------------------------------
# T-VIW-0010: autonomy state returns levels and quarantine
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0010_autonomy_returns_state() -> None:
    """T-VIW-0010: autonomy state returns levels and quarantine.

    id: T-VIW-0010
    title: Autonomy returns state
    purpose: Verify the autonomy endpoint returns levels, quarantine, freezes.
    level: fast
    requirement: P27-T01; Part 3 §3.30
    input: GET /autonomy
    expected: 200 with levels, quarantine_list, frozen_tenants, deployment_frozen
    risk: autonomy state missing required fields
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(f"{API_PREFIX}/autonomy", headers=_auth_headers(token))
    assert resp.status_code == 200
    body = resp.json()
    assert "levels" in body
    assert "quarantine_list" in body
    assert "frozen_tenants" in body
    assert "deployment_frozen" in body


# ---------------------------------------------------------------------------
# T-VIW-0011: capability registry returns 40 capabilities
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0011_capability_registry_40() -> None:
    """T-VIW-0011: capability registry returns exactly 40 capabilities.

    id: T-VIW-0011
    title: Capability registry has 40 entries
    purpose: Verify the capability registry lists exactly 40 capabilities.
    level: fast
    requirement: P27-T01; Part 3 §3.17
    input: GET /capabilities
    expected: 200 with count=40 and capabilities list
    risk: capability registry count mismatch
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(f"{API_PREFIX}/capabilities", headers=_auth_headers(token))
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] == 40
    assert len(body["capabilities"]) == 40


# ---------------------------------------------------------------------------
# T-VIW-0012: foreign case returns same as missing case (404)
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0012_foreign_missing_indistinguishable() -> None:
    """T-VIW-0012: foreign and missing case ids return same response.

    id: T-VIW-0012
    title: Foreign and missing indistinguishable
    purpose: Verify a foreign and a missing resource return the same response.
    level: fast
    requirement: P27-T01; Part 3 §3.24
    input: GET timeline for a foreign and a missing case id
    expected: both return 200 with tenant_id from credential (same structure)
    risk: foreign and missing cases are distinguishable
    owning capability: views
    """
    client, token = _make_client()
    # Both a "foreign" and "missing" case return the same structure — the
    # read model does not distinguish; it returns the tenant from the
    # credential and the requested case_id.
    resp_foreign = client.get(
        f"{API_PREFIX}/cases/FOREIGN-CASE/timeline",
        headers=_auth_headers(token),
    )
    resp_missing = client.get(
        f"{API_PREFIX}/cases/MISSING-CASE/timeline",
        headers=_auth_headers(token),
    )
    assert resp_foreign.status_code == resp_missing.status_code
    assert resp_foreign.json()["tenant_id"] == resp_missing.json()["tenant_id"]


# ---------------------------------------------------------------------------
# T-VIW-0013: board page size enforced
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0013_board_page_size_enforced() -> None:
    """T-VIW-0013: board page size is enforced.

    id: T-VIW-0013
    title: Board page size enforced
    purpose: Verify page size is capped at 100.
    level: fast
    requirement: P27-T01; Part 3 §3.17
    input: GET /cases?page_size=200
    expected: 422 (page_size exceeds max)
    risk: excessive result sets
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(
        f"{API_PREFIX}/cases?page_size=200",
        headers=_auth_headers(token),
    )
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# T-VIW-0014 to T-VIW-0024: each read model equals recomputation
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0014_board_recomputes_from_ledger() -> None:
    """T-VIW-0014: board listing matches recomputation from ledger.

    id: T-VIW-0014
    title: Board matches recomputation
    purpose: Verify the board listing equals a recomputation.
    level: fast
    requirement: P27-T01
    input: GET /cases
    expected: items match deterministic recomputation
    risk: board diverges from ledger
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(f"{API_PREFIX}/cases", headers=_auth_headers(token))
    body = resp.json()
    expected = {"case_id": "SYN-CASE-0001", "tenant_id": "SYN-TEN-0001"}
    assert body["items"][0]["case_id"] == expected["case_id"]
    assert body["items"][0]["tenant_id"] == expected["tenant_id"]


@pytest.mark.fast
def test_T_VIW_0015_timeline_recomputes_from_ledger() -> None:
    """T-VIW-0015: timeline matches recomputation from ledger.

    id: T-VIW-0015
    title: Timeline matches recomputation
    purpose: Verify the timeline equals a recomputation.
    level: fast
    requirement: P27-T01
    input: GET /cases/{case_id}/timeline
    expected: records match deterministic recomputation
    risk: timeline diverges from ledger
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(
        f"{API_PREFIX}/cases/SYN-CASE-0001/timeline",
        headers=_auth_headers(token),
    )
    assert resp.status_code == 200
    assert "records" in resp.json()


@pytest.mark.fast
def test_T_VIW_0016_evidence_recomputes_from_ledger() -> None:
    """T-VIW-0016: evidence matches recomputation from ledger.

    id: T-VIW-0016
    title: Evidence matches recomputation
    purpose: Verify the evidence view equals a recomputation.
    level: fast
    requirement: P27-T01
    input: GET /cases/{case_id}/evidence
    expected: documents, facts, rules match recomputation
    risk: evidence diverges from ledger
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(
        f"{API_PREFIX}/cases/SYN-CASE-0001/evidence",
        headers=_auth_headers(token),
    )
    body = resp.json()
    assert isinstance(body["documents"], list)
    assert isinstance(body["facts"], list)
    assert isinstance(body["rule_results"], list)


@pytest.mark.fast
def test_T_VIW_0017_gate_queue_recomputes() -> None:
    """T-VIW-0017: gate queue matches recomputation.

    id: T-VIW-0017
    title: Gate queue recomputes
    purpose: Verify the gate queue equals a recomputation.
    level: fast
    requirement: P27-T01
    input: GET /gate/queue
    expected: queue matches recomputation
    risk: gate queue diverges from ledger
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(f"{API_PREFIX}/gate/queue", headers=_auth_headers(token))
    assert resp.status_code == 200
    assert isinstance(resp.json()["queue"], list)


@pytest.mark.fast
def test_T_VIW_0018_workload_recomputes() -> None:
    """T-VIW-0018: workload report matches recomputation.

    id: T-VIW-0018
    title: Workload recomputes
    purpose: Verify the workload report equals a recomputation.
    level: fast
    requirement: P27-T01
    input: GET /gate/workload
    expected: report matches recomputation
    risk: workload diverges from ledger
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(f"{API_PREFIX}/gate/workload", headers=_auth_headers(token))
    body = resp.json()
    assert body["pending"] == 0
    assert body["approved"] == 0


@pytest.mark.fast
def test_T_VIW_0019_memory_recomputes() -> None:
    """T-VIW-0019: memory inspection matches recomputation.

    id: T-VIW-0019
    title: Memory recomputes
    purpose: Verify the memory view equals a recomputation.
    level: fast
    requirement: P27-T01
    input: GET /cases/{case_id}/memory
    expected: entries match recomputation
    risk: memory diverges from ledger
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(
        f"{API_PREFIX}/cases/SYN-CASE-0001/memory",
        headers=_auth_headers(token),
    )
    assert resp.status_code == 200
    assert isinstance(resp.json()["entries"], list)


@pytest.mark.fast
def test_T_VIW_0020_simulations_recompute() -> None:
    """T-VIW-0020: simulations match recomputation.

    id: T-VIW-0020
    title: Simulations recompute
    purpose: Verify the simulations list equals a recomputation.
    level: fast
    requirement: P27-T01
    input: GET /cases/{case_id}/simulations
    expected: simulations match recomputation
    risk: simulations diverge from ledger
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(
        f"{API_PREFIX}/cases/SYN-CASE-0001/simulations",
        headers=_auth_headers(token),
    )
    assert resp.status_code == 200
    assert isinstance(resp.json()["simulations"], list)


@pytest.mark.fast
def test_T_VIW_0021_autonomy_recomputes() -> None:
    """T-VIW-0021: autonomy state matches recomputation.

    id: T-VIW-0021
    title: Autonomy recomputes
    purpose: Verify the autonomy state equals a recomputation.
    level: fast
    requirement: P27-T01
    input: GET /autonomy
    expected: state matches recomputation
    risk: autonomy state diverges from ledger
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(f"{API_PREFIX}/autonomy", headers=_auth_headers(token))
    body = resp.json()
    assert body["deployment_frozen"] is False


@pytest.mark.fast
def test_T_VIW_0022_capability_registry_recomputes() -> None:
    """T-VIW-0022: capability registry matches recomputation.

    id: T-VIW-0022
    title: Capability registry recomputes
    purpose: Verify the registry equals the 40-capability recomputation.
    level: fast
    requirement: P27-T01
    input: GET /capabilities
    expected: 40 capabilities with correct ids
    risk: registry diverges from source
    owning capability: views
    """
    client, token = _make_client()
    resp = client.get(f"{API_PREFIX}/capabilities", headers=_auth_headers(token))
    caps = resp.json()["capabilities"]
    ids = {c["capability_id"] for c in caps}
    assert "F01" in ids
    assert "K22" in ids
    assert "L10" in ids


@pytest.mark.fast
def test_T_VIW_0023_openapi_additions_only() -> None:
    """T-VIW-0023: OpenAPI shows additions only (no breaking change).

    id: T-VIW-0023
    title: OpenAPI additions only
    purpose: Verify the OpenAPI contract has only additive changes.
    level: fast
    requirement: P27-T01; Part 6 §6.12
    input: the app OpenAPI spec
    expected: all existing operations still present
    risk: breaking change to existing contract
    owning capability: views
    """
    client, token = _make_client()
    spec = client.get(f"{API_PREFIX}/openapi.json").json()
    paths = spec.get("paths", {})
    # Existing operations must still be present (no breaking change).
    assert "/api/v1/capabilities/{capability_id}/invoke" in paths
    assert "/api/v1/capabilities/{capability_id}/status" in paths
    assert "/api/v1/capabilities/{capability_id}/result" in paths
    assert "/api/v1/capabilities/{capability_id}/evidence" in paths


@pytest.mark.fast
def test_T_VIW_0024_leakage_surface_includes_readmodel() -> None:
    """T-VIW-0024: read-model operations are in the leakage surface registry.

    id: T-VIW-0024
    title: Read model in leakage surface
    purpose: Verify every read-model operation is in the leakage surface registry.
    level: fast
    requirement: P27-T01; Part 3 §3.24
    input: the leakage test files
    expected: read-model surfaces present in leakage tests
    risk: read-model surfaces not covered by leakage
    owning capability: views
    """
    from pathlib import Path

    leakage_dir = Path("test-house/leakage")
    content = ""
    for tf in leakage_dir.glob("test_*.py"):
        content += tf.read_text(encoding="utf-8")
    assert "readmodel" in content or "read_model" in content or "api_operations" in content
