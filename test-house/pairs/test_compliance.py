"""Exercise screening, credential and movement decisions through their live entry points."""

from __future__ import annotations

import asyncio
import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import cast

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError

from api.app import AppPorts, create_app
from api.authentication import operator_principal, reviewer_principal, tenant_principal
from api.routes.capability import ComplianceRuntime, ComplianceService
from capabilities.k01.matching import (
    BlockingIndex,
    ListIssue,
    ListPack,
    Profile,
    Transliteration,
    forms,
    list_issues,
)
from capabilities.k01.matching import Entry as ScreeningEntry
from capabilities.k01.registration import QualityCorpus, ScreeningCatalog
from capabilities.k01.rescreen import rescreen
from capabilities.k01.screening import CaseFacts as ScreeningFacts
from capabilities.k01.screening import evaluate as recheck_screening
from capabilities.k02 import Credential, PlannedUse, Requirement, RequirementPack
from capabilities.k02 import Status as CredentialStatus
from capabilities.k02 import evaluate as check_credential_core
from capabilities.k02.golden.test_credential_properties import PERMIT
from capabilities.k02.registration import INPUT as CREDENTIAL_INPUT
from capabilities.k02.watch import Register, WatchStatus, evaluate_watch
from capabilities.k13 import (
    CodeRange,
    GuaranteeFormula,
    MoneyFact,
    MovementPack,
    MovementRule,
    TimeLimit,
    TimeUnit,
)
from capabilities.k13 import evaluate as check_movement_core
from capabilities.k13.registration import INPUT as MOVEMENT_INPUT
from cli.main import main
from kernel.auth.roles import Principal
from kernel.decision import FactEntry
from kernel.ledger.chain import InMemoryCaseChain
from kernel.skeleton import WalkingSkeleton
from kernel.skeleton.compliance import (
    COMPLIANCE_IDS,
    CanonicalValue,
    CaseCompliance,
    run_compliance,
)
from kernel.types.decision import DecisionValue

TENANT = "SYN-TEN-0001"
CASE_ID = "SYN-CASE-0001"
AT = datetime(2000, 1, 7, tzinfo=UTC)
RESOURCES = ComplianceRuntime.synthetic()
WATCH = "/api/v1/capabilities/K02/evaluations"
BOARD = f"/api/v1/cases/{CASE_ID}/screening-board"


def source_path(capability: str, number: int) -> Path:
    return Path(f"data/scenarios/{capability.lower()}/{capability}-S{number:02}.json")


def inputs(capability: str, number: int) -> dict[str, object]:
    doc = json.loads(source_path(capability, number).read_text(encoding="utf-8"))
    payload = cast(dict[str, object], doc["inputs"])
    del payload["evaluation_time"]
    return payload


def case(
    *, seller: str = "Qzx", ordinary: bool = False, mismatch: bool = False, expired: bool = False
) -> CaseCompliance:
    credentials = inputs("K02", 14 if expired else 13)
    holds = cast(list[dict[str, object]], credentials["credentials"])
    holds[1].update(fact_id="credential-1", number="SYN-T-1")
    movement = inputs("K13", 15 if ordinary else 1)
    if mismatch:
        movement["carrier_authorization"] = "SYN-T-2"
    return CaseCompliance(
        TENANT,
        CASE_ID,
        "revision-1",
        "SYNTHETIC",
        {"K01": {}, "K02": credentials, "K13": movement},
        (
            CanonicalValue("shipment.buyer_name", "Meru", "VERIFIED", "SYNTHETIC", ("buyer-doc",)),
            CanonicalValue(
                "shipment.seller_name", seller, "VERIFIED", "SYNTHETIC", ("seller-doc",)
            ),
            CanonicalValue(
                "shipment.seller_country", "XZ", "VERIFIED", "SYNTHETIC", ("route-doc",)
            ),
        ),
    )


