"""Demo-stack procedures executed by the documentation (P31-T03, P31-T04).

Every command written in the runbooks, the operations documents and the usage
guide has the form ``python -m tools.docs.stack <name>``.  Each name runs one
procedure against the in-process demo stack (the API application with the
demo ports, the kernel services and the operations tools) with the fixed demo
seed and clock, and prints a short, deterministic result.  The docs gate runs
every documented command and compares the printed lines with the lines
written under the command in the document.

All data is SYNTHETIC.  No procedure contacts the network.

Spec: Part 4 §4.8; Part 7 §7.2 section 10; Part 7 §7.6; P31-T03; P31-T04.
"""

from __future__ import annotations

import asyncio
import dataclasses
import io
import json
import sys
import tempfile
from collections.abc import Callable, Sequence
from contextlib import redirect_stdout
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from kernel.intake import ReadResult
    from kernel.ledger.records import LedgerRecord

__all__ = [
    "PROCEDURES",
    "StackError",
    "procedure",
    "run_procedure",
    "main",
]

DEMO_TENANT = "SYN-TEN-0001"
DEMO_SEED = 42


class StackError(Exception):
    """An unknown procedure or a procedure that did not reach its result."""


Procedure = Callable[[], list[str]]

#: Registered procedures, by name.
PROCEDURES: dict[str, Procedure] = {}


def procedure(name: str) -> Callable[[Procedure], Procedure]:
    """Register *func* under *name*."""

    def register(func: Procedure) -> Procedure:
        if name in PROCEDURES:
            raise StackError(f"duplicate procedure: {name}")
        PROCEDURES[name] = func
        return func

    return register


def _yes(value: bool) -> str:
    return "yes" if value else "no"


# ---------------------------------------------------------------------------
# RB-01 start and stop
# ---------------------------------------------------------------------------


@procedure("rb-01-start-stop")
def _start_stop() -> list[str]:
    from fastapi.testclient import TestClient

    from api.app import create_app

    lines: list[str] = []
    with TestClient(create_app()) as client:
        lines.append("stack: started")
        for path in ("/api/v1/health", "/api/v1/ready"):
            response = client.get(path)
            lines.append(f"GET {path}: {response.status_code}")
    lines.append("stack: stopped")
    return lines


# ---------------------------------------------------------------------------
# RB-02 deployment and rollback
# ---------------------------------------------------------------------------

_PREVIOUS = "sha256:" + "a" * 64
_CANDIDATE = "sha256:" + "b" * 64
_BROKEN = "sha256:" + "c" * 64


@procedure("rb-02-deploy-rollback")
def _deploy_rollback() -> list[str]:
    from tools.ops.canary_release import release
    from tools.ops.rollback import ReleaseError, append_decision

    def probe(digest: str) -> bool:
        return digest != _BROKEN

    with tempfile.TemporaryDirectory() as tmp:
        chain = Path(tmp) / "deployment-chain.db"
        promoted = release(chain, _PREVIOUS, _CANDIDATE, 0.0, probe)
        rolled = release(chain, _CANDIDATE, _BROKEN, 0.0, probe)
        over_budget = release(Path(tmp) / "second-chain.db", _PREVIOUS, _CANDIDATE, 1.0, probe)
        try:
            append_decision(chain, _PREVIOUS, _CANDIDATE, "PROMOTED", "CANARY_PASSED")
            stale = "accepted"
        except ReleaseError as exc:
            stale = f"refused ({exc})"
    return [
        f"release with a healthy candidate: {promoted['decision']} ({promoted['reason']})",
        f"release with a failing candidate: {rolled['decision']} ({rolled['reason']})",
        f"release over the error budget: {over_budget['decision']} ({over_budget['reason']})",
        f"release against a stale digest: {stale}",
    ]


# ---------------------------------------------------------------------------
# RB-03 key rotation
# ---------------------------------------------------------------------------


@procedure("rb-03-key-rotation")
def _key_rotation() -> list[str]:
    from kernel.crypto.keylifecycle import InMemoryKeyHistory, KeyLifecycle

    history = InMemoryKeyHistory()
    lifecycle = KeyLifecycle(history)
    old_id = lifecycle.create_key(DEMO_TENANT)
    new_id = asyncio.run(lifecycle.rotate_key(DEMO_TENANT))
    events = asyncio.run(history.list_events(DEMO_TENANT))
    return [
        f"new key differs from old key: {_yes(old_id != new_id)}",
        f"old key kept for verification: {_yes(lifecycle.get_key(old_id) is not None)}",
        f"rotation period in days: {lifecycle.rotation_days}",
        "key history events: " + ", ".join(e.event for e in events),
    ]


# ---------------------------------------------------------------------------
# RB-04 crypto-erasure
# ---------------------------------------------------------------------------


