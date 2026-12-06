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