def client_for(
    cases: list[CaseCompliance],
) -> tuple[TestClient, ComplianceService, list[Principal]]:
    def lookup(tenant: str, case_id: str) -> CaseCompliance | None:
        return next(
            (row for row in cases if (row.tenant_id, row.case_id) == (tenant, case_id)), None
        )

    service = ComplianceService(
        lookup,
        RESOURCES,
        register_source=lambda tenant: (
            Register(TENANT, (PERMIT,), synthetic=True) if tenant == TENANT else None
        ),
    )
    app = create_app(AppPorts(compliance=service))
    principal = [Principal(principal_id="operator-1", role="operator", tenant_id=TENANT)]
    app.dependency_overrides[tenant_principal] = lambda: principal[0]
    app.dependency_overrides[operator_principal] = lambda: principal[0]

    def reviewer() -> Principal:
        if not principal[0].is_reviewer:
            raise HTTPException(status_code=403, detail="REVIEWER_REQUIRED")
        return principal[0]

    app.dependency_overrides[reviewer_principal] = reviewer
    return TestClient(app), service, principal


def route(capability: str, case_id: str = CASE_ID) -> str:
    return f"/api/v1/cases/{case_id}/capabilities/{capability}/evaluations"


def submit(
    client: TestClient, capability: str, *, key: str = "case-run", case_id: str = CASE_ID
) -> dict[str, object]:
    response = client.post(
        route(capability, case_id),
        json={"evaluation_time": AT.isoformat()},
        headers={"Idempotency-Key": key},
    )
    assert response.status_code == 201, response.text
    return cast(dict[str, object], response.json())


def updated_list() -> ListPack:
    old = RESOURCES.screening.packs["SYN-K01-SCREENING"]
    addition = old.entries[0].model_copy(
        update={
            "entry_id": "SYN-ENTRY-NEW",
            "names": ("Qzx",),
            "aliases": (),
            "version_hash": "2" * 64,
        }
    )
    return old.model_copy(update={"version": "2", "entries": (*old.entries, addition)})