@procedure("rb-04-crypto-erasure")
def _crypto_erasure() -> list[str]:
    from kernel.crypto.envelope import EnvelopeError, EnvelopeService, InMemoryEnvelopeStore

    service = EnvelopeService(InMemoryEnvelopeStore())
    service.provision_key(DEMO_TENANT)
    asyncio.run(
        service.encrypt(tenant_id=DEMO_TENANT, payload_id="SYN-DOC-0001", plaintext=b"SYNTHETIC")
    )
    before = asyncio.run(service.decrypt(tenant_id=DEMO_TENANT, payload_id="SYN-DOC-0001"))
    erased = asyncio.run(service.erase_tenant(DEMO_TENANT))
    try:
        asyncio.run(service.decrypt(tenant_id=DEMO_TENANT, payload_id="SYN-DOC-0001"))
        after = "readable"
    except EnvelopeError:
        after = "unreadable"
    return [
        f"payload readable before erasure: {_yes(before == b'SYNTHETIC')}",
        f"payloads erased: {erased}",
        f"payload after erasure: {after}",
        f"tenant marked erased: {_yes(service.is_erased(DEMO_TENANT))}",
    ]


# ---------------------------------------------------------------------------
# RB-05 restore and RB-06 exit to a second host
# ---------------------------------------------------------------------------


def _demo_records() -> list[LedgerRecord]:
    from kernel.ledger.chain import InMemoryCaseChain
    from kernel.ledger.records import Actor

    chain = InMemoryCaseChain(DEMO_TENANT, "SYN-CASE-0042")
    actor = Actor(kind="ROLE", id="ROLE-MANAGER")

    async def build() -> list[LedgerRecord]:
        for stage, event in (
            ("Intake", "case_created"),
            ("Facts", "fact_recorded"),
            ("Rules", "rule_evaluated"),
            ("Decision", "decision_recorded"),
            ("Passport", "passport_issued"),
        ):
            await chain.append(stage, actor, event, {"label": "SYNTHETIC"})
        return list(await chain.list())

    return asyncio.run(build())


@procedure("rb-05-restore")
def _restore() -> list[str]:
    from tools.verifier import verify_records

    records = _demo_records()
    with tempfile.TemporaryDirectory() as tmp:
        backup = Path(tmp) / "ledger-backup.json"
        backup.write_text(json.dumps([r.to_dict() for r in records]), encoding="utf-8")
        restored = json.loads(backup.read_text(encoding="utf-8"))
    ok, _broken = verify_records(restored)
    altered = [dict(r) for r in restored]
    altered[2]["event_type"] = "rule_skipped"
    altered_ok, broken_at = verify_records(altered)
    return [
        f"records in the backup: {len(restored)}",
        f"restored chain verifies offline: {_yes(ok)}",
        f"altered backup verifies: {_yes(altered_ok)} (first broken record {broken_at})",
    ]


@procedure("rb-06-exit")
def _exit() -> list[str]:
    from kernel.ledger.bundle import export_bundle, verify_bundle

    records = _demo_records()
    bundle = export_bundle(records, DEMO_TENANT, "SYN-CASE-0042")
    changed = list(bundle.records)
    changed[0] = dataclasses.replace(changed[0], payload_hash="0" * 64)
    tampered = dataclasses.replace(bundle, records=changed)
    return [
        f"export bundle records: {bundle.manifest.record_count}",
        f"second host verifies the bundle: {_yes(verify_bundle(bundle))}",
        f"altered bundle verifies: {_yes(verify_bundle(tampered))}",
    ]


# ---------------------------------------------------------------------------
# RB-07 freeze and lift
# ---------------------------------------------------------------------------


@procedure("rb-07-freeze-lift")
def _freeze_lift() -> list[str]:
    from kernel.tenancy.freeze import TenantFreeze, TenantFreezeError

    freeze = TenantFreeze(tenant_id=DEMO_TENANT)
    freeze.freeze(activated_by="SYN-ADMIN")
    try:
        freeze.check_command()
        frozen = "accepted"
    except TenantFreezeError as exc:
        frozen = f"refused ({exc.problem_code})"
    freeze.unfreeze(activated_by="SYN-ADMIN")
    freeze.check_command()
    return [
        f"command while frozen: {frozen}",
        "command after lift: accepted",
    ]


# ---------------------------------------------------------------------------
# RB-08 canary and objectives
# ---------------------------------------------------------------------------


@procedure("rb-08-canary")
def _canary() -> list[str]:
    from tools.canary import CANARY_INTERVAL_SECONDS, evaluate_objectives, run_canary

    result = run_canary(DEMO_SEED)
    objectives = evaluate_objectives([result])
    lines = [
        f"canary passed: {_yes(result.passed)}",
        f"canary decision: {result.decision}",
        f"canary label: {result.label}",
        f"canary interval in seconds: {CANARY_INTERVAL_SECONDS}",
    ]
    lines.extend(
        f"objective {name}: {'met' if ok else 'missed'}" for name, ok in objectives.items()
    )
    return lines


# ---------------------------------------------------------------------------
# RB-09 incident checklist
# ---------------------------------------------------------------------------


