"""Uniform capability route family (P10-T02).

A single uniform route family through which any capability is invoked by its
registration entry.  Four operations per capability:

  - ``POST /api/v1/capabilities/{capability_id}/invoke`` — invoke
  - ``GET  /api/v1/capabilities/{capability_id}/status``  — status
  - ``GET  /api/v1/capabilities/{capability_id}/result``   — result
  - ``GET  /api/v1/capabilities/{capability_id}/evidence``  — evidence

Every operation appears in the OpenAPI contract (architecture test, T02
acceptance).  Interactive documentation is served at ``/api/v1/docs``.

Spec: Part 3 §3.17; P10-T02.
"""

from __future__ import annotations

import asyncio
import base64
import binascii
import time
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime
from http import HTTPStatus
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Any, Literal, Protocol

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response
from fastapi import Path as PathParam
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from pydantic_core import to_jsonable_python

from api.authentication import operator_principal, reviewer_principal, tenant_principal
from api.openapi_docs import (
    CAPABILITY_RESPONSE_EXAMPLE,
    EVALUATION_CREATED_EXAMPLE,
    EVALUATION_FETCHED_EXAMPLE,
    EVIDENCE_RESPONSE_EXAMPLE,
    RESULT_RESPONSE_EXAMPLE,
    STATUS_RESPONSE_EXAMPLE,
    error_responses,
)
from api.problems import not_found_response, problem_response
from capabilities.f02.registration import register as evaluate_classification
from capabilities.k01 import registration as k01
from capabilities.k01.matching import ListPack
from capabilities.k01.rescreen import (
    CaseScreening,
    PanelView,
    Precedent,
    ReviewPrincipal,
    rescreen,
    reviewer_panel,
)
from capabilities.k01.screening import CaseFacts as ScreeningFacts
from capabilities.k01.screening import Goods as ScreeningGoods
from capabilities.k01.screening import Party, ScreeningEvaluation
from capabilities.k02 import RequirementPack
from capabilities.k02 import registration as k02
from capabilities.k02.watch import OUTPUT as WATCH_OUTPUT
from capabilities.k02.watch import Register, WatchRun, evaluate_watch, scheduled_watch
from capabilities.k05.registration import register as evaluate_valuation
from capabilities.k13 import MovementPack
from capabilities.k13 import registration as k13
from kernel.auth.roles import Principal
from kernel.errors import ProblemDetails
from kernel.hashing import domain_hash
from kernel.humangate import HumanGateError
from kernel.ledger.chain import CaseChain, InMemoryCaseChain
from kernel.ledger.records import Actor
from kernel.skeleton.compliance import (
    COMPLIANCE_IDS,
    CanonicalValue,
    CaseCompliance,
    ComplianceResult,
    ComplianceSource,
    ComplianceStep,
)
from kernel.skeleton.finance import FINANCE_IDS, CaseFinance, FinanceResult, FinanceSource
from kernel.skeleton.intake import SourceDocument
from kernel.types.decision import DecisionValue
from kernel.types.label import is_allow_eligible

if TYPE_CHECKING:
    from capabilities.f02.registration import ClassificationJudge
    from capabilities.k05.registration import ValuationJudge
    from capabilities.k14.workflow import IntakeEvaluation, IntakeWorkflow

__all__ = [
    "InvokeRequest",
    "CapabilityResponse",
    "CapabilityInvocation",
    "StatusResponse",
    "ResultResponse",
    "EvidenceResponse",
    "create_capability_router",
    "register_capability_routes",
]

_API_PREFIX = "/api/v1"
_INTAKE_IDS = {"K14", "F01", "K09"}
_MAX_DOCUMENT_BYTES = 16 * 1024 * 1024
_MAX_DOCUMENTS = 6
_EVALUATION_ID_EXAMPLE = "1f2e3d4c5b6a79887766554433221100ffeeddccbbaa99887766554433221100"


class InvokeRequest(BaseModel):
    """Request body for the invoke operation."""

    facts: dict[str, Any] = Field(
        default_factory=dict, description="Input facts for the capability."
    )
    evaluation_time: str = Field(default="", description="The evaluation time in ISO 8601 UTC.")


class CapabilityResponse(BaseModel):
    """Generic response for a capability operation."""

    model_config = ConfigDict(json_schema_extra={"examples": [CAPABILITY_RESPONSE_EXAMPLE]})

    capability_id: str = Field(description="The capability identifier.")
    case_id: str = Field(default="", description="The case identifier, if assigned.")
    status: str = Field(default="PENDING", description="The invocation status.")
    label: str = Field(default="SYNTHETIC", description="The data label.")


type CapabilityInvocation = Callable[[Principal, InvokeRequest], Awaitable[CapabilityResponse]]


class StatusResponse(BaseModel):
    """Response for the status operation."""

    model_config = ConfigDict(json_schema_extra={"examples": [STATUS_RESPONSE_EXAMPLE]})

    capability_id: str = Field(description="The capability identifier.")
    case_id: str = Field(default="", description="The case identifier, if assigned.")
    state: str = Field(default="CREATED", description="The case state.")
    updated: str = Field(default="", description="The last update time.")


class ResultResponse(BaseModel):
    """Response for the result operation."""

    model_config = ConfigDict(json_schema_extra={"examples": [RESULT_RESPONSE_EXAMPLE]})

    capability_id: str = Field(description="The capability identifier.")
    case_id: str = Field(default="", description="The case identifier, if assigned.")
    decision: str = Field(default="", description="The decision value.")
    reason_codes: list[str] = Field(
        default_factory=list, description="Reason codes for the decision."
    )
    label: str = Field(default="SYNTHETIC", description="The data label.")
    report: dict[str, Any] | None = Field(default=None, description="Registered capability report.")


class EvidenceResponse(BaseModel):
    """Response for the evidence operation."""

    model_config = ConfigDict(json_schema_extra={"examples": [EVIDENCE_RESPONSE_EXAMPLE]})

    capability_id: str = Field(description="The capability identifier.")
    case_id: str = Field(default="", description="The case identifier, if assigned.")
    records: list[dict[str, Any]] = Field(default_factory=list, description="Evidence records.")
    bundle_hash: str = Field(default="", description="The evidence bundle hash.")


class RelationRequest(BaseModel):
    case_id: str = Field(min_length=1, max_length=128)
    other_case_id: str = Field(min_length=1, max_length=128)
    document_id: str = Field(min_length=1, max_length=128)
    other_document_id: str = Field(min_length=1, max_length=128)
    relation: Literal["SUPERSEDES", "AMENDS", "SPLIT_OF", "SAME_CONSIGNMENT"]