def pair(number: int) -> None:
    if number == 1:
        output = run_compliance(case(seller="Velan"), RESOURCES.steps(), AT)
        assert tuple(output) == COMPLIANCE_IDS
        assert output["K01"].outcome == DecisionValue.HOLD
        assert "K01.HIT.NAME_CORROBORATED" in output["K01"].reasons
    elif number == 2:
        snapshot = case(seller="Velan")
        facts = tuple(
            replace(row, status="PROPOSED") if row.key.endswith("seller_name") else row
            for row in snapshot.canonical
        )
        output = run_compliance(replace(snapshot, canonical=facts), RESOURCES.steps(), AT)
        assert output["K01"].outcome == DecisionValue.ALLOW
    elif number == 3:
        client, service, _ = client_for([case()])
        first = submit(client, "K01")
        prior = f"{route('K01')}/{first['evaluation_id']}"
        assert first["status"] == "ALLOW"
        assert asyncio.run(service.activate_list(TENANT, updated_list(), AT)) == ()
        board = client.get(BOARD).json()
        assert board["status"] == "HOLD" and board["new_hit"] is True
        assert client.get(prior).json()["status"] == "STALE"
        assert asyncio.run(service.activate_list(TENANT, updated_list(), AT)) == ()
        assert client.get(BOARD).json() == board
        assert len(asyncio.run(service.chain(TENANT, "K01-LISTS").list())) == 1
    elif number in {4, 5, 6}:
        output = run_compliance(
            case(mismatch=number == 5, expired=number == 6), RESOURCES.steps(), AT
        )
        if number == 4:
            assert output["K02"].authorizations == (("credential-1", "SYN-T-1"),)
            assert output["K13"].outcome == DecisionValue.ALLOW
        elif number == 5:
            assert output["K13"].reasons == ("K13.AUTH.NUMBER_MISMATCH",)
        else:
            assert not output["K02"].authorizations
            assert output["K13"].outcome == DecisionValue.ABSTAIN
    elif number == 7:
        skeleton = asyncio.run(
            WalkingSkeleton().run(
                compliance_case=case(ordinary=True),
                compliance_steps=RESOURCES.steps(),
                compliance_at=AT.isoformat(),
            )
        )
        baseline = asyncio.run(WalkingSkeleton().run())
        assert skeleton.decision == baseline.decision
        assert all(
            item.outcome == DecisionValue.ALLOW for item in skeleton.compliance_results.values()
        )
        assert "K13.OK.NOT_APPLICABLE" in skeleton.reason_codes
        assert skeleton.compliance_results["K13"].evidence["pack_version"] is None
        assert (
            sum(record.record_type == "compliance_evaluation" for record in skeleton.records) == 3
        )
        assert skeleton.structural_ok and skeleton.bundle_ok and skeleton.replay_ok
    elif number == 8:
        decoded = case().with_intake(
            (
                FactEntry("shipment.seller_name", json.dumps("Velan"), "VERIFIED", "SYNTHETIC"),
                FactEntry("shipment.seller_country", json.dumps("XZ"), "VERIFIED", "SYNTHETIC"),
                FactEntry(
                    "shipment.transit_countries", json.dumps(["XQ"]), "VERIFIED", "SYNTHETIC"
                ),
            ),
            "SYNTHETIC",
        )
        report = RESOURCES.screen(decoded, AT, ())
        assert "K01.HIT.NAME_CORROBORATED" in report.reasons
        assert "K01.HIT.COUNTRY_RESTRICTED" in report.reasons
    elif number == 9:
        rows = [case()]
        client, _, _ = client_for(rows)
        first = submit(client, "K02")
        assert submit(client, "K02") == first
        reply = client.post(
            route("K02"),
            headers={"Idempotency-Key": "case-run"},
            json={"evaluation_time": (AT + timedelta(days=1)).isoformat()},
        )
        assert reply.status_code == 409
        rows[0] = replace(rows[0], revision="revision-2")
        assert client.get(f"{route('K02')}/{first['evaluation_id']}").json()["status"] == "STALE"
    elif number == 10:
        client, service, principal = client_for([case(seller="Velan")])
        identifier = submit(client, "K01")["evaluation_id"]
        uri = f"{route('K01')}/{identifier}"
        public = client.get(uri).text
        assert (
            "Velan" not in public and "entry_version_hash" not in public and '"score"' not in public
        )
        assert client.get(f"{uri}/match-details").status_code == 403
        principal[0] = Principal(principal_id="reviewer-1", role="reviewer", tenant_id=TENANT)
        assert "Velan" in client.get(f"{uri}/match-details").text
        ledger = asyncio.run(service.chain(TENANT, CASE_ID).list())
        assert isinstance(service.chain(TENANT, CASE_ID), InMemoryCaseChain)
        assert [entry.record_type for entry in ledger] == [
            "compliance_evaluation",
            "screening_panel_view",
        ]
    elif number == 11:
        client, _, principal = client_for([case()])
        evaluation = submit(client, "K13")
        watch = client.post(
            WATCH, json={"evaluation_time": AT.isoformat()}, headers={"Idempotency-Key": "key"}
        ).json()
        principal[0] = Principal(principal_id="foreign", role="operator", tenant_id="foreign")
        assert client.get(f"{route('K13')}/{evaluation['evaluation_id']}").status_code == 404
        assert client.get(f"{WATCH}/{watch['evaluation_id']}").status_code == 404
        assert client.get(BOARD).status_code == 404
    elif number == 12:
        client, service, _ = client_for([case()])
        watch_run = asyncio.run(service.watch(TENANT, AT))
        assert watch_run is not None and len(watch_run.report.items) == 1
        reply = client.post(
            WATCH, json={"evaluation_time": AT.isoformat()}, headers={"Idempotency-Key": "time"}
        )
        assert reply.json()["evaluation_id"] == watch_run.run_id
        assert (
            client.get(f"{WATCH}/{watch_run.run_id}").json()["evidence"]["output_hash"]
            == watch_run.output_hash
        )
        assert len(asyncio.run(service.chain(TENANT, "K02-WATCH").list())) == 1
    elif number == 13:
        for cap in COMPLIANCE_IDS:
            assert (
                main(["evaluate", "--capability", cap, "--case-input", str(source_path(cap, 1))])
                == 0
            )
        assert (
            main(["capability", "K02", "--case-input", str(source_path("K02", 1)), "--watch"]) == 0
        )
    elif number == 14:
        verify_screening_edges()
        spec = create_app().openapi()
        assert spec["paths"][WATCH]["post"]["operationId"] == "create_credential_watch"
        assert "/api/v1/cases/{case_id}/screening-board" in spec["paths"]
        assert (
            "/api/v1/cases/{case_id}/capabilities/K01/evaluations/{evaluation_id}/match-details"
            in spec["paths"]
        )
    elif number == 15:
        verify_credential_edges()
        client, _, _ = client_for([case()])
        for body in (
            {"evaluation_time": "2000-01-07"},
            {"evaluation_time": AT.isoformat(), "facts": {"tenant_id": "foreign"}},
        ):
            answer = client.post(route("K01"), json=body, headers={"Idempotency-Key": "malformed"})
            assert (
                answer.status_code == 422
                and answer.headers["content-type"] == "application/problem+json"
            )
    else:
        verify_movement_edges()
        with pytest.raises(ValueError, match="authorized case"):
            asyncio.run(
                WalkingSkeleton().run(
                    compliance_case=replace(case(), tenant_id="foreign"),
                    compliance_steps=RESOURCES.steps(),
                    compliance_at=AT.isoformat(),
                )
            )
        with pytest.raises(ValueError, match="unexpected canonical"):
            case().with_intake(
                (FactEntry("invalid", "null", "VERIFIED", "SYNTHETIC"),), "SYNTHETIC"
            )


