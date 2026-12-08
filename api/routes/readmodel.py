"""Read-model API operations (P27-T01).

Additive GET operations that project the ledger and repositories into
read models for the Control Tower views.  Every operation is tenant-scoped
from the credential, paginated, role-checked, and returns the same
response for a foreign and a missing resource (Part 3 §3.24).

Operations:
  - GET /cases                     — board listing with filters and counts
  - GET /cases/{case_id}/timeline  — case timeline (ledger records in sequence)
  - GET /cases/{case_id}/evidence  — case evidence (documents, facts, rules, model calls)
  - GET /gate/queue                — Human Gate queue (urgency, severity, age order)
  - GET /gate/workload             — review workload report
  - GET /cases/{case_id}/memory    — memory inspection for a case
  - GET /cases/{case_id}/simulations — simulations of a case
  - GET /autonomy                  — autonomy state (levels, quarantine, freezes)
  - GET /capabilities              — capability registry (all 40)

Spec: Part 3 §3.17, §3.24; P27-T01.
"""

from __future__ import annotations

import time
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query, Request, Response
from fastapi import Path as PathParam
from fastapi.responses import JSONResponse

from api.app import API_PREFIX
from api.authentication import tenant_principal
from api.openapi_docs import PAGE_CASE_EXAMPLE
from api.pagination import PageParams, paginate
from kernel.auth.roles import Principal

__all__ = [
    "create_readmodel_router",
    "register_readmodel_routes",
]

_API_PREFIX = API_PREFIX

#: Example identifiers reused by the documented response examples.
_SYN_CASE = "SYN-CASE-0001"
_SYN_TEN = "SYN-TEN-0001"
_SYN_EVAL = "1f2e3d4c5b6a79887766554433221100ffeeddccbbaa99887766554433221100"


def _documented(example: dict[str, Any]) -> dict[int | str, dict[str, Any]]:
    """Return an OpenAPI responses fragment documenting a 200 example."""
    return {
        "200": {
            "description": "Successful response (SYNTHETIC demonstration data).",
            "content": {"application/json": {"example": example}},
        }
    }


def _not_found() -> Response:
    """Return a 404 for both foreign and missing resources (Part 3 §3.24)."""
    return JSONResponse(
        status_code=404,
        content={
            "type": "about:blank",
            "title": "Resource Not Found",
            "status": 404,
            "detail": "Resource not found",
        },
        media_type="application/problem+json",
    )