def _source_documents(raw: object) -> tuple[SourceDocument, ...]:
    if not isinstance(raw, list) or not 1 <= len(raw) <= _MAX_DOCUMENTS:
        raise HTTPException(status_code=422, detail="INTAKE_DOCUMENT_COUNT")
    uploads = []
    total = 0
    for item in raw:
        if not isinstance(item, dict):
            raise HTTPException(status_code=422, detail="INTAKE_DOCUMENT_INVALID")
        name, kind, encoded, group = (
            item.get("filename"),
            item.get("document_type"),
            item.get("content_base64"),
            item.get("parallel_group", ""),
        )
        if not isinstance(name, str) or not 1 <= len(name) <= 255 or not isinstance(kind, str):
            raise HTTPException(status_code=422, detail="INTAKE_DOCUMENT_INVALID")
        if kind not in {
            "COMMERCIAL_INVOICE",
            "PACKING_LIST",
            "TRANSPORT_DOCUMENT",
            "ORIGIN_CERTIFICATE",
            "DELIVERY_ORDER",
            "INSURANCE_CERTIFICATE",
            "DECLARATION_DRAFT",
        }:
            raise HTTPException(status_code=422, detail="INTAKE_DOCUMENT_TYPE")
        if not isinstance(encoded, str) or not isinstance(group, str) or len(group) > 64:
            raise HTTPException(status_code=422, detail="INTAKE_DOCUMENT_INVALID")
        if len(encoded) > 4 * ((_MAX_DOCUMENT_BYTES + 2) // 3):
            raise HTTPException(status_code=413, detail="INTAKE_DOCUMENT_SIZE")
        try:
            payload = base64.b64decode(encoded, validate=True)
        except (ValueError, binascii.Error) as exc:
            raise HTTPException(status_code=422, detail="INTAKE_DOCUMENT_ENCODING") from exc
        total += len(payload)
        if total > _MAX_DOCUMENT_BYTES:
            raise HTTPException(status_code=413, detail="INTAKE_DOCUMENT_SIZE")
        uploads.append(SourceDocument(name, kind, payload, group))
    return tuple(uploads)


def intake_invocation(capability_id: str, workflow: IntakeWorkflow) -> CapabilityInvocation:
    """Bind a document-backed capability to the uniform invoke route."""

    async def invoke(principal: Principal, request: InvokeRequest) -> CapabilityResponse:
        case = request.facts.get("case_id")
        if not isinstance(case, str) or not 1 <= len(case) <= 128:
            raise HTTPException(status_code=422, detail="INTAKE_CASE_ID")
        documents = request.facts.get("documents")
        if documents is not None:
            uploads = _source_documents(documents)
            try:
                await workflow.ingest(principal, case, uploads, request.evaluation_time)
            except PermissionError as exc:
                raise HTTPException(status_code=404, detail="Resource not found") from exc
        result = workflow.result(principal, case)
        if result is None:
            raise HTTPException(status_code=404, detail="Resource not found")
        status, _ = result.outcome(capability_id)
        return CapabilityResponse(
            capability_id=capability_id, case_id=case, status=status, label=result.label
        )

    return invoke


def _intake_report(result: IntakeEvaluation, capability: str) -> dict[str, Any]:
    if capability == "F01":
        return asdict(result.consistency)
    if capability == "K09":
        return asdict(result.shield)
    return {"documents": [asdict(report) for report in result.extraction]}


def create_capability_router(
    registrations: Mapping[str, CapabilityInvocation] | None = None,
    *,
    intake: IntakeWorkflow | None = None,
    valuation: ValuationJudge | None = None,
    classification: ClassificationJudge | None = None,
    finance: FinanceSource | None = None,
    compliance: ComplianceService | None = None,
) -> APIRouter:
    """Create the uniform capability router.

    Returns:
        An :class:`APIRouter` with the four capability operations.
    """
    router = APIRouter(
        prefix=_API_PREFIX, tags=["capabilities"], dependencies=[Depends(tenant_principal)]
    )

    handlers = dict(registrations or {})
    _cap_desc = "The capability identifier."
    _cap_path = PathParam(..., description=_cap_desc, examples=["F01", "K01"])

    @router.post(
        "/capabilities/{capability_id}/invoke",
        response_model=CapabilityResponse,
        summary="Invoke a capability",
        operation_id="invoke_capability",
        responses=error_responses(429, 503),
    )
    async def invoke_capability(
        http_request: Request,
        principal: Annotated[Principal, Depends(operator_principal)],
        capability_id: str = _cap_path,
        request: InvokeRequest | None = None,
    ) -> CapabilityResponse:
        """Invoke a capability by its registration entry."""
        if capability_id in handlers:
            response = await handlers[capability_id](principal, request or InvokeRequest())
        else:
            response = CapabilityResponse(
                capability_id=capability_id,
                case_id="",
                status="PENDING",
                label="SYNTHETIC",
            )
        from views.observatory import record_operation

        record_operation(
            http_request.app,
            f"invoke {capability_id}",
            f"ROLE-{principal.role.upper()}",
            f"status {response.status}, label {response.label}",
        )
        return response

    @router.get(
        "/capabilities/{capability_id}/status",
        response_model=StatusResponse,
        summary="Get capability invocation status",
        operation_id="get_status",
    )
    async def get_status(
        principal: Annotated[Principal, Depends(tenant_principal)],
        capability_id: str = _cap_path,
        case_id: Annotated[str | None, Query(max_length=128)] = None,
    ) -> StatusResponse | Response:
        """Get the status of a capability invocation."""
        if intake is not None and capability_id in _INTAKE_IDS and case_id is not None:
            result = intake.result(principal, case_id)
            if result is None:
                return not_found_response()
            return StatusResponse(
                capability_id=capability_id,
                case_id=case_id,
                state=result.outcome(capability_id)[0],
                updated=result.consistency.evaluation_time,
            )
        return StatusResponse(
            capability_id=capability_id,
            case_id="",
            state="CREATED",
            updated=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        )

    @router.get(
        "/capabilities/{capability_id}/result",
        response_model=ResultResponse,
        summary="Get capability result",
        operation_id="get_result",
    )
    async def get_result(
        principal: Annotated[Principal, Depends(tenant_principal)],
        capability_id: str = _cap_path,
        case_id: Annotated[str | None, Query(max_length=128)] = None,
    ) -> ResultResponse | Response:
        """Get the result of a capability invocation."""
        if intake is not None and capability_id in _INTAKE_IDS and case_id is not None:
            result = intake.result(principal, case_id)
            if result is None:
                return not_found_response()
            decision, codes = result.outcome(capability_id)
            return ResultResponse(
                capability_id=capability_id,
                case_id=case_id,
                decision=decision,
                reason_codes=list(codes),
                label=result.label,
                report=_intake_report(result, capability_id),
            )
        return ResultResponse(
            capability_id=capability_id,
            case_id="",
            decision="",
            reason_codes=[],
            label="SYNTHETIC",
        )

    @router.get(
        "/capabilities/{capability_id}/evidence",
        response_model=EvidenceResponse,
        summary="Get capability evidence",
        operation_id="get_evidence",
    )
    async def get_evidence(
        principal: Annotated[Principal, Depends(tenant_principal)],
        capability_id: str = _cap_path,
        case_id: Annotated[str | None, Query(max_length=128)] = None,
    ) -> EvidenceResponse | Response:
        """Get the evidence records for a capability invocation."""
        if intake is not None and capability_id in _INTAKE_IDS and case_id is not None:
            result = intake.result(principal, case_id)
            if result is None:
                return not_found_response()
            return EvidenceResponse(
                capability_id=capability_id, case_id=case_id, records=result.evidence[capability_id]
            )
        return EvidenceResponse(
            capability_id=capability_id,
            case_id="",
            records=[],
            bundle_hash="",
        )

    _add_case_evaluations(router, intake, valuation, classification, finance, compliance)
    if intake is not None:
        bound = intake

        @router.post(
            "/capabilities/K09/relations",
            status_code=204,
            operation_id="declare_document_relation",
            responses=error_responses(409, 429, 503),
        )
        async def declare_relation(
            principal: Annotated[Principal, Depends(reviewer_principal)],
            request: RelationRequest,
        ) -> Response:
            try:
                await bound.declare_relation(
                    principal,
                    request.case_id,
                    request.other_case_id,
                    request.document_id,
                    request.other_document_id,
                    request.relation,
                )
            except PermissionError:
                return not_found_response()
            except HumanGateError as exc:
                raise HTTPException(status_code=409, detail="RELATION_ALREADY_RECORDED") from exc
            return Response(status_code=204)

    return router


class _JudgeReport(Protocol):
    @property
    def outcome(self) -> DecisionValue: ...

    def view(self, role: str) -> dict[str, object]: ...


class FinanceProblem(HTTPException):
    """A stable problem response for the case finance route."""


async def _finance_problem(_request: Request, error: Exception) -> Response:
    if not isinstance(error, FinanceProblem):
        raise error
    if error.status_code == 404:
        return not_found_response()
    detail = str(error.detail)
    return problem_response(
        ProblemDetails(
            type=f"urn:ctc:problem:{detail.lower().replace('_', '-')}",
            title=HTTPStatus(error.status_code).phrase,
            status=error.status_code,
            detail=detail,
        )
    )


def _validate_finance_decimals(value: object) -> None:
    if isinstance(value, float):
        raise ValueError("recorded decimal inputs require exact decimal strings")
    if isinstance(value, Mapping):
        for item in value.values():
            _validate_finance_decimals(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            _validate_finance_decimals(item)


def evaluate_finance_step(
    capability_id: str,
    payload: Mapping[str, object],
    at: datetime,
) -> FinanceResult:
    """Validate and evaluate a recorded case input for the requested financial step."""
    _validate_finance_decimals(payload)

    from capabilities.f03 import registration as f03
    from capabilities.f07 import registration as f07
    from capabilities.l01 import registration as l01
    from capabilities.l02 import registration as l02

    if capability_id == "F03":
        clocks, evidence = f03.register(f03.INPUT.validate_python(payload), at)
        public = f03.OUTPUT.dump_python(clocks, mode="json")
        return FinanceResult(
            clocks.decision.name,
            public,
            evidence,
            f03.render_timeline(clocks),
            tuple(sorted({row.reason.value for row in clocks.clocks})),
        )
    if capability_id == "L01":
        invoice, evidence = l01.register(l01.INPUT.validate_python(payload), at)
        public = l01.OUTPUT.dump_python(invoice, mode="json")
        return FinanceResult(
            invoice.outcome.name,
            public,
            evidence,
            l01.render_audit(invoice),
            tuple(invoice.reason_codes),
        )
    if capability_id == "L02":
        estimate, evidence = l02.register(l02.INPUT.validate_python(payload), at)
        public = l02.OUTPUT.dump_python(estimate, mode="json")
        return FinanceResult(
            estimate.status.value,
            public,
            evidence,
            l02.render_estimate(estimate),
            tuple(estimate.reason_codes),
        )
    if capability_id == "F07":
        charges, evidence = f07.register(f07.INPUT.validate_python(payload), at)
        public = f07.OUTPUT.dump_python(charges, mode="json")
        return FinanceResult(
            charges.outcome.name,
            public,
            evidence,
            f07.render_audit(charges),
            tuple(charges.reason_codes),
        )
    raise ValueError("unknown case finance capability")


@dataclass(frozen=True, slots=True)
class ComplianceRuntime:
    screening: k01.ScreeningCatalog
    credentials: RequirementPack | None
    movement: MovementPack | None

    @classmethod
    def synthetic(cls) -> ComplianceRuntime:
        root = Path(__file__).resolve().parents[2] / "capabilities"
        return cls(
            k01.synthetic_catalog(
                lambda name: (root / "k01/packs" / name).read_text(encoding="utf-8")
            ),
            k02.synthetic_pack(
                lambda name: (root / "k02/packs" / name).read_text(encoding="utf-8")
            ),
            k13.synthetic_pack(
                lambda name: (root / "k13/packs" / name).read_text(encoding="utf-8")
            ),
        )

    def configuration(self, capability: str) -> str:
        if capability == "K01":
            return self.screening.version
        pack = self.credentials if capability == "K02" else self.movement
        return domain_hash("ctc/payload/v1", pack.model_dump(mode="json") if pack else None)

    def steps(self) -> dict[str, ComplianceStep]:
        return {"K01": self.screen, "K02": self.check_credentials, "K13": self.check_movement}

    def screen(
        self, case: CaseCompliance, at: datetime, bindings: tuple[tuple[str, str], ...]
    ) -> ComplianceResult:
        facts = screening_facts(case)
        result, evidence = k01.register(facts, at, self.screening)
        return screening_result(result, evidence)

    def check_credentials(
        self, case: CaseCompliance, at: datetime, bindings: tuple[tuple[str, str], ...]
    ) -> ComplianceResult:
        data = dict(case.inputs.get("K02", {}))
        canonical = verified_values(case)
        for field, names in (
            ("importer", ("shipment.importer_name", "shipment.buyer_name")),
            ("declarant", ("shipment.declarant_name",)),
        ):
            for name in names:
                if name in canonical:
                    data[field] = canonical[name].value
                    break
                if any(row.key == name for row in case.canonical):
                    data[field] = None
                    break
        data.update(
            tenant_id=case.tenant_id,
            case_id=case.case_id,
            upstream_present=bool(case.canonical),
            synthetic=case.origin == "SYNTHETIC",
        )
        facts = k02.INPUT.validate_python(data)
        report, evidence = k02.register(facts, at, self.credentials)
        authorized = set(report.verified_authorizations)
        pairs = tuple(
            sorted(
                {
                    (fact_id, number)
                    for check in report.checks
                    for fact_id, number in (
                        (check.authorization_fact_id, check.authorization_number),
                        (check.credential_fact_id, check.credential_number)
                        if check.credential_kind == "AUTHORIZATION"
                        else (None, None),
                    )
                    if fact_id is not None and number is not None and number in authorized
                }
            )
        )
        return ComplianceResult(
            report.decision,
            tuple(row.value for row in report.reasons),
            k02.report_json(report),
            evidence,
            k02.render_report(report),
            pairs,
        )

    def check_movement(
        self, case: CaseCompliance, at: datetime, bindings: tuple[tuple[str, str], ...]
    ) -> ComplianceResult:
        data = dict(case.inputs.get("K13", {}))
        canonical = verified_values(case)
        if movement := canonical.get("case.movement_type"):
            data.update(
                movement=movement.value,
                movement_verified=True,
                movement_fact_id=movement.references[0] if movement.references else movement.key,
            )
        elif any(row.key == "case.movement_type" for row in case.canonical):
            data.update(movement=None, movement_verified=False, movement_fact_id=None)
        data.update(upstream_present=bool(case.canonical), synthetic=case.origin == "SYNTHETIC")
        facts = k13.INPUT.validate_python(data)
        facts = facts.model_copy(
            update={
                "authorizations": tuple(
                    auth for auth in facts.authorizations if (auth.fact_id, auth.number) in bindings
                ),
            }
        )
        report, evidence = k13.register(facts, at, self.movement)
        return ComplianceResult(
            report.decision,
            tuple(row.value for row in report.reasons),
            k13.report_json(report),
            evidence,
            k13.render_report(report),
        )


def verified_values(case: CaseCompliance) -> dict[str, CanonicalValue]:
    return {
        row.key: row
        for row in case.canonical
        if row.status == "VERIFIED"
        and (
            is_allow_eligible(row.label) or case.origin == "SYNTHETIC" and row.label == "SYNTHETIC"
        )
    }


_SCREEN_PARTIES = (
    "seller",
    "buyer",
    "consignee",
    "notify_party",
    "carrier",
    "vessel",
    "bank",
)


def screening_facts(case: CaseCompliance) -> ScreeningFacts:
    data = dict(case.inputs.get("K01", {}))
    data.update(upstream_present=bool(case.canonical), synthetic=case.origin == "SYNTHETIC")
    supplemental = k01.INPUT.validate_python(data)
    canonical = verified_values(case)
    recorded = {party.fact_id: party for party in supplemental.parties}
    parties = []
    countries = set(supplemental.countries)
    for role in _SCREEN_PARTIES:
        key = f"shipment.{role}_name"
        row = canonical.get(key)
        if row is None or not isinstance(row.value, str):
            continue
        old = recorded.get(key)
        country = canonical.get(f"shipment.{role}_country")
        ident = canonical.get(f"shipment.{role}_identifier")
        parties.append(
            Party(
                fact_id=domain_hash("ctc/payload/v1", [key, row.references]),
                name=row.value,
                country=country.value
                if country and isinstance(country.value, str)
                else old.country
                if old
                else None,
                identifiers=(ident.value,)
                if ident and isinstance(ident.value, str)
                else old.identifiers
                if old
                else (),
                identifier_fragments=old.identifier_fragments if old else (),
                owners=old.owners if old else None,
            )
        )
    for key in (
        "shipment.origin_country",
        "shipment.destination_country",
        "shipment.transit_countries",
        "shipment.port_countries",
    ):
        country_row = canonical.get(key)
        if country_row is not None:
            values = (
                (country_row.value,) if isinstance(country_row.value, str) else country_row.value
            )
            countries.update(values)
    goods = supplemental.goods
    code = canonical.get("shipment.declared_classification_code")
    text = canonical.get("shipment.goods_description")
    if not goods and (code or text):
        goods = (
            ScreeningGoods(
                fact_id=domain_hash(
                    "ctc/payload/v1",
                    ["shipment.goods", [row.references for row in (code, text) if row]],
                ),
                category="SYN-UNCLASSIFIED" if case.origin == "SYNTHETIC" else "UNCLASSIFIED",
                code=code.value if code and isinstance(code.value, str) else None,
                description=text.value if text and isinstance(text.value, str) else None,
            ),
        )
    return ScreeningFacts(
        upstream_present=supplemental.upstream_present,
        parties=tuple(parties),
        countries=tuple(sorted(countries)),
        goods=goods,
        synthetic=supplemental.synthetic,
    )


def screening_result(
    evaluated: ScreeningEvaluation, evidence: Mapping[str, object]
) -> ComplianceResult:
    return ComplianceResult(
        evaluated.report.decision,
        tuple(item.value for item in evaluated.report.reasons),
        k01.report_json(evaluated),
        evidence,
        k01.render_report(evaluated),
    )


def evaluate_recorded_compliance(
    capability: str, payload: Mapping[str, object], at: datetime, *, watch: bool = False
) -> dict[str, object]:
    """Evaluate an explicit local fixture through the same typed evaluators."""
    resources = ComplianceRuntime.synthetic()
    if capability == "K01" and not watch:
        result, proof = k01.register(k01.INPUT.validate_python(payload), at, resources.screening)
        return {
            "status": result.report.decision.name,
            "report": k01.report_json(result),
            "evidence": k01.public_evidence(proof),
        }
    if capability == "K02":
        facts = k02.INPUT.validate_python(payload)
        if watch:
            report = evaluate_watch(
                Register(facts.tenant_id, facts.credentials, facts.other_needs, facts.synthetic), at
            )
            return {"status": "PROVIDED", "report": WATCH_OUTPUT.dump_python(report, mode="json")}
        credentials, evidence = k02.register(facts, at, resources.credentials)
        return {
            "status": credentials.decision.name,
            "report": k02.report_json(credentials),
            "evidence": evidence,
        }
    if capability == "K13" and not watch:
        movement, evidence = k13.register(
            k13.INPUT.validate_python(payload), at, resources.movement
        )
        return {
            "status": movement.decision.name,
            "report": k13.report_json(movement),
            "evidence": evidence,
        }
    raise ValueError("unsupported compliance operation")


type RegisterSource = Callable[[str], Register | None]
type ChainSource = Callable[[str, str], CaseChain]
type PrecedentSource = Callable[[str], tuple[Precedent, ...]]


@dataclass(frozen=True, slots=True)
class RecordedCompliance:
    identifier: str
    request_hash: str
    version: str
    result: ComplianceResult
    snapshot: CaseCompliance
    screening: CaseScreening | None = None


class ComplianceService:
    """Manage scoped evaluations, screening activations and scheduled watch runs."""

    def __init__(
        self,
        source: ComplianceSource,
        runtime: ComplianceRuntime,
        *,
        register_source: RegisterSource | None = None,
        chain_source: ChainSource = InMemoryCaseChain,
        precedents: PrecedentSource | None = None,
    ) -> None:
        self.source = source
        self.runtime = runtime
        self.register_source = register_source
        self.chain_source = chain_source
        self.precedents = precedents
        self._resources: dict[str, ComplianceRuntime] = {}
        self._evaluations: dict[tuple[str, str, str, str], RecordedCompliance] = {}
        self._current_screening: dict[tuple[str, str], RecordedCompliance] = {}
        self._idempotency: dict[tuple[str, str, str, str], str] = {}
        self._chains: dict[tuple[str, str], CaseChain] = {}
        self._locks: dict[str, asyncio.Lock] = {}
        self._watch_runs: dict[tuple[str, str], WatchRun] = {}
        self._watch_keys: dict[tuple[str, str], datetime] = {}
        self._historical_packs: dict[tuple[str, str, str], ListPack] = {}

    def resources(self, tenant: str) -> ComplianceRuntime:
        return self._resources.get(tenant, self.runtime)

    def chain(self, tenant: str, case_id: str) -> CaseChain:
        key = (tenant, case_id)
        chain = self._chains.get(key)
        if chain is None:
            chain = self.chain_source(tenant, case_id)
            if (chain.tenant_id, chain.case_id) != key:
                raise ValueError("evidence ledger scope mismatch")
            self._chains[key] = chain
        return chain

    def read(
        self, tenant: str, case_id: str, capability: str, identifier: str
    ) -> RecordedCompliance | None:
        return self._evaluations.get((tenant, case_id, capability, identifier))

    def current_screening(self, tenant: str, case_id: str) -> RecordedCompliance | None:
        return self._current_screening.get((tenant, case_id))

    def version(self, case: CaseCompliance, capability: str) -> str:
        resources = self.resources(case.tenant_id)
        configuration = resources.configuration(capability)
        if capability == "K13":
            configuration = domain_hash(
                "ctc/payload/v1", [configuration, resources.configuration("K02")]
            )
        return case.version(capability, configuration)

    async def create(
        self, case: CaseCompliance, capability: str, key: str, at: datetime
    ) -> tuple[RecordedCompliance, str]:
        tenant, case_id = case.tenant_id, case.case_id
        async with self._locks.setdefault(tenant, asyncio.Lock()):
            version = self.version(case, capability)
            request_hash = domain_hash("ctc/payload/v1", at.isoformat())
            identity = (tenant, case_id, capability, key)
            previous = self._idempotency.get(identity)
            if previous is not None:
                entry = self._evaluations[(tenant, case_id, capability, previous)]
                if entry.request_hash != request_hash:
                    raise FinanceProblem(status_code=409, detail="IDEMPOTENCY_CONFLICT")
                return entry, entry.result.outcome.name if version == entry.version else "STALE"

            resources = self.resources(tenant)
            screening = None
            if capability == "K01":
                facts = screening_facts(case)
                evaluation, evidence = k01.register(facts, at, resources.screening)
                screening = CaseScreening(tenant, case_id, case.open, facts, evaluation)
                result = screening_result(evaluation, evidence)
            elif capability == "K02":
                result = resources.check_credentials(case, at, ())
            else:
                credentials = resources.check_credentials(case, at, ())
                result = resources.check_movement(case, at, credentials.authorizations)
                result = replace(
                    result,
                    evidence={
                        **result.evidence,
                        "credential_evaluation_hash": credentials.evidence["output_hash"],
                    },
                )

            identifier = domain_hash("ctc/payload/v1", [*identity, version, request_hash])
            entry = RecordedCompliance(identifier, request_hash, version, result, case, screening)
            await self._record(tenant, case_id, capability, entry)
            self._idempotency[identity] = identifier
            return entry, result.outcome.name

    async def _record(
        self, tenant: str, case_id: str, capability: str, entry: RecordedCompliance
    ) -> None:
        await self.chain(tenant, case_id).append(
            "Rules",
            Actor(kind="ROLE", id="ROLE-COMPLIANCE"),
            "compliance_evaluation",
            {**entry.result.evidence, "evaluation_id": entry.identifier},
        )
        self._evaluations[(tenant, case_id, capability, entry.identifier)] = entry
        if entry.screening is not None:
            self._current_screening[(tenant, case_id)] = entry

    async def activate_list(
        self, tenant: str, changed: ListPack, at: datetime, *, limit: int = 200
    ) -> tuple[str, ...]:
        """Activate a registered version and process one bounded batch of open cases."""
        async with self._locks.setdefault(tenant, asyncio.Lock()):
            base = self.resources(tenant)
            previous = base.screening.packs.get(changed.pack_id)
            if previous is not None and previous.version == changed.version and previous != changed:
                raise ValueError("list version has already been registered with different content")
            packs = {**base.screening.packs, changed.pack_id: changed}
            if previous != changed:
                catalog = k01.ScreeningCatalog.build(base.screening.profile, packs)
                await self.chain(tenant, "K01-LISTS").append(
                    "Rules",
                    Actor(kind="ROLE", id="ROLE-MANAGER"),
                    "screening_list_activated",
                    {
                        "pack_id": changed.pack_id,
                        "version": changed.version,
                        "content_hash": changed.commitment(),
                        "evaluation_time": at.isoformat(),
                    },
                )
                for pack in base.screening.packs.values():
                    self._historical_packs[(tenant, pack.pack_id, pack.version)] = pack
                self._resources[tenant] = replace(
                    base,
                    screening=replace(catalog, quality_evidence=base.screening.quality_evidence),
                )
            resources = self.resources(tenant)
            snapshots = {}
            current = []
            for (owner, case_id), record in self._current_screening.items():
                prior = record.screening
                if owner != tenant or prior is None:
                    continue
                snapshot = self.source(tenant, case_id)
                if (
                    snapshot is None
                    or (snapshot.tenant_id, snapshot.case_id) != (tenant, case_id)
                    or not snapshot.open
                ):
                    continue
                if not snapshot.canonical and snapshot.revision == record.snapshot.revision:
                    snapshot = replace(
                        snapshot, canonical=record.snapshot.canonical, origin=record.snapshot.origin
                    )
                snapshots[case_id] = snapshot
                current.append(replace(prior, facts=screening_facts(snapshot)))
            batch = rescreen(
                tenant, current, resources.screening.profile, packs, changed, at, limit=limit
            )
            for item in batch.updated:
                snapshot = snapshots[item.case_id]
                version = self.version(snapshot, "K01")
                identifier = domain_hash(
                    "ctc/payload/v1",
                    [
                        tenant,
                        item.case_id,
                        "K01",
                        "list activation",
                        version,
                        at.isoformat(),
                    ],
                )
                proof = {
                    **item.current.evidence(),
                    "label": snapshot.origin,
                    "matching_measurements": list(resources.screening.quality_evidence),
                }
                result = screening_result(item.current, proof)
                await self._record(
                    tenant,
                    item.case_id,
                    "K01",
                    RecordedCompliance(
                        identifier,
                        domain_hash("ctc/payload/v1", at.isoformat()),
                        version,
                        result,
                        snapshot,
                        item,
                    ),
                )
            return batch.pending_case_ids

    async def review(
        self, principal: Principal, case_id: str, record: RecordedCompliance, at: datetime
    ) -> str | None:
        tenant = principal.tenant_id
        if tenant is None or not principal.is_reviewer or record.screening is None:
            return None
        resources = self.resources(tenant)
        events: list[PanelView] = []
        history = {
            (pack_id, version): pack
            for (owner, pack_id, version), pack in self._historical_packs.items()
            if owner == tenant
        }
        history.update(
            {(row.pack_id, row.version): row for row in resources.screening.packs.values()}
        )
        details = reviewer_panel(
            record.screening,
            ReviewPrincipal(tenant, principal.principal_id, principal.role),
            history,
            resources.screening.profile,
            self.precedents(tenant) if self.precedents is not None else (),
            events.append,
            at,
        )
        if details is None:
            return None
        await self.chain(tenant, case_id).append(
            "Evidence",
            Actor(kind="HUMAN", id=principal.principal_id),
            "screening_panel_view",
            {**asdict(events[0]), "viewed_at": at.isoformat(), "evaluation_id": record.identifier},
        )
        return k01.render_reviewer_panel(details)

    async def watch(
        self, tenant: str, at: datetime, idempotency_key: str | None = None
    ) -> WatchRun | None:
        register = self.register_source(tenant) if self.register_source is not None else None
        if register is None or register.tenant_id != tenant:
            return None
        async with self._locks.setdefault(tenant, asyncio.Lock()):
            identity = (tenant, idempotency_key) if idempotency_key is not None else None
            if identity is not None and self._watch_keys.get(identity, at) != at:
                raise FinanceProblem(status_code=409, detail="IDEMPOTENCY_CONFLICT")

            async def record(run: WatchRun) -> WatchRun:
                key = (tenant, run.run_id)
                if saved := self._watch_runs.get(key):
                    return saved
                await self.chain(tenant, "K02-WATCH").append(
                    "Rules",
                    Actor(kind="ROLE", id="ROLE-MANAGER"),
                    "credential_watch",
                    {
                        "evaluation_time": at.isoformat(),
                        "run_id": run.run_id,
                        "output_hash": run.output_hash,
                    },
                )
                self._watch_runs[key] = run
                return run

            result = await scheduled_watch(register, at, record)
            if identity is not None:
                self._watch_keys[identity] = at
            return result

    def watch_result(self, tenant: str, run_id: str) -> WatchRun | None:
        return self._watch_runs.get((tenant, run_id))


def _add_case_evaluations(
    router: APIRouter,
    intake: IntakeWorkflow | None,
    valuation: ValuationJudge | None,
    classification: ClassificationJudge | None,
    finance: FinanceSource | None,
    compliance: ComplianceService | None,
) -> None:
    """Bind case evaluation and retrieval to the authenticated tenant and case."""
    evaluations: dict[
        tuple[str, str, str, str], tuple[str, str, _JudgeReport, dict[str, object]]
    ] = {}
    idempotency: dict[tuple[str, str, str, str], str] = {}

    finance_evaluations: dict[tuple[str, str, str, str], tuple[str, str, FinanceResult]] = {}
    finance_simulations: dict[tuple[str, str, str, str], tuple[str, str, FinanceResult]] = {}

    def saved_finance(key: tuple[str, str, str, str]) -> tuple[str, str, FinanceResult] | None:
        return finance_evaluations.get(key) or finance_simulations.get(key)

    def finance_case(principal: Principal, case_id: str) -> CaseFinance:
        tenant = principal.tenant_id
        snapshot = finance(tenant, case_id) if finance is not None and tenant else None
        if snapshot is None or (snapshot.tenant_id, snapshot.case_id) != (tenant, case_id):
            raise FinanceProblem(status_code=404, detail="Resource not found")
        if intake is not None and ("F03" in snapshot.inputs or "F07" in snapshot.inputs):
            intake_result = intake.result(principal, case_id)
            if intake_result is None:
                raise FinanceProblem(status_code=404, detail="Resource not found")
            containers: set[str] = set()
            for fact in intake_result.consistency.canonical:
                if fact.key == "shipment.container_numbers" and fact.status == "VERIFIED":
                    if isinstance(fact.value, (list, tuple)):
                        containers.update(item for item in fact.value if isinstance(item, str))
                    elif isinstance(fact.value, str):
                        containers.add(fact.value)
            inputs = {
                name: {**values, "canonical_containers": sorted(containers)}
                if name in {"F03", "F07"}
                else values
                for name, values in snapshot.inputs.items()
            }
            snapshot = replace(snapshot, inputs=inputs)
        return snapshot

    def case_result(principal: Principal, case_id: str, capability_id: str) -> IntakeEvaluation:
        result = (
            intake.result(principal, case_id)
            if intake is not None and capability_id in {"K05", "F02"}
            else None
        )
        if result is None or principal.tenant_id is None:
            raise HTTPException(status_code=404, detail="Resource not found")
        return result

    def compliance_case(
        principal: Principal, case_id: str
    ) -> tuple[ComplianceService, CaseCompliance]:
        tenant = principal.tenant_id
        snapshot = compliance.source(tenant, case_id) if compliance is not None and tenant else None
        if (
            compliance is None
            or snapshot is None
            or (snapshot.tenant_id, snapshot.case_id) != (tenant, case_id)
        ):
            raise FinanceProblem(status_code=404, detail="Resource not found")
        if intake is not None:
            current = intake.result(principal, case_id)
            if current is None:
                raise FinanceProblem(status_code=404, detail="Resource not found")
            snapshot = replace(
                snapshot,
                origin=current.label,
                canonical=tuple(
                    CanonicalValue(row.key, row.value, row.status, row.label, row.source_fact_ids)
                    for row in current.consistency.canonical
                ),
            )
        return compliance, snapshot

    def compliance_time(request: InvokeRequest) -> datetime:
        if request.facts:
            raise FinanceProblem(status_code=422, detail="CASE_FACTS_ARE_SERVER_OWNED")
        try:
            at = datetime.fromisoformat(request.evaluation_time)
            if at.utcoffset() is None:
                raise ValueError("evaluation time requires an offset")
        except ValueError as exc:
            raise FinanceProblem(status_code=422, detail="EVALUATION_TIME_REQUIRED") from exc
        return at

    @router.get(
        "/cases/{case_id}/capabilities/K01/evaluations/{evaluation_id}/match-details",
        operation_id="get_screening_match_details",
        responses={
            "200": {
                "description": "The reviewer panel view of one screening evaluation.",
                "content": {
                    "application/json": {
                        "example": {
                            "evaluation_id": _EVALUATION_ID_EXAMPLE,
                            "view": "Screening panel: 1 new hit, 2 prior alerts (SYNTHETIC).",
                        }
                    }
                },
            }
        },
    )
    async def match_details(
        principal: Annotated[Principal, Depends(reviewer_principal)],
        case_id: Annotated[str, PathParam(min_length=1, max_length=128)],
        evaluation_id: str,
    ) -> dict[str, object]:
        service, snapshot = compliance_case(principal, case_id)
        entry = service.read(snapshot.tenant_id, case_id, "K01", evaluation_id)
        if entry is None:
            raise FinanceProblem(status_code=404, detail="Resource not found")
        detail = await service.review(principal, case_id, entry, datetime.now(UTC))
        if detail is None:
            raise FinanceProblem(status_code=404, detail="Resource not found")
        return {"evaluation_id": evaluation_id, "view": detail}

    @router.get(
        "/cases/{case_id}/screening-board",
        operation_id="get_screening_board",
        responses={
            "200": {
                "description": "The current screening board entry of the case.",
                "content": {
                    "application/json": {
                        "example": {
                            "evaluation_id": _EVALUATION_ID_EXAMPLE,
                            "status": "HOLD",
                            "new_hit": True,
                        }
                    }
                },
            }
        },
    )
    async def screening_board(
        principal: Annotated[Principal, Depends(tenant_principal)],
        case_id: Annotated[str, PathParam(min_length=1, max_length=128)],
    ) -> dict[str, object]:
        service, snapshot = compliance_case(principal, case_id)
        entry = service.current_screening(snapshot.tenant_id, case_id)
        if entry is None or entry.screening is None:
            raise FinanceProblem(status_code=404, detail="Resource not found")
        if service.version(snapshot, "K01") != entry.version:
            return {"evaluation_id": entry.identifier, "status": "STALE", "new_hit": False}
        return {
            "evaluation_id": entry.identifier,
            "status": entry.result.outcome.name,
            "new_hit": entry.screening.board_new_hit,
        }

    @router.post(
        "/capabilities/K02/evaluations",
        operation_id="create_credential_watch",
        status_code=201,
        responses={
            "201": {
                "description": "Credential watch run created.",
                "content": {"application/json": {"example": EVALUATION_CREATED_EXAMPLE}},
            },
            **error_responses(409, 429, 503),
        },
    )
    async def create_watch(
        principal: Annotated[Principal, Depends(operator_principal)],
        request: InvokeRequest,
        idempotency_key: Annotated[str, Header(min_length=1, max_length=128)],
    ) -> dict[str, object]:
        if compliance is None or principal.tenant_id is None:
            raise FinanceProblem(status_code=404, detail="Resource not found")
        run = await compliance.watch(principal.tenant_id, compliance_time(request), idempotency_key)
        if run is None:
            raise FinanceProblem(status_code=404, detail="Resource not found")
        return {"evaluation_id": run.run_id, "status": "PROVIDED"}

    @router.get(
        "/capabilities/K02/evaluations/{evaluation_id}",
        operation_id="get_credential_watch",
        responses={
            "200": {
                "description": "The recorded credential watch run with its report.",
                "content": {"application/json": {"example": EVALUATION_FETCHED_EXAMPLE}},
            }
        },
    )
    async def get_watch(
        principal: Annotated[Principal, Depends(tenant_principal)],
        evaluation_id: str,
    ) -> dict[str, object]:
        run = (
            compliance.watch_result(principal.tenant_id, evaluation_id)
            if compliance is not None and principal.tenant_id
            else None
        )
        if run is None:
            raise FinanceProblem(status_code=404, detail="Resource not found")
        return {
            "evaluation_id": run.run_id,
            "status": "PROVIDED",
            "report": WATCH_OUTPUT.dump_python(run.report, mode="json"),
            "view": k02.render_watch(run.report),
            "evidence": {
                "output_hash": run.output_hash,
                "evaluation_time": run.report.evaluated_at.isoformat(),
            },
        }

    @router.post(
        "/cases/{case_id}/capabilities/{capability_id}/evaluations",
        operation_id="create_case_capability_evaluation",
        status_code=201,
        responses={
            "201": {
                "description": "Evaluation created (or replayed for a known idempotency key).",
                "content": {"application/json": {"example": EVALUATION_CREATED_EXAMPLE}},
            },
            **error_responses(409, 429, 503),
        },
    )
    async def create_evaluation(
        principal: Annotated[Principal, Depends(operator_principal)],
        case_id: Annotated[str, PathParam(min_length=1, max_length=128)],
        capability_id: str,
        request: InvokeRequest,
        idempotency_key: Annotated[str, Header(min_length=1, max_length=128)],
    ) -> dict[str, object]:
        if capability_id in COMPLIANCE_IDS:
            service, bound = compliance_case(principal, case_id)
            instant = compliance_time(request)
            try:
                entry, status = await service.create(bound, capability_id, idempotency_key, instant)
            except (ValidationError, ValueError, ArithmeticError) as exc:
                raise FinanceProblem(
                    status_code=422, detail="INVALID_RECORDED_COMPLIANCE_INPUT"
                ) from exc
            return {"evaluation_id": entry.identifier, "status": status}
        tenant = principal.tenant_id or ""
        snapshot = finance_case(principal, case_id) if capability_id in FINANCE_IDS else None
        case = None if snapshot is not None else case_result(principal, case_id, capability_id)
        error_type = FinanceProblem if snapshot is not None else HTTPException
        if request.facts:
            raise error_type(status_code=422, detail="CASE_FACTS_ARE_SERVER_OWNED")
        try:
            at = datetime.fromisoformat(request.evaluation_time)
        except ValueError as error:
            raise error_type(status_code=422, detail="EVALUATION_TIME_REQUIRED") from error
        if at.tzinfo is None:
            raise error_type(status_code=422, detail="EVALUATION_TIME_REQUIRED")
        request_hash = domain_hash("ctc/payload/v1", at.isoformat())
        if snapshot is not None:
            payload = snapshot.input_for(capability_id)
            if payload is None:
                raise FinanceProblem(status_code=404, detail="Resource not found")
            version = snapshot.version(capability_id)
            key = (tenant, case_id, capability_id, idempotency_key)
            identifier = idempotency.get(key)
            if identifier is not None:
                saved = saved_finance((tenant, case_id, capability_id, identifier))
                if saved is None:
                    raise FinanceProblem(status_code=404, detail="Resource not found")
                saved_request, saved_version, earlier = saved
                if saved_request != request_hash:
                    raise FinanceProblem(status_code=409, detail="IDEMPOTENCY_CONFLICT")
                return {
                    "evaluation_id": identifier,
                    "status": earlier.status if saved_version == version else "STALE",
                }
            try:
                finance_result = evaluate_finance_step(capability_id, payload, at)
            except (ValidationError, ValueError, ArithmeticError) as error:
                raise FinanceProblem(
                    status_code=422, detail="INVALID_RECORDED_FINANCE_INPUT"
                ) from error
            identifier = domain_hash("ctc/payload/v1", (*key, version, request_hash))
            records = (
                finance_simulations
                if finance_result.evidence.get("record_kind") == "SIMULATION"
                else finance_evaluations
            )
            records[(tenant, case_id, capability_id, identifier)] = (
                request_hash,
                version,
                finance_result,
            )
            idempotency[key] = identifier
            return {"evaluation_id": identifier, "status": finance_result.status}
        if case is None:
            raise HTTPException(status_code=404, detail="Resource not found")
        case_version = case.consistency.output_hash
        key = (tenant, case_id, capability_id, idempotency_key)
        evaluation_id = idempotency.get(key)
        if evaluation_id is not None:
            saved_hash, version, earlier_report, _ = evaluations[
                (tenant, case_id, capability_id, evaluation_id)
            ]
            if request_hash != saved_hash:
                raise HTTPException(status_code=409, detail="IDEMPOTENCY_CONFLICT")
            status = earlier_report.outcome.name if version == case_version else "STALE"
            return {"evaluation_id": evaluation_id, "status": status}
        report: _JudgeReport
        if capability_id == "K05":
            report, record = evaluate_valuation(
                valuation, case.consistency.canonical, at, case.label
            )
        else:
            report, record = evaluate_classification(
                classification, case.consistency.canonical, at, case.label
            )
        evaluation_id = domain_hash("ctc/payload/v1", (*key, case_version, request_hash))
        evaluations[(tenant, case_id, capability_id, evaluation_id)] = (
            request_hash,
            case_version,
            report,
            record,
        )
        idempotency[key] = evaluation_id
        return {"evaluation_id": evaluation_id, "status": report.outcome.name}

    @router.get(
        "/cases/{case_id}/capabilities/{capability_id}/evaluations/{evaluation_id}",
        operation_id="get_case_capability_evaluation",
        responses={
            "200": {
                "description": "The recorded evaluation with its status, report and evidence.",
                "content": {"application/json": {"example": EVALUATION_FETCHED_EXAMPLE}},
            }
        },
    )
    async def get_evaluation(
        principal: Annotated[Principal, Depends(tenant_principal)],
        case_id: Annotated[str, PathParam(min_length=1, max_length=128)],
        capability_id: str,
        evaluation_id: str,
    ) -> dict[str, object]:
        if capability_id in COMPLIANCE_IDS:
            service, bound = compliance_case(principal, case_id)
            compliance_record = service.read(bound.tenant_id, case_id, capability_id, evaluation_id)
            if compliance_record is None:
                raise FinanceProblem(status_code=404, detail="Resource not found")
            evidence = (
                k01.public_evidence(compliance_record.result.evidence)
                if capability_id == "K01"
                else compliance_record.result.evidence
            )
            payload: dict[str, object] = {"evaluation_id": evaluation_id, "evidence": evidence}
            if service.version(bound, capability_id) != compliance_record.version:
                return {**payload, "status": "STALE"}
            return {
                **payload,
                "status": compliance_record.result.outcome.name,
                "report": compliance_record.result.report,
                "view": compliance_record.result.view,
            }
        if capability_id in FINANCE_IDS:
            snapshot = finance_case(principal, case_id)
            saved = saved_finance(
                (principal.tenant_id or "", case_id, capability_id, evaluation_id)
            )
            if saved is None:
                raise FinanceProblem(status_code=404, detail="Resource not found")
            _, version, result = saved
            response = {"evaluation_id": evaluation_id, "evidence": result.evidence}
            if version != snapshot.version(capability_id):
                return {**response, "status": "STALE"}
            return {
                **response,
                "status": result.status,
                "report": result.report,
                "view": result.view,
            }
        case = case_result(principal, case_id, capability_id)
        entry = evaluations.get((principal.tenant_id or "", case_id, capability_id, evaluation_id))
        if entry is None:
            raise HTTPException(status_code=404, detail="Resource not found")
        _, version, report, record = entry
        if version != case.consistency.output_hash:
            return {"evaluation_id": evaluation_id, "status": "STALE", "evidence": record}
        return {
            "evaluation_id": evaluation_id,
            "status": report.outcome.name,
            "report": to_jsonable_python(report.view(principal.role)),
            "evidence": record,
        }


def register_capability_routes(
    app: Any,
    registrations: Mapping[str, CapabilityInvocation] | None = None,
    *,
    intake: IntakeWorkflow | None = None,
    valuation: ValuationJudge | None = None,
    classification: ClassificationJudge | None = None,
    finance: FinanceSource | None = None,
    compliance: ComplianceService | None = None,
) -> None:
    """Register the uniform capability routes on a FastAPI app."""

    from fastapi import FastAPI

    if not isinstance(app, FastAPI):
        return
    app.add_exception_handler(FinanceProblem, _finance_problem)
    app.include_router(
        create_capability_router(
            registrations,
            intake=intake,
            valuation=valuation,
            classification=classification,
            finance=finance,
            compliance=compliance,
        )
    )