def verify_screening_edges() -> None:
    catalog = RESOURCES.screening
    pack = catalog.packs["SYN-K01-SCREENING"]
    controls = catalog.packs["SYN-K01-CONTROLS"]
    active = pack.entries[0]
    data = active.model_dump()
    for update in (
        {"delisted": active.listed},
        {"kind": "COUNTRY", "countries": ()},
        {"kind": "GOODS_CONTROL", "code_start": "99"},
        {"kind": "GOODS_CONTROL", "code_start": "99", "code_end": "01"},
        {"kind": "GOODS_CONTROL"},
        {"kind": "GOODS_CONTROL", "parameters": [{"key": "power", "minimum": 1}] * 2},
    ):
        with pytest.raises(ValidationError):
            ScreeningEntry.model_validate({**data, **update})
    with pytest.raises(ValidationError, match="inconsistent list sources"):
        ListPack.model_validate({**pack.model_dump(), "source_id": "SRC-SYNTHETIC-OTHER"})
    with pytest.raises(ValidationError, match="duplicate transliteration"):
        Transliteration.model_validate({"letter": "س", "options": ("s", "s")})
    with pytest.raises(ValidationError, match="duplicate transliteration"):
        Profile.model_validate(
            {
                **catalog.profile.model_dump(),
                "transliterations": (catalog.profile.transliterations[0],) * 2,
            }
        )
    assert not forms("ض", catalog.profile).supported
    assert list_issues((), {}, AT.date(), synthetic=True) == (("", ListIssue.UNAVAILABLE),)
    assert not BlockingIndex(controls, catalog.profile).goods_matches("100100", "", {}, AT.date())
    with pytest.raises(ValueError, match="time zone"):
        recheck_screening(
            ScreeningFacts(upstream_present=True), catalog.profile, {}, AT.replace(tzinfo=None)
        )
    with pytest.raises(ValueError, match="bundle|bundled"):
        ScreeningCatalog.build(
            catalog.profile,
            catalog.packs,
            quality=QualityCorpus("corpus", "SRC-SYNTHETIC-K01", "DERIVED", ()),
        )
    new = updated_list()
    with pytest.raises(ValueError, match="batch limit"):
        rescreen(TENANT, (), catalog.profile, {}, new, AT, limit=201)
    with pytest.raises(ValueError, match="activated list"):
        rescreen(TENANT, (), catalog.profile, {}, new, AT)
    stronger = catalog.profile.model_copy(update={"upper": 1.0})
    configured = ScreeningCatalog.build(stronger, catalog.packs)
    assert (
        replace(RESOURCES, screening=configured).screen(case(seller="Velan"), AT, ()).outcome
        == DecisionValue.HOLD
    )