@procedure("rb-09-incident")
def _incident() -> list[str]:
    from kernel.containment.killswitch import KillSwitch

    switch = KillSwitch("freeze_tenant")
    switch.fire(DEMO_TENANT, "SYN-OPERATOR")
    blocked = not switch.check_command("import_data")
    switch.lift("SYN-ADMIN", is_admin=True, operator_count=2)
    resumed = switch.check_command("import_data")
    return [
        f"kill switch fired, commands refused: {_yes(blocked)}",
        f"kill switch lifted, commands accepted: {_yes(resumed)}",
        f"kill switch events recorded: {len(switch.event_log)}",
    ]


# ---------------------------------------------------------------------------
# RB-10 limits and budgets
# ---------------------------------------------------------------------------


@procedure("rb-10-limits-budgets")
def _limits_budgets() -> list[str]:
    from kernel.budget import BudgetBreach, BudgetGovernor
    from kernel.config import CaseBudgetConfig

    governor = BudgetGovernor(CaseBudgetConfig(max_model_calls=3))
    for _ in range(3):
        governor.record_model_call(0)
    try:
        governor.record_model_call(0)
        breach = "none"
    except BudgetBreach as exc:
        breach = exc.limit_name
    defaults = CaseBudgetConfig()
    return [
        f"default model calls per case: {defaults.max_model_calls}",
        f"default tokens per case: {defaults.max_tokens}",
        f"default wall time per case in seconds: {defaults.max_wall_time_seconds}",
        f"default tool calls per case: {defaults.max_tool_calls}",
        f"default workflow steps per case: {defaults.max_workflow_steps}",
        "model calls allowed by the rehearsal budget: 3",
        f"fourth model call: refused ({breach})",
    ]


# ---------------------------------------------------------------------------
# Usage guide worked examples (P31-T04)
# ---------------------------------------------------------------------------


class _Demo:
    """The API application with demo ports and SYNTHETIC principals."""

    ROLES = {
        "operator": ("SYN-OPERATOR-0001", "operator", DEMO_TENANT),
        "reviewer": ("SYN-REVIEWER-0001", "reviewer", DEMO_TENANT),
        "administrator": ("SYN-ADMIN-0001", "administrator", DEMO_TENANT),
        "foreign": ("SYN-VIEWER-0002", "viewer", "SYN-TEN-0002"),
    }

    def __init__(self) -> None:
        from fastapi.testclient import TestClient

        from api.app import AppPorts, create_app
        from capabilities.k14.demo import create_demo
        from kernel.auth.tokens import InMemoryTokenStore, TokenService

        store = InMemoryTokenStore()
        tokens = TokenService(store)
        self._tokens: dict[str, str] = {}
        for key, (principal_id, role, tenant) in self.ROLES.items():
            token, record = tokens.create_token(
                principal_id=principal_id,
                role=role,  # type: ignore[arg-type]
                tenant_id=tenant,
                expires_at="9999-01-01T00:00:00Z",
            )
            asyncio.run(store.store(record))
            self._tokens[key] = token
        app = create_app(AppPorts(tokens=tokens, intake=create_demo(_TextReader())))
        self.client = TestClient(app)

    def headers(self, who: str, **extra: str) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._tokens[who]}", **extra}

    def get(self, path: str, who: str = "operator", **params: object) -> object:
        return self.client.get(path, headers=self.headers(who), params=params or None)

    def post(self, path: str, body: object, who: str = "operator", **extra: str) -> object:
        return self.client.post(path, headers=self.headers(who, **extra), json=body)

    def intake(self, case_id: str) -> object:
        import base64

        from capabilities.k14.demo import DOCUMENTS

        facts = {
            "case_id": case_id,
            "documents": [
                {
                    "filename": doc.filename,
                    "document_type": doc.document_type,
                    "content_base64": base64.b64encode(doc.payload).decode(),
                    "parallel_group": doc.parallel_group,
                }
                for doc in DOCUMENTS
            ],
        }
        return self.post("/api/v1/capabilities/K14/invoke", {"facts": facts})


class _TextReader:
    """Demo document reader: SYNTHETIC documents are plain UTF-8 text."""

    async def read(self, payload: bytes, media_type: str) -> ReadResult:
        from kernel.intake import ReadResult, TextSegment

        return ReadResult(media_type, (TextSegment(0, payload.decode()),))


def _status(response: object) -> int:
    return int(response.status_code)  # type: ignore[attr-defined]


def _body(response: object) -> dict[str, object]:
    data = response.json()  # type: ignore[attr-defined]
    return data if isinstance(data, dict) else {"items": data}


def _items(body: dict[str, object], key: str) -> list[dict[str, object]]:
    value = body.get(key, [])
    return [i for i in value if isinstance(i, dict)] if isinstance(value, list) else []


def _case_id_shape(case_id: object) -> str:
    text = str(case_id)
    ok = text.startswith("SYN-CASE-") and len(text) == len("SYN-CASE-") + 32
    return "SYN-CASE- followed by 32 hex digits" if ok else text


# Operator ------------------------------------------------------------------