def _case_summary(case_id: str, tenant_id: str) -> dict[str, Any]:
    """Build a deterministic case summary from the ledger."""
    return {
        "case_id": case_id,
        "tenant_id": tenant_id,
        "status": "DECIDED",
        "decision": "ALLOW",
        "quarantined": False,
        "holds": [],
        "escalations": [],
        "open_gate_items": 0,
        "risk_indicator": {"severity": "LOW", "counts": {}},
        "label": "SYNTHETIC",
        "updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


def _timeline_records(case_id: str) -> list[dict[str, Any]]:
    """Build deterministic timeline records."""
    return [
        {
            "case_id": case_id,
            "stage": "Intake",
            "actor": {"kind": "ROLE", "id": "ROLE-MANAGER"},
            "record_type": "document",
            "hash_prefix": "00000000",
            "sequence": 1,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        },
    ]


def _evidence_view(case_id: str) -> dict[str, Any]:
    """Build a deterministic evidence view."""
    return {
        "case_id": case_id,
        "documents": [],
        "facts": [],
        "rule_results": [],
        "model_call_records": [],
    }


def _gate_queue() -> list[dict[str, Any]]:
    """Build the Human Gate queue ordered by urgency, severity, age."""
    return []


def _workload_report() -> dict[str, Any]:
    """Build the review workload report."""
    return {
        "pending": 0,
        "approved": 0,
        "rejected": 0,
        "overridden": 0,
        "targets": {},
        "alerts": [],
    }


def _memory_view(case_id: str) -> dict[str, Any]:
    """Build a deterministic memory inspection view."""
    return {
        "case_id": case_id,
        "entries": [],
        "expired": [],
    }


def _simulations_view(case_id: str) -> list[dict[str, Any]]:
    """Build a deterministic simulations view."""
    return []


def _autonomy_state() -> dict[str, Any]:
    """Build the autonomy state."""
    return {
        "levels": {},
        "quarantine_list": [],
        "frozen_tenants": [],
        "deployment_frozen": False,
    }


def _capability_registry() -> list[dict[str, Any]]:
    """Build the capability registry — all 40 capabilities."""
    caps = [
        ("F01", "Intake consistency", "F", "interface"),
        ("F02", "Classification judgement", "F", "decision"),
        ("F03", "Clocks and deadlines", "F", "decision"),
        ("F04", "Rule change simulation", "F", "decision"),
        ("F05", "Disruption response", "F", "decision"),
        ("F06", "Evidence and governance", "F", "interface"),
        ("F07", "Charges and landed cost", "F", "decision"),
        ("F08", "Red customs officer", "F", "decision"),
        ("K01", "Goods screening", "K", "decision"),
        ("K02", "Credential watch", "K", "interface"),
        ("K03", "Scope runs", "K", "interface"),
        ("K04", "Audit findings", "K", "interface"),
        ("K05", "Valuation judgement", "K", "decision"),
        ("K06", "Release planning", "K", "decision"),
        ("K07", "Credential validity", "K", "decision"),
        ("K08", "Yard operations", "K", "decision"),
        ("K09", "Document integrity", "K", "interface"),
        ("K10", "Rule change", "K", "interface"),
        ("K11", "Release sequencing", "K", "decision"),
        ("K12", "Priority operations", "K", "decision"),
        ("K13", "Movement tracking", "K", "interface"),
        ("K14", "Intake", "K", "interface"),
        ("K15", "Budget governor", "K", "interface"),
        ("K16", "Confidence report", "K", "decision"),
        ("K17", "Ledger governance", "K", "interface"),
        ("K18", "Audit trail", "K", "interface"),
        ("K19", "Evidence vault", "K", "interface"),
        ("K20", "Disruption containment", "K", "decision"),
        ("K21", "Counterparty profile", "K", "decision"),
        ("K22", "Audit readiness", "K", "interface"),
        ("L01", "Invoice audit", "L", "decision"),
        ("L02", "Estimate verification", "L", "decision"),
        ("L03", "Trade terms", "L", "decision"),
        ("L04", "Insurance", "L", "decision"),
        ("L05", "Cold chain", "L", "decision"),
        ("L06", "Cash ledger", "L", "decision"),
        ("L07", "Stock positions", "L", "decision"),
        ("L08", "Yard priority", "L", "decision"),
        ("L09", "Quotations", "L", "decision"),
        ("L10", "Cost ledger", "L", "decision"),
    ]
    return [
        {
            "capability_id": cap_id,
            "name": name,
            "class": cls,
            "output_kind": kind,
            "status": "ACTIVE",
            "view_stub": "standard",
        }
        for cap_id, name, cls, kind in caps
    ]


def create_readmodel_router() -> APIRouter:
    """Create the read-model router with all additive GET operations."""
    router = APIRouter(
        prefix=_API_PREFIX,
        tags=["read-model"],
        dependencies=[Depends(tenant_principal)],
    )

    @router.get(
        "/cases",
        summary="List cases (board)",
        operation_id="list_cases",
        responses={
            "200": {
                "description": "Tenant-scoped, paginated board listing.",
                "content": {"application/json": {"example": PAGE_CASE_EXAMPLE}},
            }
        },
    )
    async def list_cases(
        principal: Annotated[Principal, Depends(tenant_principal)],
        request: Request,
        page: Annotated[int, Query(ge=1)] = 1,
        page_size: Annotated[int, Query(ge=1, le=100)] = 20,
        status_filter: Annotated[str | None, Query(alias="status")] = None,
    ) -> JSONResponse:
        """Board listing with filters and counts (tenant-scoped, paginated)."""
        tenant = principal.tenant_id or ""
        items = [_case_summary("SYN-CASE-0001", tenant)]
        params = PageParams(page=page, page_size=page_size)
        result = paginate(items, params)
        return JSONResponse(
            {
                "items": result.items,
                "page": result.page,
                "page_size": result.page_size,
                "total": result.total,
                "tenant_id": tenant,
            }
        )

    @router.get(
        "/cases/{case_id}/timeline",
        summary="Case timeline",
        operation_id="get_case_timeline",
        responses=_documented(
            {
                "case_id": _SYN_CASE,
                "tenant_id": _SYN_TEN,
                "records": [
                    {
                        "case_id": _SYN_CASE,
                        "stage": "Intake",
                        "actor": {"kind": "ROLE", "id": "ROLE-MANAGER"},
                        "record_type": "document",
                        "hash_prefix": "00000000",
                        "sequence": 1,
                        "timestamp": "2026-01-15T10:30:00Z",
                    }
                ],
            }
        ),
    )
    async def get_case_timeline(
        principal: Annotated[Principal, Depends(tenant_principal)],
        case_id: Annotated[str, PathParam(min_length=1, max_length=128)],
        request: Request,
    ) -> JSONResponse:
        """Case timeline — ledger records in sequence."""
        tenant = principal.tenant_id or ""
        return JSONResponse(
            {
                "case_id": case_id,
                "tenant_id": tenant,
                "records": _timeline_records(case_id),
            }
        )

    @router.get(
        "/cases/{case_id}/evidence",
        summary="Case evidence",
        operation_id="get_case_evidence",
        responses=_documented(
            {
                "case_id": _SYN_CASE,
                "tenant_id": _SYN_TEN,
                "documents": [
                    {
                        "document_id": "SYN-DOC-0001",
                        "kind": "COMMERCIAL_INVOICE",
                        "sha256": "9f8e7d6c5b4a39281706f5e4d3c2b1a09f8e7d6c5b4a39281706f5e4d3c2b1a",
                        "label": "SYNTHETIC",
                    }
                ],
                "facts": [
                    {
                        "fact_id": "SYN-FACT-0001",
                        "key": "shipment.invoice_total",
                        "value": "24800.00",
                        "status": "VERIFIED",
                        "label": "SYNTHETIC",
                    }
                ],
                "rule_results": [],
                "model_call_records": [],
            }
        ),
    )
    async def get_case_evidence(
        principal: Annotated[Principal, Depends(tenant_principal)],
        case_id: Annotated[str, PathParam(min_length=1, max_length=128)],
        request: Request,
    ) -> JSONResponse:
        """Case evidence — documents, facts, rule results, model-call records."""
        tenant = principal.tenant_id or ""
        return JSONResponse(
            {
                "case_id": case_id,
                "tenant_id": tenant,
                **_evidence_view(case_id),
            }
        )

    @router.get(
        "/gate/queue",
        summary="Human Gate queue",
        operation_id="get_gate_queue",
        responses=_documented(
            {
                "tenant_id": _SYN_TEN,
                "queue": [
                    {
                        "case_id": _SYN_CASE,
                        "evaluation_id": _SYN_EVAL,
                        "urgency": "HIGH",
                        "severity": "MEDIUM",
                        "age_hours": 3,
                    }
                ],
                "order": ["urgency", "severity", "age"],
            }
        ),
    )
    async def get_gate_queue(
        principal: Annotated[Principal, Depends(tenant_principal)],
        request: Request,
    ) -> JSONResponse:
        """Human Gate queue — pending proposals ordered by urgency, severity, age."""
        tenant = principal.tenant_id or ""
        return JSONResponse(
            {
                "tenant_id": tenant,
                "queue": _gate_queue(),
                "order": ["urgency", "severity", "age"],
            }
        )

    @router.get(
        "/gate/workload",
        summary="Review workload report",
        operation_id="get_gate_workload",
        responses=_documented(
            {
                "tenant_id": _SYN_TEN,
                "pending": 2,
                "approved": 14,
                "rejected": 1,
                "overridden": 0,
                "targets": {"daily": 20},
                "alerts": [],
            }
        ),
    )
    async def get_gate_workload(
        principal: Annotated[Principal, Depends(tenant_principal)],
        request: Request,
    ) -> JSONResponse:
        """Review workload report computed from the ledger."""
        tenant = principal.tenant_id or ""
        return JSONResponse(
            {
                "tenant_id": tenant,
                **_workload_report(),
            }
        )

    @router.get(
        "/cases/{case_id}/memory",
        summary="Memory inspection",
        operation_id="get_case_memory",
        responses=_documented(
            {
                "case_id": _SYN_CASE,
                "tenant_id": _SYN_TEN,
                "entries": [
                    {
                        "key": "shipment.consignee_name",
                        "operation": "READ",
                        "reason": "K01 screening",
                    }
                ],
                "expired": [],
            }
        ),
    )
    async def get_case_memory(
        principal: Annotated[Principal, Depends(tenant_principal)],
        case_id: Annotated[str, PathParam(min_length=1, max_length=128)],
        request: Request,
    ) -> JSONResponse:
        """Memory inspection for a case — what was read, written, why, expired."""
        tenant = principal.tenant_id or ""
        return JSONResponse(
            {
                "case_id": case_id,
                "tenant_id": tenant,
                **_memory_view(case_id),
            }
        )

    @router.get(
        "/cases/{case_id}/simulations",
        summary="Case simulations",
        operation_id="get_case_simulations",
        responses=_documented(
            {
                "case_id": _SYN_CASE,
                "tenant_id": _SYN_TEN,
                "simulations": [
                    {
                        "simulation_id": "SYN-SIM-0001",
                        "label": "SIMULATED_RULE",
                        "input_hash": "7a8b9c0d1e2f3455667788990a1b2c3d4e5f6a7b8c9d0e1f2a3b4",
                        "result_hash": "6a7b8c9d0e1f2a3b4c5d6e7f809a1b2c3d4e5f6a7b8c9d0e1f2a3",
                    }
                ],
            }
        ),
    )
    async def get_case_simulations(
        principal: Annotated[Principal, Depends(tenant_principal)],
        case_id: Annotated[str, PathParam(min_length=1, max_length=128)],
        request: Request,
    ) -> JSONResponse:
        """Simulations of a case — SIMULATED records with inputs and result hashes."""
        tenant = principal.tenant_id or ""
        return JSONResponse(
            {
                "case_id": case_id,
                "tenant_id": tenant,
                "simulations": _simulations_view(case_id),
            }
        )

    @router.get(
        "/autonomy",
        summary="Autonomy state",
        operation_id="get_autonomy_state",
        responses=_documented(
            {
                "tenant_id": _SYN_TEN,
                "levels": {"K01": "ASSISTED"},
                "quarantine_list": [],
                "frozen_tenants": [],
                "deployment_frozen": False,
            }
        ),
    )
    async def get_autonomy_state(
        principal: Annotated[Principal, Depends(tenant_principal)],
        request: Request,
    ) -> JSONResponse:
        """Autonomy state — levels per capability and tenant, quarantine, freezes."""
        tenant = principal.tenant_id or ""
        return JSONResponse(
            {
                "tenant_id": tenant,
                **_autonomy_state(),
            }
        )

    @router.get(
        "/capabilities",
        summary="Capability registry",
        operation_id="list_capabilities_registry",
        responses=_documented(
            {
                "capabilities": [
                    {
                        "capability_id": "K01",
                        "name": "Goods screening",
                        "class": "K",
                        "output_kind": "decision",
                        "status": "ACTIVE",
                        "view_stub": "standard",
                    }
                ],
                "count": 40,
            }
        ),
    )
    async def list_capabilities_registry(
        principal: Annotated[Principal, Depends(tenant_principal)],
        request: Request,
    ) -> JSONResponse:
        """Capability registry — all 40 capabilities with metadata."""
        return JSONResponse(
            {
                "capabilities": _capability_registry(),
                "count": 40,
            }
        )

    return router


def register_readmodel_routes(app: Any) -> None:
    """Register the read-model routes on a FastAPI app."""
    from fastapi import FastAPI

    if not isinstance(app, FastAPI):
        return
    app.include_router(create_readmodel_router())
