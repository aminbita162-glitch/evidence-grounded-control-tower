"""Real-time evidence streaming over Server-Sent Events (P38-T01).

Streams the SYNTHETIC evidence chain of a case as ``text/event-stream``
events.  Every event carries one :class:`~kernel.ledger.records.LedgerRecord`
of evidence — hash-chained over ``prev_hash``/``record_hash`` — together with
a Merkle inclusion proof that ties the record to the case root.  A resume
cursor (``cursor`` query parameter, the sequence number of the last record
already consumed) lets a disconnected client continue from record
``cursor + 1`` instead of replaying the chain.

Tenant scoping follows Part 3 §3.24: a foreign and a missing case produce
the same 404 problem-details response, and the case existence check is
performed against the principal's tenant.  An out-of-range cursor is
rejected with 400 before any event is written.  All data is SYNTHETIC and
generated deterministically from ``(tenant_id, case_id)`` — no storage, no
network, no wall-clock time in the record content.

Spec: Part 3 §3.17, §3.24; P38-T01.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Query, Request
from fastapi import Path as PathParam
from fastapi.responses import JSONResponse, StreamingResponse

from api.app import API_PREFIX
from api.authentication import tenant_principal
from api.openapi_docs import PROBLEM_SCHEMA, STREAM_SSE_EXAMPLE
from kernel.auth.roles import Principal
from kernel.ledger.proofs import InclusionProof, create_inclusion_proof
from kernel.ledger.records import (
    ZERO_HASH,
    Actor,
    LedgerRecord,
    compute_payload_hash,
    compute_record_hash,
)
from kernel.ledger.tree import MerkleTree

__all__ = [
    "EVIDENCE_EVENT",
    "STREAM_CASE_RECORDS",
    "build_evidence_records",
    "build_evidence_tree",
    "case_tenant",
    "parse_cursor",
    "render_events",
    "register_stream_routes",
]

#: SSE event name carrying one evidence record.
EVIDENCE_EVENT = "evidence"

#: Number of evidence records in a SYNTHETIC case stream.
STREAM_CASE_RECORDS = 8


def case_tenant(case_id: str) -> str | None:
    """Return the tenant that owns the SYNTHETIC *case_id*, or None.

    The SYNTHETIC catalogue maps ``SYN-CASE-NNNN`` to tenant
    ``SYN-TEN-NNNN``.  Any other identifier is not a case (None).
    """
    if not case_id.startswith("SYN-CASE-"):
        return None
    suffix = case_id[len("SYN-CASE-") :]
    if not suffix.isdigit() or len(suffix) != 4:
        return None
    return f"SYN-TEN-{suffix}"


def build_evidence_records(case_id: str, count: int = STREAM_CASE_RECORDS) -> list[LedgerRecord]:
    """Build the hash-chained SYNTHETIC evidence records for *case_id*.

    Records are chained with the ``ctc/record/v1`` hash: the chain starts
    at ``ZERO_HASH`` and every later record continues from the previous
    ``record_hash``.
    """
    records: list[LedgerRecord] = []
    prev_hash = ZERO_HASH
    tenant_id = case_tenant(case_id)
    if tenant_id is None:
        return records
    for seq in range(1, count + 1):
        stage = ("intake", "class", "value", "rules", "decision")[(seq - 1) % 5]
        payload = {
            "case_id": case_id,
            "seq": seq,
            "kind": "evidence",
            "synthetic": True,
            "stage": stage,
            "fact": f"SYN-FACT-{seq:04d}",
            "recorded_at": f"2026-01-01T00:{seq:02d}:00Z",
        }
        record_id = f"SYN-REC-{seq:04d}"
        payload_ref = f"synthetic://{case_id}/{seq:04d}"
        payload_hash = compute_payload_hash(payload)
        record_without_hash = {
            "seq": seq,
            "record_id": record_id,
            "tenant_id": tenant_id,
            "case_id": case_id,
            "stage": stage,
            "actor_kind": "SYSTEM",
            "actor_id": "SYN-SYSTEM-001",
            "type": "evidence",
            "payload_hash": payload_hash,
            "salt_id": None,
            "payload_ref": payload_ref,
            "prev_hash": prev_hash,
            "alg": "sha256",
            "schema_version": 1,
        }
        record_hash = compute_record_hash(record_without_hash, prev_hash)
        records.append(
            LedgerRecord(
                seq=seq,
                record_id=record_id,
                tenant_id=tenant_id,
                case_id=case_id,
                stage=stage,
                actor=Actor(kind="SYSTEM", id="SYN-SYSTEM-001"),
                record_type="evidence",
                payload_hash=payload_hash,
                salt_id=None,
                payload_ref=payload_ref,
                prev_hash=prev_hash,
                record_hash=record_hash,
            )
        )
        prev_hash = record_hash
    return records


def build_evidence_tree(records: list[LedgerRecord]) -> MerkleTree:
    """Build the Merkle tree over the record hashes of *records*."""
    return MerkleTree([r.record_hash for r in records])


def _proof_dict(proof: InclusionProof) -> dict[str, object]:
    """Serialize an inclusion proof to a JSON-safe dict."""
    return {
        "leaf": proof.leaf,
        "path": [[sibling, is_left] for sibling, is_left in proof.path],
        "root": proof.root,
        "index": proof.index,
        "tree_size": proof.tree_size,
    }


def parse_cursor(cursor: int, chain_length: int) -> int | None:
    """Validate the resume *cursor* against the chain length.

    Returns the earliest sequence to stream, or None when the cursor is out of
    range (negative, or beyond the last record's sequence number).
    """
    if cursor < 0 or cursor > chain_length:
        return None
    return cursor + 1


def render_events(
    records: list[LedgerRecord],
    tree: MerkleTree,
    first_seq: int,
) -> Iterator[str]:
    """Yield the SSE text for *records* from *first_seq* onwards.

    Each event is ``event: evidence`` with a JSON record plus inclusion
    proof, followed by a terminal ``event: done`` carrying the Merkle root
    and the resume cursor for the next connection.
    """
    remaining = [r for r in records if r.seq >= first_seq]
    for record in remaining:
        proof = create_inclusion_proof(tree, [r.record_hash for r in records], record.seq - 1)
        body = {
            "record": record.to_dict(),
            "proof": _proof_dict(proof),
        }
        yield f"event: {EVIDENCE_EVENT}\ndata: {json.dumps(body, sort_keys=True)}\n\n"
    last_seq = records[-1].seq if records else 0
    done = {
        "case_id": records[0].case_id if records else None,
        "merkle_root": tree.root,
        "count": len(remaining),
        "cursor": last_seq,
    }
    yield f"event: done\ndata: {json.dumps(done, sort_keys=True)}\n\n"


def _problem(status: int, title: str, detail: str) -> JSONResponse:
    """Return an RFC 9457 problem-details response."""
    return JSONResponse(
        status_code=status,
        content={
            "type": "about:blank",
            "title": title,
            "status": status,
            "detail": detail,
        },
        media_type="application/problem+json",
    )


def register_stream_routes(app: FastAPI) -> None:
    """Register the evidence streaming routes on *app*."""
    router = APIRouter(prefix=API_PREFIX)

    @router.get(
        "/cases/{case_id}/evidence/stream",
        summary="Case evidence stream",
        operation_id="stream_case_evidence",
        response_model=None,
        responses={
            200: {
                "description": "SSE stream of hash-chained evidence with Merkle proofs",
                "content": {
                    "text/event-stream": {"example": STREAM_SSE_EXAMPLE},
                },
            },
            400: {
                "description": "Cursor out of range",
                "content": {
                    "application/problem+json": {
                        "schema": PROBLEM_SCHEMA,
                        "example": {
                            "type": "about:blank",
                            "title": "Invalid Cursor",
                            "status": 400,
                            "detail": "cursor is beyond the chain",
                        },
                    }
                },
            },
            404: {
                "description": "Case not found for this tenant",
                "content": {
                    "application/problem+json": {
                        "schema": PROBLEM_SCHEMA,
                        "example": {
                            "type": "about:blank",
                            "title": "Resource Not Found",
                            "status": 404,
                            "detail": "Resource not found",
                        },
                    }
                },
            },
        },
    )
    async def stream_case_evidence(
        principal: Annotated[Principal, Depends(tenant_principal)],
        case_id: Annotated[str, PathParam(min_length=1, max_length=128)],
        request: Request,
        cursor: Annotated[int, Query(ge=0, description="Last sequence consumed")] = 0,
    ) -> StreamingResponse | JSONResponse:
        """Stream case evidence as SSE with resume cursor (SYNTHETIC data)."""
        tenant = principal.tenant_id or ""
        owner = case_tenant(case_id)
        if owner is None or owner != tenant:
            # Foreign and missing cases answer identically (§3.24).
            return _problem(404, "Resource Not Found", "Resource not found")
        records = build_evidence_records(case_id)
        first_seq = parse_cursor(cursor, len(records))
        if first_seq is None:
            return _problem(400, "Invalid Cursor", "cursor is beyond the chain")
        tree = build_evidence_tree(records)
        return StreamingResponse(
            render_events(records, tree, first_seq),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    app.include_router(router)