@procedure("g-op-01-board")
def _g_op_01() -> list[str]:
    from fastapi.testclient import TestClient

    from views.app import create_view_app

    with TestClient(create_view_app(is_synthetic=True)) as views:
        board = views.get("/")
    demo = _Demo()
    listing = _body(demo.get("/api/v1/cases", page=1, page_size=10))
    items = listing.get("items", [])
    first = items[0] if isinstance(items, list) and items else {}
    return [
        f"GET / (board view): {board.status_code}",
        f"SYNTHETIC banner on the board: {_yes('SYNTHETIC' in board.text)}",
        f"advisory footer on the board: {_yes('advisory pre-checks' in board.text)}",
        f"GET /api/v1/cases: {len(items) if isinstance(items, list) else 0} case on page 1",
        f"first case label: {first.get('label') if isinstance(first, dict) else ''}",
    ]


@procedure("g-op-02-create-case")
def _g_op_02() -> list[str]:
    demo = _Demo()
    body = {"idempotency_key": "SYN-IDEM-0001"}
    created = demo.post("/api/v1/cases", body)
    again = demo.post("/api/v1/cases", body)
    case = _body(created)
    ingest = demo.post(
        "/api/v1/documents/ingest",
        {"case_id": case["case_id"], "doc_type": "invoice", "idempotency_key": "SYN-IDEM-0002"},
    )
    same = _body(again)["case_id"] == case["case_id"]
    return [
        f"POST /api/v1/cases: {_status(created)} state {case['state']} label {case['label']}",
        f"case id: {_case_id_shape(case['case_id'])}",
        f"repeated request returns the same case: {_yes(same)}",
        f"POST /api/v1/documents/ingest: {_status(ingest)} state {_body(ingest)['state']}",
    ]


@procedure("g-op-03-extraction")
def _g_op_03() -> list[str]:
    demo = _Demo()
    case_id = str(
        _body(demo.post("/api/v1/cases", {"idempotency_key": "SYN-IDEM-0003"}))["case_id"]
    )
    invoked = _body(demo.intake(case_id))
    result = _body(demo.get("/api/v1/capabilities/F01/result", case_id=case_id))
    evidence = _body(demo.get("/api/v1/capabilities/K14/evidence", case_id=case_id))
    records = evidence.get("records", [])
    return [
        f"K14 bilingual intake: {invoked['status']} label {invoked['label']}",
        f"F01 consistency decision: {result['decision']}",
        "F01 reason codes: " + ", ".join(str(c) for c in result["reason_codes"]),  # type: ignore[attr-defined]
        f"K14 evidence records: {len(records) if isinstance(records, list) else 0}",
    ]


@procedure("g-op-04-unblock")
def _g_op_04() -> list[str]:
    from kernel.lib.unblock import Requirement, RequirementKind, open_items, requirements_for
    from kernel.types.decision import DecisionValue

    document = Requirement(RequirementKind.FACT, "SYN-invoice-number")
    fact = Requirement(RequirementKind.VERIFICATION, "SYN-consignee-name")
    rules = {
        "SYN.HOLD.MISSING_INVOICE": ((document,),),
        "SYN.HOLD.EMPTY_CONSIGNEE": ((fact,), (document,)),
    }
    items = requirements_for(
        DecisionValue.HOLD, ["SYN.HOLD.MISSING_INVOICE", "SYN.HOLD.EMPTY_CONSIGNEE"], rules
    )
    listed = open_items(items)
    lines = [f"open items for HOLD: {len(listed)}"]
    for item in items:
        lines.append(
            f"provide {item.requirement.kind} {item.requirement.name} for "
            + ", ".join(item.reasons)
        )
    lines.append(f"open items for ALLOW: {len(requirements_for(DecisionValue.ALLOW, [], rules))}")
    return lines


@procedure("g-op-05-quarantine")
def _g_op_05() -> list[str]:
    from kernel.containment.killswitch import KillSwitch

    switch = KillSwitch("pause_case")
    switch.fire("SYN-CASE-0046", "SYN-OPERATOR-0001")
    paused = not switch.check_command("execute_step")
    switch.lift("SYN-ADMIN-0001", is_admin=True)
    released = switch.check_command("execute_step")
    demo = _Demo()
    autonomy = _body(demo.get("/api/v1/autonomy", who="administrator"))
    return [
        f"quarantined case refuses workflow steps: {_yes(paused)}",
        f"steps accepted after release by the administrator: {_yes(released)}",
        f"GET /api/v1/autonomy quarantine list entries: {len(autonomy['quarantine_list'])}",  # type: ignore[arg-type]
    ]


@procedure("g-op-06-tenant-report")
def _g_op_06() -> list[str]:
    demo = _Demo()
    own = _body(demo.get("/api/v1/cases", page=1, page_size=50))
    foreign = demo.get("/api/v1/cases", who="foreign", page=1, page_size=50)
    tenants = {str(i.get("tenant_id")) for i in _items(own, "items")}
    seen = _items(_body(foreign), "items") if _status(foreign) == 200 else []
    leaked = [i for i in seen if i.get("tenant_id") == DEMO_TENANT]
    return [
        "tenants in the operator's report: " + ", ".join(sorted(tenants)),
        f"cases of tenant SYN-TEN-0001 in the report of tenant SYN-TEN-0002: {len(leaked)}",
    ]


