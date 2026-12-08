"""Tests for the real-time evidence streaming API (P38-T01).

Test IDs: T-API-0074 to T-API-0081.
Covers: a valid stream is hash-chained with verifying Merkle proofs; a
reconnect with a resume cursor continues the chain; an invalid cursor is
rejected; a foreign case is rejected with the same 404 as a missing one;
the stream is deterministic and carries the SYNTHETIC marker.

Spec: Part 3 §3.17, §3.24; P38-T01.
"""

from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import cast

import pytest
from fastapi.testclient import TestClient

from api.app import API_PREFIX, AppPorts, create_app
from api.stream import register_stream_routes
from kernel.auth.roles import ROLE_OPERATOR
from kernel.auth.tokens import InMemoryTokenStore, TokenService
from kernel.ledger.proofs import verify_inclusion
from kernel.ledger.records import ZERO_HASH, compute_record_hash
from kernel.ledger.tree import MerkleTree

_REPO_ROOT = Path(__file__).resolve().parents[2]

STREAM_URL = f"{API_PREFIX}/cases/SYN-CASE-0001/evidence/stream"


def _client(tenant_id: str = "SYN-TEN-0001") -> TestClient:
    """Return a client with an opaque credential scoped to *tenant_id*."""
    store = InMemoryTokenStore()
    tokens = TokenService(store)
    expires = (datetime.now(UTC) + timedelta(hours=1)).isoformat(timespec="seconds")
    token, record = tokens.create_token(
        principal_id="SYN-OPERATOR-001",
        role=ROLE_OPERATOR,
        tenant_id=tenant_id,
        expires_at=expires.replace("+00:00", "Z"),
    )
    asyncio.run(store.store(record))
    app = create_app(AppPorts(tokens=tokens), production=True)
    register_stream_routes(app)
    return TestClient(app, headers={"Authorization": f"Bearer {token}"})


def _sub(body: dict[str, object], key: str) -> dict[str, object]:
    """Return the nested dict at *key* of *body*."""
    value = body[key]
    assert isinstance(value, dict)
    return cast("dict[str, object]", value)


def _int(body: dict[str, object], key: str) -> int:
    """Return the integer at *key* of *body*."""
    value = body[key]
    assert isinstance(value, int)
    return value


def _str(body: dict[str, object], key: str) -> str:
    """Return the string at *key* of *body*."""
    value = body[key]
    assert isinstance(value, str)
    return value


def _events(text: str) -> list[tuple[str, dict[str, object]]]:
    """Parse an SSE body into (event, data) pairs."""
    events: list[tuple[str, dict[str, object]]] = []
    for block in text.strip().split("\n\n"):
        lines = block.split("\n")
        if not lines or not lines[0].startswith("event: "):
            pytest.fail(f"malformed SSE block: {block!r}")
        name = lines[0][len("event: ") :]
        events.append((name, cast("dict[str, object]", json.loads(lines[1][len("data: ") :]))))
    return events


def _evidence_bodies(text: str) -> list[dict[str, object]]:
    """Return the evidence event bodies from an SSE body."""
    return [body for name, body in _events(text) if name == "evidence"]


def _records(text: str) -> list[dict[str, object]]:
    """Return the record dicts of the evidence events in *text*."""
    return [_sub(body, "record") for body in _evidence_bodies(text)]


# ---------------------------------------------------------------------------
# T-API-0074 — valid stream is hash-chained evidence
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0061_stream_is_hash_chained() -> None:
    """T-API-0074: stream is hash-chained evidence.

    id: T-API-0074
    title: stream is hash-chained evidence
    purpose: Verify that the stream returns gap-free hash-chained evidence records
    level: fast
    requirement: P38-T01, Part 3 §3.17
    input: a GET request to the evidence stream of a SYNTHETIC case
    expected: 200 with text/event-stream and eight chained evidence records
    risk: a broken chain makes the streamed evidence unverifiable
    capability: api-foundation
    """
    client = _client()
    resp = client.get(STREAM_URL)
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/event-stream")
    records = _records(resp.text)
    assert len(records) == 8
    prev_hash = ZERO_HASH
    for seq, record in enumerate(records, start=1):
        assert _int(record, "seq") == seq
        assert _str(record, "prev_hash") == prev_hash
        without_hash = {k: v for k, v in record.items() if k != "record_hash"}
        assert _str(record, "record_hash") == compute_record_hash(without_hash, prev_hash)
        prev_hash = _str(record, "record_hash")


# ---------------------------------------------------------------------------
# T-API-0075 — every record carries a verifying Merkle inclusion proof
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0062_stream_proofs_verify() -> None:
    """T-API-0075: stream proofs verify.

    id: T-API-0075
    title: stream proofs verify against the Merkle root
    purpose: Verify each streamed record carries an inclusion proof binding it to the case root
    level: fast
    requirement: P38-T01, Part 3 §3.17
    input: the evidence events of a valid stream
    expected: every inclusion proof verifies against the root in the done event
    risk: a forged proof lets an attacker inject evidence into a case
    capability: api-foundation
    """
    client = _client()
    events = _events(client.get(STREAM_URL).text)
    done = next(body for name, body in events if name == "done")
    root = _str(done, "merkle_root")
    assert _int(done, "count") == 8
    assert _int(done, "cursor") == 8
    hashes = [
        _str(_sub(body, "record"), "record_hash") for name, body in events if name == "evidence"
    ]
    assert MerkleTree(hashes).root == root
    for name, body in events:
        if name != "evidence":
            continue
        proof = _sub(body, "proof")
        assert _str(proof, "root") == root
        path_value = proof["path"]
        assert isinstance(path_value, list)
        path: list[tuple[str, bool]] = []
        for step in path_value:
            assert isinstance(step, list)
            sibling, is_left = step
            assert isinstance(sibling, str)
            assert isinstance(is_left, bool)
            path.append((sibling, is_left))
        assert verify_inclusion(
            _str(_sub(body, "record"), "record_hash"),
            _int(proof, "index"),
            _int(proof, "tree_size"),
            path,
            root,
        )


