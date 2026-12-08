"""Documentation-only data for the generated OpenAPI contract (P39-T03).

This module holds static documentation material that the FastAPI generators
read when they build the OpenAPI document served at ``/api/v1/openapi.json``
and rendered by Swagger UI and ReDoc:

* realistic, non-empty, domain-appropriate response examples for the
  documented response models and operations;
* the documented 409, 429 and 503 error responses (RFC 9457
  problem-details schema plus a concrete example);
* the bearer-role description of the HTTPBearer security scheme;
* the application description with the end-to-end workflow example.

It contains no runtime behaviour. Every example is SYNTHETIC demonstration
data; the SYNTHETIC safety label is preserved where a response carries one.

Spec: Part 3 §3.17; P39-T03.
"""

from __future__ import annotations

from typing import Any

__all__ = [
    "CAPABILITY_RESPONSE_EXAMPLE",
    "STREAM_SSE_EXAMPLE",
    "STATUS_RESPONSE_EXAMPLE",
    "RESULT_RESPONSE_EXAMPLE",
    "EVIDENCE_RESPONSE_EXAMPLE",
    "CASE_RESPONSE_EXAMPLE",
    "APPROVAL_RESPONSE_EXAMPLE",
    "HEALTH_RESPONSE_EXAMPLE",
    "READINESS_RESPONSE_EXAMPLE",
    "BUILD_INFO_RESPONSE_EXAMPLE",
    "PAGE_CASE_EXAMPLE",
    "EVALUATION_CREATED_EXAMPLE",
    "EVALUATION_FETCHED_EXAMPLE",
    "STREAM_DONE_EXAMPLE",
    "PROBLEM_SCHEMA",
    "ERROR_EXAMPLES",
    "error_responses",
    "BEARER_ROLES_DESCRIPTION",
    "INFO_DESCRIPTION",
]

# ---------------------------------------------------------------------------
# Response-model examples (SYNTHETIC demonstration data)
# ---------------------------------------------------------------------------

CAPABILITY_RESPONSE_EXAMPLE: dict[str, Any] = {
    "capability_id": "K14",
    "case_id": "SYN-CASE-0001",
    "status": "COMPLETED",
    "label": "SYNTHETIC",
}

STATUS_RESPONSE_EXAMPLE: dict[str, Any] = {
    "capability_id": "K14",
    "case_id": "SYN-CASE-0001",
    "state": "EXTRACTED",
    "updated": "2026-01-15T10:30:00Z",
}

RESULT_RESPONSE_EXAMPLE: dict[str, Any] = {
    "capability_id": "K05",
    "case_id": "SYN-CASE-0001",
    "decision": "HOLD",
    "reason_codes": ["VAL-003", "VAL-011"],
    "label": "SYNTHETIC",
    "report": {
        "declared_value": "24800.00",
        "reference_range": ["21000.00", "24000.00"],
        "currency": "AED",
        "basis": "SRC-SYNTHETIC-K05",
    },
}

EVIDENCE_RESPONSE_EXAMPLE: dict[str, Any] = {
    "capability_id": "K01",
    "case_id": "SYN-CASE-0001",
    "records": [
        {
            "fact_id": "SYN-FACT-0001",
            "key": "shipment.consignee_name",
            "value": "SYN-COMPANY-0007",
            "status": "VERIFIED",
            "label": "SYNTHETIC",
            "source_fact_ids": ["SYN-FACT-0001"],
        }
    ],
    "bundle_hash": "b1c2d3e4f5a697886970615243f4e5d6c7b8a990a1b2c3d4e5f6a7b8c9d0e1f2",
}

CASE_RESPONSE_EXAMPLE: dict[str, Any] = {
    "case_id": "SYN-CASE-0001",
    "tenant_id": "SYN-TEN-0001",
    "state": "CREATED",
    "label": "SYNTHETIC",
}

APPROVAL_RESPONSE_EXAMPLE: dict[str, Any] = {
    "outcome": "APPROVE",
    "case_id": "SYN-CASE-0001",
    "reviewer_id": "SYN-REVIEWER-0001",
    "conflict": False,
}

HEALTH_RESPONSE_EXAMPLE: dict[str, Any] = {"status": "ok"}

READINESS_RESPONSE_EXAMPLE: dict[str, Any] = {
    "ready": True,
    "checks": {
        "storage": "ok",
        "policy_engine": "ok",
        "ledger_signer": "ok",
    },
}


def _build_info_example() -> dict[str, Any]:
    """Return the build-info example; the version is read from package metadata."""
    from api.app import package_version

    return {
        "version": package_version(),
        "config_hash": "9f8e7d6c5b4a39281706f5e4d3c2b1a09f8e7d6c5b4a39281706f5e4d3c2b1a",
        "label": "SYNTHETIC",
    }


BUILD_INFO_RESPONSE_EXAMPLE: dict[str, Any] = _build_info_example()

PAGE_CASE_EXAMPLE: dict[str, Any] = {
    "items": [
        {
            "case_id": "SYN-CASE-0001",
            "tenant_id": "SYN-TEN-0001",
            "status": "DECIDED",
            "decision": "ALLOW",
            "quarantined": False,
            "holds": [],
            "escalations": [],
            "open_gate_items": 0,
            "risk_indicator": {"severity": "LOW", "counts": {}},
            "label": "SYNTHETIC",
            "updated": "2026-01-15T10:30:00Z",
        }
    ],
    "page": 1,
    "page_size": 20,
    "total": 1,
    "tenant_id": "SYN-TEN-0001",
}

EVALUATION_CREATED_EXAMPLE: dict[str, Any] = {
    "evaluation_id": "1f2e3d4c5b6a79887766554433221100ffeeddccbbaa99887766554433221100",
    "status": "ALLOW",
}