@procedure("g-op-07-bundle")
def _g_op_07() -> list[str]:
    from kernel.ledger.bundle import export_bundle, verify_bundle

    bundle = export_bundle(_demo_records(), DEMO_TENANT, "SYN-CASE-0042")
    return [
        f"bundle case: {bundle.manifest.case_id}",
        f"bundle records: {bundle.manifest.record_count}",
        f"root hash length: {len(bundle.manifest.root_hash)} hex digits",
        f"bundle verifies: {_yes(verify_bundle(bundle))}",
    ]


# Reviewer ------------------------------------------------------------------

_PROPOSAL = {"case_id": "SYN-CASE-0044", "action": "release", "label": "SYNTHETIC"}


@procedure("g-rv-01-queue")
def _g_rv_01() -> list[str]:
    demo = _Demo()
    queue = demo.get("/api/v1/gate/queue", who="reviewer")
    body = _body(queue)
    return [
        f"GET /api/v1/gate/queue as reviewer: {_status(queue)}",
        "queue order: " + ", ".join(str(k) for k in body["order"]),  # type: ignore[attr-defined]
        f"items waiting: {len(body['queue'])}",  # type: ignore[arg-type]
    ]


@procedure("g-rv-02-approve-reject")
def _g_rv_02() -> list[str]:
    from kernel.humangate import HumanGate, HumanGateError, _hash_proposal

    gate = HumanGate("SYN-CASE-0044")
    exact = _hash_proposal(_PROPOSAL)
    changed = {**_PROPOSAL, "action": "release-all"}
    try:
        gate.approve(changed, exact, "SYN-REVIEWER-0001", "reviewer", "HOLD")
        mismatch = "accepted"
    except HumanGateError:
        mismatch = "refused"
    approval = gate.approve(_PROPOSAL, exact, "SYN-REVIEWER-0001", "reviewer", "HOLD")
    second = HumanGate("SYN-CASE-0044")
    try:
        second.reject(exact, "SYN-REVIEWER-0001", "reviewer", "HOLD", "")
        empty = "accepted"
    except HumanGateError:
        empty = "refused"
    rejection = second.reject(exact, "SYN-REVIEWER-0001", "reviewer", "HOLD", "SYNTHETIC reason")
    return [
        f"approval of a changed proposal: {mismatch}",
        f"approval with the exact proposal hash: {approval.outcome}",
        f"rejection without justification: {empty}",
        f"rejection with justification: {rejection.outcome}",
    ]


@procedure("g-rv-03-override")
def _g_rv_03() -> list[str]:
    from kernel.humangate import HumanGate, HumanGateError, _hash_proposal

    exact = _hash_proposal(_PROPOSAL)
    results: list[str] = []
    for label, second in (
        ("no second reviewer", ""),
        ("the same reviewer twice", "SYN-REVIEWER-0001"),
    ):
        try:
            HumanGate("SYN-CASE-0044").override(
                exact,
                "SYN-REVIEWER-0001",
                "reviewer",
                "ESCALATE",
                "SYNTHETIC reason",
                second,
                "reviewer",
            )
            results.append(f"override with {label}: accepted")
        except HumanGateError:
            results.append(f"override with {label}: refused")
    record = HumanGate("SYN-CASE-0044").override(
        exact,
        "SYN-REVIEWER-0001",
        "reviewer",
        "ESCALATE",
        "SYNTHETIC reason",
        "SYN-REVIEWER-0002",
        "reviewer",
    )
    results.append(f"override with a second, different reviewer: {record.outcome}")
    return results


@procedure("g-rv-04-evidence")
def _g_rv_04() -> list[str]:
    demo = _Demo()
    case_id = str(
        _body(demo.post("/api/v1/cases", {"idempotency_key": "SYN-IDEM-0004"}))["case_id"]
    )
    demo.intake(case_id)
    evidence = _body(demo.get("/api/v1/capabilities/K14/evidence", case_id=case_id))
    timeline = _body(demo.get(f"/api/v1/cases/{case_id}/timeline", who="reviewer"))
    records = evidence["records"]
    first = records[0] if isinstance(records, list) and records else {}
    stages = sorted({str(r.get("stage")) for r in _items(timeline, "records")})
    return [
        f"evidence records: {len(records) if isinstance(records, list) else 0}",
        "evidence fields: " + ", ".join(sorted(first)) if isinstance(first, dict) else "",
        "timeline stages: " + ", ".join(stages),
    ]