# ---------------------------------------------------------------------------
# T-API-0076 — reconnect with a resume cursor continues the chain
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0063_stream_resume_cursor() -> None:
    """T-API-0076: stream resume cursor.

    id: T-API-0076
    title: stream resumes from the cursor
    purpose: Verify that a reconnect with a cursor streams the remainder of the chain
    level: fast
    requirement: P38-T01, Part 3 §3.17
    input: a GET request with cursor 5 after consuming five records
    expected: records 6 to 8 only, with the same Merkle root as the full stream
    risk: a reconnect replays or drops evidence
    capability: api-foundation
    """
    client = _client()
    full = _records(client.get(STREAM_URL).text)
    resumed = _records(client.get(f"{STREAM_URL}?cursor=5").text)
    assert [_int(r, "seq") for r in resumed] == [6, 7, 8]
    assert [_str(r, "record_hash") for r in resumed] == [_str(r, "record_hash") for r in full[5:]]
    full_roots = [
        _str(_sub(b, "proof"), "root") for b in _evidence_bodies(client.get(STREAM_URL).text)
    ]
    resumed_roots = [
        _str(_sub(b, "proof"), "root")
        for b in _evidence_bodies(client.get(f"{STREAM_URL}?cursor=5").text)
    ]
    assert resumed_roots == full_roots[5:]


# ---------------------------------------------------------------------------
# T-API-0077 — cursor at the chain end yields the done event
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0064_stream_cursor_at_end() -> None:
    """T-API-0077: stream cursor at end.

    id: T-API-0077
    title: stream cursor at end yields the done event
    purpose: Verify that a cursor equal to the chain length is accepted
    level: fast
    requirement: P38-T01, Part 3 §3.17
    input: a GET request with cursor 8
    expected: 200 with no evidence records and the terminal done event
    risk: a caught-up client is rejected on reconnect
    capability: api-foundation
    """
    client = _client()
    resp = client.get(f"{STREAM_URL}?cursor=8")
    assert resp.status_code == 200
    assert _evidence_bodies(resp.text) == []
    done = next(body for name, body in _events(resp.text) if name == "done")
    assert _int(done, "count") == 0
    assert _int(done, "cursor") == 8


# ---------------------------------------------------------------------------
# T-API-0078 — cursor beyond the chain is rejected
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0065_stream_invalid_cursor_rejected() -> None:
    """T-API-0078: stream invalid cursor rejected.

    id: T-API-0078
    title: stream rejects a cursor beyond the chain
    purpose: Verify that an out-of-range cursor fails closed before any event is written
    level: fast
    requirement: P38-T01, Part 3 §3.17
    input: a GET request with cursor 99
    expected: 400 problem-details response and no stream
    risk: an accepted bogus cursor corrupts resume bookkeeping
    capability: api-foundation
    """
    client = _client()
    resp = client.get(f"{STREAM_URL}?cursor=99")
    assert resp.status_code == 400
    assert "problem+json" in resp.headers["content-type"]
    assert resp.json()["title"] == "Invalid Cursor"


# ---------------------------------------------------------------------------
# T-API-0079 — negative cursor is rejected
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0066_stream_negative_cursor_rejected() -> None:
    """T-API-0079: stream negative cursor rejected.

    id: T-API-0079
    title: stream rejects a negative cursor
    purpose: Verify that a negative cursor fails validation
    level: fast
    requirement: P38-T01, Part 3 §3.17
    input: a GET request with cursor -1
    expected: 422 validation error and no stream
    risk: a negative cursor re-enters the chain from an undefined position
    capability: api-foundation
    """
    client = _client()
    resp = client.get(f"{STREAM_URL}?cursor=-1")
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# T-API-0080 — cross-tenant request is rejected
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0067_stream_cross_tenant_rejected() -> None:
    """T-API-0080: stream cross-tenant rejected.

    id: T-API-0080
    title: stream rejects a foreign case with 404
    purpose: Verify that a tenant cannot stream another tenant's case evidence
    level: fast
    requirement: P38-T01, Part 3 §3.24
    input: a GET request for case SYN-CASE-0001 with credentials of SYN-TEN-0002
    expected: 404 problem-details response identical to the missing-case response
    risk: cross-tenant evidence disclosure
    capability: api-foundation
    """
    foreign = _client(tenant_id="SYN-TEN-0002")
    resp = foreign.get(STREAM_URL)
    assert resp.status_code == 404
    assert "problem+json" in resp.headers["content-type"]
    missing = foreign.get(f"{API_PREFIX}/cases/SYN-CASE-9999/evidence/stream")
    assert missing.status_code == 404
    assert missing.json() == resp.json()


# ---------------------------------------------------------------------------
# T-API-0081 — stream is deterministic and SYNTHETIC
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_API_0068_stream_deterministic() -> None:
    """T-API-0081: stream deterministic.

    id: T-API-0081
    title: stream content is deterministic and marked SYNTHETIC
    purpose: Verify the stream bytes are reproducible and carry the SYNTHETIC marker
    level: fast
    requirement: P38-T01
    input: two GET requests to the same case stream
    expected: byte-identical bodies with the synthetic payload reference
    risk: non-deterministic streams cannot be replayed or audited
    capability: api-foundation
    """
    client = _client()
    first = client.get(STREAM_URL)
    second = client.get(STREAM_URL)
    assert first.text == second.text
    payload_ref = _str(_records(first.text)[0], "payload_ref")
    assert payload_ref.startswith("synthetic://")