EVALUATION_FETCHED_EXAMPLE: dict[str, Any] = {
    "evaluation_id": "1f2e3d4c5b6a79887766554433221100ffeeddccbbaa99887766554433221100",
    "status": "ALLOW",
    "report": {"decision": "ALLOW", "reasons": ["K01-0003"]},
    "evidence": {
        "output_hash": "8a9b0c1d2e3f44556677889900a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f809",
        "evaluation_time": "2026-01-15T10:30:00Z",
    },
}

STREAM_DONE_EXAMPLE: dict[str, Any] = {
    "event": "done",
    "data": {
        "case_id": "SYN-CASE-0001",
        "merkle_root": "0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f809a1b2c3d4e5f6a7b8c9d0e1f2a3",
        "count": 8,
        "cursor": 8,
    },
}

STREAM_SSE_EXAMPLE: dict[str, Any] = {
    "event": "evidence",
    "data": {
        "record": {
            "seq": 1,
            "record_id": "SYN-REC-0001",
            "tenant_id": "SYN-TEN-0001",
            "case_id": "SYN-CASE-0001",
            "stage": "intake",
            "record_hash": ("3c4d5e6f708192a3b4c5d6e7f809a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8"),
            "prev_hash": ("0000000000000000000000000000000000000000000000000000000000000000"),
        },
        "proof": {
            "leaf": "3c4d5e6f708192a3b4c5d6e7f809a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8",
            "path": [["1a2b3c4d5e6f708192a3b4c5d6e7f809a1b2c3d4e5f6a7b8c9d0e1f2a3b", False]],
            "root": "0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f809a1b2c3d4e5f6a7b8c9d0e1f2a3",
            "index": 0,
            "tree_size": 8,
        },
    },
}

# ---------------------------------------------------------------------------
# Documented error responses (RFC 9457 problem details)
# ---------------------------------------------------------------------------

PROBLEM_SCHEMA: dict[str, object] = {
    "type": "object",
    "description": "RFC 9457 problem-details error response.",
    "properties": {
        "type": {
            "type": "string",
            "description": "A URI reference that identifies the problem type.",
        },
        "title": {
            "type": "string",
            "description": "A short, human-readable summary of the problem type.",
        },
        "status": {"type": "integer", "description": "The HTTP status code."},
        "detail": {
            "type": "string",
            "description": "A human-readable explanation of this occurrence.",
        },
    },
    "required": ["title", "status", "detail"],
}

ERROR_EXAMPLES: dict[int, dict[str, object]] = {
    409: {
        "type": "urn:ctc:problem:idempotency-conflict",
        "title": "Conflict",
        "status": 409,
        "detail": "IDEMPOTENCY_CONFLICT",
    },
    429: {
        "type": "urn:ctc:problem:rate-limit",
        "title": "Too Many Requests",
        "status": 429,
        "detail": "RATE_LIMITED",
    },
    503: {
        "type": "urn:ctc:problem:service-unavailable",
        "title": "Service Unavailable",
        "status": 503,
        "detail": "SERVICE_UNAVAILABLE",
    },
}

_ERROR_DESCRIPTIONS: dict[int, str] = {
    409: "The idempotency key was reused with a different request body.",
    429: "The caller exceeded the request-rate or per-case budget limit.",
    503: "The service is temporarily unavailable (readiness failed or frozen).",
}


def error_responses(*codes: int) -> dict[int | str, dict[str, Any]]:
    """Return the OpenAPI ``responses`` fragment for the given status codes.

    Each entry documents the RFC 9457 problem-details schema and carries a
    concrete SYNTHETIC example. Documentation only; no runtime behaviour.
    """
    fragment: dict[int | str, dict[str, Any]] = {}
    for code in codes:
        fragment[str(code)] = {
            "description": _ERROR_DESCRIPTIONS[code],
            "content": {
                "application/problem+json": {
                    "schema": PROBLEM_SCHEMA,
                    "example": ERROR_EXAMPLES[code],
                }
            },
        }
    return fragment


# ---------------------------------------------------------------------------
# Security-scheme and application documentation
# ---------------------------------------------------------------------------

BEARER_ROLES_DESCRIPTION: str = (
    "Opaque bearer credential of a tenant-bound principal. The verified "
    "credential carries the tenant and the role; both are derived server-side "
    "and never from a request field, header or path parameter. Expected "
    "roles: operator — may invoke capabilities and create evaluations; "
    "reviewer — may declare document relations and view screening match "
    "details; auditor — read-only access to status, result and evidence "
    "endpoints; system — platform-level credentials restricted to deployment "
    "and health routes. Requests without a valid credential receive 401, and "
    "requests whose role cannot access an operation receive 403."
)

INFO_DESCRIPTION: str = (
    "Advisory pre-checks for customs and transit cases. Every Decision cites "
    "the facts it used, is recorded in a hash-chained evidence ledger, and can "
    "be verified offline. All data served by this API is SYNTHETIC "
    "demonstration data; the SYNTHETIC safety label is preserved on every "
    "recorded artifact.\n\n"
    "End-to-end workflow example: (1) an operator creates a case and ingests "
    "its documents; (2) the intake capabilities extract facts with provenance "
    "and labels; (3) the operator requests an evaluation of a capability — "
    "for example K01 dual-use screening — on the recorded facts with an "
    "idempotency key; (4) the API returns an evaluation id and a status "
    "(ALLOW, ABSTAIN, HOLD, ESCALATE) with reason codes; (5) a reviewer "
    "inspects the screening match details, approves or rejects the proposal "
    "at the Human Gate; (6) every step is streamed and verifiable through "
    "the evidence endpoints and the signed case Passport."
)