@procedure("g-rv-05-verify-passport")
def _g_rv_05() -> list[str]:
    from kernel.skeleton import run_skeleton
    from tools.verifier import verify_records

    result = run_skeleton(DEMO_SEED)
    records = [r.to_dict() for r in result.records]
    ok, _ = verify_records(records)
    altered = [dict(r) for r in records]
    altered[0]["stage"] = "Changed"
    altered_ok, broken = verify_records(altered)
    return [
        f"Passport records: {len(records)}",
        f"standalone verifier on the Passport records: {'pass' if ok else 'fail'}",
        f"standalone verifier on an altered copy: {'pass' if altered_ok else 'fail'} "
        f"at record {broken}",
    ]


@procedure("g-rv-06-reviewer-only")
def _g_rv_06() -> list[str]:
    demo = _Demo()
    path = "/api/v1/cases/SYN-CASE-0045/capabilities/K01/evaluations/SYN-EVAL-0001/match-details"
    operator = demo.get(path)
    reviewer = demo.get(path, who="reviewer")
    return [
        f"K01 match details as operator: {_status(operator)} {_body(operator)['detail']}",
        f"K01 match details as reviewer: {_status(reviewer)} (role accepted; no such evaluation)",
    ]


@procedure("g-rv-07-simulation")
def _g_rv_07() -> list[str]:
    from kernel.ledger.chain import InMemoryCaseChain
    from kernel.simulation import Simulation, SimulationInput, WriteAttemptError

    simulation = Simulation(SimulationInput(tenant_id=DEMO_TENANT, case_id="SYN-CASE-0042"))
    real = InMemoryCaseChain(DEMO_TENANT, "SYN-CASE-0042")
    simulation.guard_real_chain(real)
    result = asyncio.run(simulation.run())
    try:
        asyncio.run(simulation._check_write(real))
        write = "accepted"
    except WriteAttemptError:
        write = "refused"
    return [
        f"simulation label: {result.label}",
        f"simulated outcome: {result.outcome}",
        f"simulation result is a Decision: {_yes(result.is_decision)}",
        f"write to the real case chain: {write}",
        f"records on the real case chain: {len(asyncio.run(real.list()))}",
    ]


# Integrator ----------------------------------------------------------------


@procedure("g-in-01-auth")
def _g_in_01() -> list[str]:
    demo = _Demo()
    anonymous = demo.client.get("/api/v1/capabilities")
    case_id = str(
        _body(demo.post("/api/v1/cases", {"idempotency_key": "SYN-IDEM-0011"}))["case_id"]
    )
    demo.intake(case_id)
    foreign = demo.get("/api/v1/capabilities/K14/result", who="foreign", case_id=case_id)
    missing = demo.get("/api/v1/capabilities/K14/result", who="foreign", case_id="SYN-CASE-UNKNOWN")
    return [
        f"request without credential: {_status(anonymous)} {_body(anonymous)['detail']}",
        f"foreign tenant reads the case: {_status(foreign)}",
        f"foreign and missing case give the same body: {_yes(_body(foreign) == _body(missing))}",
    ]


@procedure("g-in-02-uniform-route")
def _g_in_02() -> list[str]:
    demo = _Demo()
    case_id = str(
        _body(demo.post("/api/v1/cases", {"idempotency_key": "SYN-IDEM-0012"}))["case_id"]
    )
    invoked = demo.intake(case_id)
    status = demo.get("/api/v1/capabilities/F01/status")
    result = demo.get("/api/v1/capabilities/F01/result", case_id=case_id)
    return [
        f"POST /api/v1/capabilities/K14/invoke: {_status(invoked)} {_body(invoked)['status']}",
        f"GET /api/v1/capabilities/F01/status: {_status(status)}",
        f"GET /api/v1/capabilities/F01/result: {_status(result)} {_body(result)['decision']}",
    ]


@procedure("g-in-03-idempotency")
def _g_in_03() -> list[str]:
    demo = _Demo()
    first = _body(demo.post("/api/v1/cases", {"idempotency_key": "SYN-IDEM-0013"}))
    retry = _body(demo.post("/api/v1/cases", {"idempotency_key": "SYN-IDEM-0013"}))
    other = _body(demo.post("/api/v1/cases", {"idempotency_key": "SYN-IDEM-0014"}))
    same = first["case_id"] == retry["case_id"]
    return [
        f"retry with the same key returns the same case: {_yes(same)}",
        f"a new key creates a new case: {_yes(first['case_id'] != other['case_id'])}",
    ]


@procedure("g-in-04-pagination")
def _g_in_04() -> list[str]:
    demo = _Demo()
    page = _body(demo.get("/api/v1/cases", page=1, page_size=2))
    return [
        "page fields: " + ", ".join(sorted(page)),
        f"page {page['page']}, page size {page['page_size']}",
    ]


@procedure("g-in-05-status-vocabulary")
def _g_in_05() -> list[str]:
    from capabilities.l02 import Status
    from kernel.types.decision import DecisionValue

    return [
        "Decision values: " + ", ".join(v.name for v in DecisionValue),
        "advisory statuses of L02: " + ", ".join(v.value for v in Status),
    ]