def verify_credential_edges() -> None:
    requirement_pack = RESOURCES.credentials
    assert requirement_pack is not None
    for update in ({"representative": "Broker"}, {"label": "UNKNOWN"}):
        with pytest.raises(ValidationError):
            Credential.model_validate({**PERMIT.model_dump(), **update})
    rule = requirement_pack.rules[0]
    with pytest.raises(ValidationError):
        Requirement.model_validate({**rule.model_dump(), "label": "UNKNOWN"})
    pack_updates: tuple[dict[str, object], ...] = (
        {"valid_until": requirement_pack.valid_from},
        {"rules": (rule, rule)},
    )
    for pack_update in pack_updates:
        with pytest.raises(ValidationError):
            RequirementPack.model_validate({**requirement_pack.model_dump(), **pack_update})
    no_limit = PERMIT.model_copy(update={"limit": None})
    case_facts = CREDENTIAL_INPUT.validate_python(
        {
            **inputs("K02", 1),
            "credentials": (no_limit,),
        }
    )
    assert check_credential_core(case_facts, requirement_pack, AT).decision == DecisionValue.ALLOW
    with pytest.raises(ValueError, match="time zone"):
        check_credential_core(case_facts, requirement_pack, AT.replace(tzinfo=None))
    unrated = rule.model_copy(update={"label": "SECONDARY"})
    assert (
        "K02.ABSTAIN.LABEL_INSUFFICIENT"
        in check_credential_core(
            case_facts, requirement_pack.model_copy(update={"rules": (unrated,)}), AT
        ).reasons
    )
    prefix = rule.when.model_copy(update={"prefixes": ("99",)})
    conditional = rule.model_copy(update={"when": prefix})
    prefixed = requirement_pack.model_copy(update={"rules": (conditional,)})
    assert (
        "K02.ABSTAIN.FACT_NOT_VERIFIED" in check_credential_core(case_facts, prefixed, AT).reasons
    )
    outside = case_facts.goods[0].model_copy(update={"code": "1010"})
    assert (
        check_credential_core(
            case_facts.model_copy(update={"goods": (outside,)}), prefixed, AT
        ).decision
        == DecisionValue.ALLOW
    )
    with pytest.raises(ValueError, match="duplicate"):
        Register(TENANT, (PERMIT, PERMIT))
    watch_at = AT + timedelta(days=1)
    watch_updates: tuple[dict[str, object], ...] = (
        {"verified": False},
        {"status": CredentialStatus.REVOKED},
        {"issued": watch_at.date() + timedelta(days=1)},
        {"expires": AT.date()},
    )
    credentials = tuple(
        PERMIT.model_copy(update={"fact_id": f"test-{i}", **watch_update})
        for i, watch_update in enumerate(watch_updates)
    )
    scope = Register(
        TENANT,
        credentials,
        (
            PlannedUse(
                tenant_id="foreign",
                case_id="foreign",
                credential_fact_id="test-1",
                amount=Decimal(1),
                unit="each",
                open=True,
            ),
        ),
    )
    with pytest.raises(ValueError, match="time zone"):
        evaluate_watch(scope, AT.replace(tzinfo=None))
    report = evaluate_watch(scope, watch_at)
    assert {row.status for row in report.items} == {
        WatchStatus.UNKNOWN,
        WatchStatus.INACTIVE,
        WatchStatus.UPCOMING,
        WatchStatus.EXPIRED,
    }
    assert not any(row.case_ids for row in report.items)


def verify_movement_edges() -> None:
    pack = RESOURCES.movement
    assert pack is not None
    rule = pack.rules[0]
    assert rule.guarantee is not None
    for update in (
        {"valid_until": pack.valid_from},
        {"rules": (rule, rule)},
    ):
        with pytest.raises(ValidationError):
            MovementPack.model_validate({**pack.model_dump(), **update})
    with pytest.raises(ValidationError):
        CodeRange.model_validate({"start": "99", "end": "12"})
    with pytest.raises(ValidationError):
        GuaranteeFormula.model_validate(
            {**rule.guarantee.model_dump(), "terms": rule.guarantee.terms * 2}
        )
    for rule_update in ({"movement": "NONE"}, {"check_seals": False}):
        with pytest.raises(ValidationError):
            MovementRule.model_validate({**rule.model_dump(), **rule_update})
    facts = MOVEMENT_INPUT.validate_python(inputs("K13", 1))
    with pytest.raises(ValidationError):
        MoneyFact.model_validate({**facts.operands[0].model_dump(), "label": "UNKNOWN"})
    with pytest.raises(ValueError, match="time zone"):
        check_movement_core(facts, pack, AT.replace(tzinfo=None))
    for fact_update in (
        {"departure": None},
        {"guarantee": None},
        {"origin": None},
        {"route_points": None},
        {"goods_codes": ()},
        {"carrier_authorization": None},
    ):
        assert (
            check_movement_core(facts.model_copy(update=fact_update), pack, AT).decision
            == DecisionValue.ABSTAIN
        )
    assert (
        check_movement_core(facts, pack.model_copy(update={"rules": ()}), AT).decision
        == DecisionValue.ABSTAIN
    )
    days = rule.model_copy(
        update={
            "time_limit": TimeLimit(amount=2, unit=TimeUnit.DAYS),
            "reconcile_seal_count": False,
            "authorization": None,
        }
    )
    assert facts.departure is not None and facts.arrival is not None
    date_only = facts.model_copy(
        update={
            "departure": facts.departure.model_copy(update={"instant": None}),
            "arrival": facts.arrival.model_copy(update={"instant": None}),
        }
    )
    result = check_movement_core(date_only, pack.model_copy(update={"rules": (days,)}), AT)
    assert result.decision == DecisionValue.ALLOW