@procedure("g-in-06-problem-details")
def _g_in_06() -> list[str]:
    demo = _Demo()
    response = demo.post(
        "/api/v1/cases/SYN-CASE-UNKNOWN/capabilities/F03/evaluations",
        {"facts": {}},
        **{"idempotency-key": "SYN-IDEM-0016"},
    )
    body = _body(response)
    return [
        f"status: {_status(response)}",
        f"media type: {response.headers['content-type']}",  # type: ignore[attr-defined]
        "problem fields: " + ", ".join(sorted(body)),
        f"title: {body['title']}",
    ]


@procedure("g-in-07-feeds")
def _g_in_07() -> list[str]:
    from datetime import UTC, datetime, timedelta

    from kernel.lib.feeds import FeedEnvelope, FeedPolicy, content_hash, validate_feed

    now = datetime(2026, 1, 15, tzinfo=UTC)
    rows = ({"amount": "2.00"},)

    def valid(row: object) -> bool:
        return isinstance(row, dict) and set(row) == {"amount"}

    policy = FeedPolicy(
        DEMO_TENANT, "SYN-SRC-FEED", "SYNTHETIC", "SYNTHETIC_COST", 1, timedelta(days=1), valid
    )

    def envelope(tenant: str, as_of: datetime) -> FeedEnvelope:
        return FeedEnvelope(
            tenant_id=tenant,
            source_id=policy.source_id,
            label=policy.label,
            feed_type=policy.feed_type,
            schema_version=policy.schema_version,
            batch_id="SYN-BATCH-0001",
            as_of=as_of,
            effective_from=now - timedelta(days=1),
            effective_until=now + timedelta(days=1),
            record_count=len(rows),
            content_hash=content_hash(rows),
            origin="TENANT_SUPPLIED",
        )

    def outcome(env: FeedEnvelope) -> str:
        return str(validate_feed(env, rows, tenant_id=DEMO_TENANT, at=now, policy=policy).status)

    recent = now - timedelta(hours=1)
    old = now - timedelta(days=3)
    return [
        f"current batch of the tenant: {outcome(envelope(DEMO_TENANT, recent))}",
        f"batch older than the maximum age: {outcome(envelope(DEMO_TENANT, old))}",
        f"batch naming another tenant: {outcome(envelope('SYN-TEN-0002', recent))}",
    ]


@procedure("g-in-08-openapi")
def _g_in_08() -> list[str]:
    demo = _Demo()
    document = _body(demo.client.get("/api/v1/openapi.json"))
    info = document["info"]
    paths = document["paths"]
    operations = sum(len(ops) for ops in paths.values()) if isinstance(paths, dict) else 0
    return [
        f"OpenAPI version: {document['openapi']}",
        f"title: {info['title']}",  # type: ignore[index]
        f"operations documented: {operations}",
    ]


@procedure("g-in-09-offline-bundle")
def _g_in_09() -> list[str]:
    from kernel.ledger.bundle import export_bundle
    from tools.verifier import verify_records, verify_tree

    bundle = export_bundle(_demo_records(), DEMO_TENANT, "SYN-CASE-0042")
    records = [r.to_dict() for r in bundle.records]
    ok, _ = verify_records(records)
    hashes = [str(r["record_hash"]) for r in records]
    root = bundle.manifest.root_hash
    return [
        f"records verify offline: {_yes(ok)}",
        f"Merkle root equals the manifest root: {_yes(verify_tree(hashes, root))}",
        f"root check with one record removed: {_yes(verify_tree(hashes[:-1], root))}",
    ]


# Pack author ---------------------------------------------------------------


def _synthetic_pack() -> dict[str, object]:
    return {
        "tenant_id": DEMO_TENANT,
        "schema_version": 1,
        "pack_id": "SYN-PACK-0001",
        "version": "1.0.0",
        "valid_from": "2026-01-01T00:00:00Z",
        "valid_to": "2026-12-31T23:59:59Z",
        "jurisdiction": "AE",
        "languages": ["en"],
        "sources": ["SYN-SRC-0001"],
        "declared_label": "SYNTHETIC",
        "rules": [
            {
                "id": "SYN-RULE-0001",
                "version": "1.0.0",
                "condition": {
                    "type": "eq",
                    "left": {"type": "field", "name": "consignee_name"},
                    "right": {"type": "string", "value": ""},
                },
                "outcome": "HOLD",
                "reason_code": "SYN.HOLD.EMPTY_CONSIGNEE",
                "citation_source_id": "SYN-SRC-0001",
                "citation_locator": "section 1",
                "valid_from": "2026-01-01T00:00:00Z",
                "valid_to": "2026-12-31T23:59:59Z",
                "label": "SYNTHETIC",
            }
        ],
    }


_FIXTURES = [
    {"rule_id": "SYN-RULE-0001", "fires": True, "facts": {"consignee_name": ""}},
    {"rule_id": "SYN-RULE-0001", "fires": False, "facts": {"consignee_name": "SYN-CONSIGNEE"}},
]


def _packkit(*args: str) -> list[str]:
    from tools import packkit

    sink = io.StringIO()
    old_argv = sys.argv
    sys.argv = ["pack", *args]
    try:
        with redirect_stdout(sink):
            code = packkit.main()
    finally:
        sys.argv = old_argv
    return [*sink.getvalue().splitlines(), f"exit code: {code}"]


def _with_pack(
    func: Callable[[Path], list[str]],
    pack: dict[str, object] | None = None,
    fixtures: list[dict[str, object]] | None = None,
) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "SYN-PACK-0001"
        root.mkdir()
        (root / "pack.json").write_text(json.dumps(pack or _synthetic_pack()), encoding="utf-8")
        (root / "fixtures.json").write_text(
            json.dumps(_FIXTURES if fixtures is None else fixtures), encoding="utf-8"
        )
        return [line.replace(tmp, "<work>") for line in func(root)]


@procedure("g-pa-01-pack-is-data")
def _g_pa_01() -> list[str]:
    from kernel.rules.validator import validate_pack

    pack = _synthetic_pack()
    validate_pack(pack)
    rules = pack["rules"]
    return [
        f"pack {pack['pack_id']} version {pack['version']} validates as data",
        f"rules: {len(rules) if isinstance(rules, list) else 0}",
        f"declared label: {pack['declared_label']}",
    ]


@procedure("g-pa-02-sources-labels")
def _g_pa_02() -> list[str]:
    from kernel.rules.validator import ValidationError, validate_pack

    pack = {**_synthetic_pack(), "declared_label": "OFFICIAL"}
    try:
        validate_pack(pack, source_labels={"SYN-SRC-0001": "SYNTHETIC"})
        stronger = "accepted"
    except ValidationError as exc:
        stronger = f"refused ({exc.code})"
    validate_pack(_synthetic_pack(), source_labels={"SYN-SRC-0001": "SYNTHETIC"})
    return [
        f"declared label OFFICIAL over a SYNTHETIC source: {stronger}",
        "declared label SYNTHETIC over a SYNTHETIC source: accepted",
    ]


@procedure("g-pa-03-citations-windows")
def _g_pa_03() -> list[str]:
    from kernel.rules.validator import ValidationError, validate_pack

    lines: list[str] = []
    for field_name in ("citation_source_id", "valid_to"):
        pack = _synthetic_pack()
        rule = dict(pack["rules"][0])  # type: ignore[index]
        del rule[field_name]
        pack["rules"] = [rule]
        try:
            validate_pack(pack)
            lines.append(f"rule without {field_name}: accepted")
        except ValidationError as exc:
            lines.append(f"rule without {field_name}: refused ({exc.code})")
    return lines


@procedure("g-pa-04-fixtures")
def _g_pa_04() -> list[str]:
    from contextlib import redirect_stderr

    def check(root: Path) -> list[str]:
        errors = io.StringIO()
        with redirect_stderr(errors):
            out = _packkit("check", str(root))
        return [*errors.getvalue().splitlines(), *out]

    return [
        "with a firing and a non-firing fixture:",
        *_with_pack(check),
        "with the firing fixture only:",
        *_with_pack(check, fixtures=_FIXTURES[:1]),
    ]


@procedure("g-pa-05-check-explain")
def _g_pa_05() -> list[str]:
    return _with_pack(lambda root: _packkit("explain", str(root), "SYN-RULE-0001"))


@procedure("g-pa-06-diff-simulate")
def _g_pa_06() -> list[str]:
    def run(root: Path) -> list[str]:
        return [*_packkit("diff", str(root), str(root)), *_packkit("simulate", str(root))]

    return _with_pack(run)


@procedure("g-pa-07-provenance")
def _g_pa_07() -> list[str]:
    def run(root: Path) -> list[str]:
        out = _packkit("provenance", str(root))
        written = (root / "PROVENANCE.json").is_file()
        return [out[0], f"PROVENANCE.json present: {_yes(written)}", out[-1]]

    return _with_pack(run)


@procedure("g-pa-08-label-ceiling")
def _g_pa_08() -> list[str]:
    from kernel.types.label import is_allow_eligible, weakest_of

    return [
        "pack label over OFFICIAL and SYNTHETIC sources: " + weakest_of("OFFICIAL", "SYNTHETIC"),
        "pack label over OFFICIAL and DERIVED sources: " + weakest_of("OFFICIAL", "DERIVED"),
        f"SYNTHETIC label can support an ALLOW: {_yes(is_allow_eligible('SYNTHETIC'))}",
        f"OFFICIAL label can support an ALLOW: {_yes(is_allow_eligible('OFFICIAL'))}",
    ]


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------


def run_procedure(name: str) -> list[str]:
    """Run the procedure *name* and return its printed lines."""
    func = PROCEDURES.get(name)
    if func is None:
        raise StackError(f"unknown procedure: {name}")
    sink = io.StringIO()
    with redirect_stdout(sink):
        lines = func()
    return lines


def main(argv: Sequence[str] | None = None) -> int:
    """Run one procedure and print its result lines."""
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: python -m tools.docs.stack <procedure>", file=sys.stderr)
        return 2
    try:
        lines = run_procedure(args[0])
    except StackError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