@pytest.mark.fast
def test_t_scr_0001() -> None:
    """
    id: T-SCR-0001
    title: Screening uses verified canonical names
    purpose: Screening uses verified canonical names
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(1)


@pytest.mark.fast
def test_t_scr_0002() -> None:
    """
    id: T-SCR-0002
    title: Proposed names excluded
    purpose: Proposed names excluded
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(2)


@pytest.mark.fast
def test_t_scr_0003() -> None:
    """
    id: T-SCR-0003
    title: List activation updates the Board
    purpose: List activation updates the Board
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(3)


@pytest.mark.fast
def test_t_scr_0004() -> None:
    """
    id: T-SCR-0004
    title: Credential and movement numbers agree
    purpose: Credential and movement numbers agree
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(4)


@pytest.mark.fast
def test_t_scr_0005() -> None:
    """
    id: T-SCR-0005
    title: Document differs from held authorization
    purpose: Document differs from held authorization
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(5)


@pytest.mark.fast
def test_t_scr_0006() -> None:
    """
    id: T-SCR-0006
    title: Expired authorization withheld
    purpose: Expired authorization withheld
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(6)


@pytest.mark.fast
def test_t_scr_0007() -> None:
    """
    id: T-SCR-0007
    title: Ordinary clearance completes the walking skeleton
    purpose: Ordinary clearance completes the walking skeleton
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(7)


@pytest.mark.fast
def test_t_scr_0008() -> None:
    """
    id: T-SCR-0008
    title: Intake serialization and route facts
    purpose: Intake serialization and route facts
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(8)


@pytest.mark.fast
def test_t_scr_0009() -> None:
    """
    id: T-SCR-0009
    title: Idempotency and stale credentials
    purpose: Idempotency and stale credentials
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(9)


@pytest.mark.fast
def test_t_scr_0010() -> None:
    """
    id: T-SCR-0010
    title: Private screening panel is audited
    purpose: Private screening panel is audited
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(10)


@pytest.mark.fast
def test_t_scr_0011() -> None:
    """
    id: T-SCR-0011
    title: Foreign tenant receives no case data
    purpose: Foreign tenant receives no case data
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(11)


@pytest.mark.fast
def test_t_scr_0012() -> None:
    """
    id: T-SCR-0012
    title: Scheduled watch appears through its tenant endpoint
    purpose: Scheduled watch appears through its tenant endpoint
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(12)


@pytest.mark.fast
def test_t_scr_0013() -> None:
    """
    id: T-SCR-0013
    title: All three CLI filters and watch
    purpose: All three CLI filters and watch
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(13)


@pytest.mark.fast
def test_t_scr_0014() -> None:
    """
    id: T-SCR-0014
    title: OpenAPI publishes the case and watch routes
    purpose: OpenAPI publishes the case and watch routes
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(14)


@pytest.mark.fast
def test_t_scr_0015() -> None:
    """
    id: T-SCR-0015
    title: Forged facts and unqualified time rejected
    purpose: Forged facts and unqualified time rejected
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(15)


@pytest.mark.fast
def test_t_scr_0016() -> None:
    """
    id: T-SCR-0016
    title: Scope and intake contract enforced
    purpose: Scope and intake contract enforced
    level: fast
    requirement: P17-T08, Part 5 SCR
    input: Recorded synthetic case or validated synthetic fixture
    expected: Scoped workflow follows the recorded decisions and evidence
    risk: RSK-P-01
    capability: SCR
    """
    pair(16)
