"""Tests for the orchestrator shadow execution monitor (ELEV-12 Item 9).

Test IDs: T-ORC-0091 to T-ORC-0098.
Covers: the production path stays unchanged with no shadow attached; a
clean run under the shadow reports no divergence; each shadow contract
(status DONE, step identity, state target) reports an injected divergence;
a divergence forces ABSTAIN and is written to the ledger as Evidence once;
the chain stays structurally sound with shadow evidence present.

Spec: ELEV-12 Item 9; Part 3 §3.9.
"""

from __future__ import annotations

import asyncio

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.records import Actor, compute_payload_hash
from kernel.ledger.verify import verify_structural
from kernel.orchestrator import (
    Manager,
    StepResult,
    StepStatus,
    WorkflowDAG,
    WorkflowStep,
)
from kernel.orchestrator.shadow import (
    SHADOW_RECORD_TYPE,
    ShadowDivergence,
    ShadowMonitor,
)

_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")


def _step(step_id: str, role: str, target_state: str) -> WorkflowStep:
    return WorkflowStep(step_id=step_id, role=role, target_state=target_state)


def _manager() -> Manager:
    steps = [
        _step("s-intake", "ROLE-INTAKE", "INGESTED"),
        _step("s-extract", "ROLE-INTAKE", "EXTRACTED"),
    ]
    return Manager(WorkflowDAG(steps=steps, edges=[]))


def _chain() -> InMemoryCaseChain:
    return InMemoryCaseChain("tenant-a", "case-shadow")


# ---------------------------------------------------------------------------
# T-ORC-0091
# ---------------------------------------------------------------------------
# id: T-ORC-0091
# title: test_T_ORC_0091_shadow_disabled_path_unchanged
# purpose: the production path stays unchanged with no shadow attached
# level: fast
# requirement: ELEV-12-I09
# input: two managers over the same steps, one with a shadow attached
# expected: both produce the same step log; a fresh manager has no shadow
# risk: the shadow hook changes the execution path for existing callers
# capability: orchestration
@pytest.mark.fast
def test_T_ORC_0091_shadow_disabled_path_unchanged() -> None:
    """T-ORC-0091: no attached shadow keeps the production path unchanged."""
    plain = _manager()
    shadowed = _manager()
    assert plain.shadow is None
    shadowed.shadow = ShadowMonitor()
    steps = [
        (_step("s-intake", "ROLE-INTAKE", "INGESTED"), "k1"),
        (_step("s-extract", "ROLE-INTAKE", "EXTRACTED"), "k2"),
    ]
    plain_results = plain.run(steps=steps)
    shadow_results = shadowed.run(
        steps=[
            (_step("s-intake", "ROLE-INTAKE", "INGESTED"), "k1"),
            (_step("s-extract", "ROLE-INTAKE", "EXTRACTED"), "k2"),
        ]
    )
    assert [(r.step_id, r.status) for r in plain_results] == [
        (r.step_id, r.status) for r in shadow_results
    ]
    assert plain.current_state == shadowed.current_state == "EXTRACTED"


# ---------------------------------------------------------------------------
# T-ORC-0092
# ---------------------------------------------------------------------------
# id: T-ORC-0092
# title: test_T_ORC_0092_clean_run_reports_no_divergence
# purpose: a clean run under the shadow reports no divergence
# level: fast
# requirement: ELEV-12-I09
# input: a manager with an attached shadow executing valid steps
# expected: no divergence is recorded and no decision is forced
# risk: the shadow path flags legitimate execution as divergent
# capability: orchestration
@pytest.mark.fast
def test_T_ORC_0092_clean_run_reports_no_divergence() -> None:
    """T-ORC-0092: a clean run reports no divergence."""
    manager = _manager()
    monitor = ShadowMonitor()
    manager.shadow = monitor
    steps = [
        (_step("s-intake", "ROLE-INTAKE", "INGESTED"), "k1"),
        (_step("s-extract", "ROLE-INTAKE", "EXTRACTED"), "k2"),
    ]
    manager.run(steps=steps)
    assert monitor.divergences == []
    assert monitor.forced_decision == ""


# ---------------------------------------------------------------------------
# T-ORC-0093
# ---------------------------------------------------------------------------
# id: T-ORC-0093
# title: test_T_ORC_0093_status_contract_reports_divergence
# purpose: the status contract reports a completed step that is not DONE
# level: fast
# requirement: ELEV-12-I09
# input: an observed step result carrying status FAILED
# expected: a status-done divergence is recorded and ABSTAIN is forced
# risk: a failed step passes the shadow path as a completed step
# capability: orchestration
@pytest.mark.fast
def test_T_ORC_0093_status_contract_reports_divergence() -> None:
    """T-ORC-0093: a non-DONE result diverges on the status contract."""
    monitor = ShadowMonitor()
    step = _step("s-intake", "ROLE-INTAKE", "INGESTED")
    result = StepResult(
        step_id="s-intake",
        role="ROLE-INTAKE",
        status=StepStatus.FAILED,
        idempotency_key="k1",
    )
    divergence = monitor.observe(step=step, result=result, current_state="INGESTED")
    assert divergence is not None
    assert divergence.contract == "status-done"
    assert divergence.expected == StepStatus.DONE
    assert divergence.observed == StepStatus.FAILED
    assert monitor.forced_decision == "ABSTAIN"


# ---------------------------------------------------------------------------
# T-ORC-0094
# ---------------------------------------------------------------------------
# id: T-ORC-0094
# title: test_T_ORC_0094_identity_contract_reports_divergence
# purpose: the identity contract reports a result naming another step
# level: fast
# requirement: ELEV-12-I09
# input: an observed step result naming a different step id
# expected: a step-identity divergence is recorded and ABSTAIN is forced
# risk: a result is attributed to a step that did not produce it
# capability: orchestration
@pytest.mark.fast
def test_T_ORC_0094_identity_contract_reports_divergence() -> None:
    """T-ORC-0094: a mismatched step identity diverges."""
    monitor = ShadowMonitor()
    step = _step("s-intake", "ROLE-INTAKE", "INGESTED")
    result = StepResult(
        step_id="s-other",
        role="ROLE-INTAKE",
        status=StepStatus.DONE,
        idempotency_key="k1",
    )
    divergence = monitor.observe(step=step, result=result, current_state="INGESTED")
    assert divergence is not None
    assert divergence.contract == "step-identity"
    assert divergence.expected == "s-intake:ROLE-INTAKE"
    assert divergence.observed == "s-other:ROLE-INTAKE"
    assert monitor.forced_decision == "ABSTAIN"


# ---------------------------------------------------------------------------
# T-ORC-0095
# ---------------------------------------------------------------------------
# id: T-ORC-0095
# title: test_T_ORC_0095_state_contract_reports_divergence
# purpose: the state contract reports a post-step state off the target
# level: fast
# requirement: ELEV-12-I09
# input: an observed step with current state EVALUATED but target EXTRACTED
# expected: a state-target divergence is recorded and ABSTAIN is forced
# risk: the case state drifts from the declared workflow target
# capability: orchestration
@pytest.mark.fast
def test_T_ORC_0095_state_contract_reports_divergence() -> None:
    """T-ORC-0095: a post-step state off the target diverges."""
    monitor = ShadowMonitor()
    step = _step("s-extract", "ROLE-INTAKE", "EXTRACTED")
    result = StepResult(
        step_id="s-extract",
        role="ROLE-INTAKE",
        status=StepStatus.DONE,
        idempotency_key="k2",
    )
    divergence = monitor.observe(step=step, result=result, current_state="EVALUATED")
    assert divergence is not None
    assert divergence.contract == "state-target"
    assert divergence.expected == "EXTRACTED"
    assert divergence.observed == "EVALUATED"
    assert monitor.forced_decision == "ABSTAIN"


# ---------------------------------------------------------------------------
# T-ORC-0096
# ---------------------------------------------------------------------------
# id: T-ORC-0096
# title: test_T_ORC_0096_divergence_written_as_evidence_once
# purpose: an observed divergence is written to the ledger as Evidence once
# level: fast
# requirement: ELEV-12-I09
# input: a monitor with one recorded divergence and a case chain
# expected: one shadow-divergence record with the divergence payload is
#           appended; a second write call appends nothing
# risk: divergence evidence is lost or duplicated on the chain
# capability: orchestration
@pytest.mark.fast
def test_T_ORC_0096_divergence_written_as_evidence_once() -> None:
    """T-ORC-0096: a divergence is ledgered as Evidence exactly once."""

    async def _run() -> tuple[InMemoryCaseChain, int, int]:
        chain = _chain()
        monitor = ShadowMonitor()
        result = StepResult(
            step_id="s-intake",
            role="ROLE-INTAKE",
            status=StepStatus.FAILED,
            idempotency_key="k1",
        )
        monitor.observe(
            step=_step("s-intake", "ROLE-INTAKE", "INGESTED"),
            result=result,
            current_state="INGESTED",
        )
        first = await monitor.write_evidence(chain)
        second = await monitor.write_evidence(chain)
        return chain, first, second

    chain, first, second = asyncio.run(_run())
    assert first == 1
    assert second == 0
    records = asyncio.run(chain.list())
    divergences = [r for r in records if r.record_type == SHADOW_RECORD_TYPE]
    assert len(divergences) == 1
    divergence = ShadowDivergence(
        step_id="s-intake",
        contract="status-done",
        expected="DONE",
        observed="FAILED",
    )
    assert divergences[0].payload_hash == compute_payload_hash(divergence.to_payload())
    assert divergences[0].actor.kind == "SYSTEM"


# ---------------------------------------------------------------------------
# T-ORC-0097
# ---------------------------------------------------------------------------
# id: T-ORC-0097
# title: test_T_ORC_0097_shadow_evidence_keeps_chain_sound
# purpose: shadow evidence appended on divergence keeps the chain sound
# level: fast
# requirement: ELEV-12-I09
# input: a chain carrying one shadow-divergence evidence record
# expected: the structural check passes over the full record list
# risk: shadow evidence breaks the structural ledger guarantees
# capability: orchestration
@pytest.mark.fast
def test_T_ORC_0097_shadow_evidence_keeps_chain_sound() -> None:
    """T-ORC-0097: shadow evidence keeps the chain structurally sound."""

    async def _run() -> InMemoryCaseChain:
        chain = _chain()
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        monitor = ShadowMonitor()
        result = StepResult(
            step_id="s-intake",
            role="ROLE-INTAKE",
            status=StepStatus.FAILED,
            idempotency_key="k1",
        )
        monitor.observe(
            step=_step("s-intake", "ROLE-INTAKE", "INGESTED"),
            result=result,
            current_state="INGESTED",
        )
        await monitor.write_evidence(chain)
        return chain

    chain = asyncio.run(_run())
    records = asyncio.run(chain.list())
    assert [r.record_type for r in records if r.record_type == SHADOW_RECORD_TYPE]
    assert verify_structural(records).ok


# ---------------------------------------------------------------------------
# T-ORC-0098
# ---------------------------------------------------------------------------
# id: T-ORC-0098
# title: test_T_ORC_0098_divergence_never_supports_allow
# purpose: a divergence forces ABSTAIN and never supports ALLOW
# level: fast
# requirement: ELEV-12-I09
# input: a monitor that observed a state-target divergence
# expected: the forced decision is ABSTAIN and the evidence carries it
# risk: a divergent execution still yields an ALLOW outcome
# capability: orchestration
@pytest.mark.fast
def test_T_ORC_0098_divergence_never_supports_allow() -> None:
    """T-ORC-0098: a divergence forces ABSTAIN, fail-closed."""
    monitor = ShadowMonitor()
    step = _step("s-extract", "ROLE-INTAKE", "EXTRACTED")
    result = StepResult(
        step_id="s-extract",
        role="ROLE-INTAKE",
        status=StepStatus.DONE,
        idempotency_key="k2",
    )
    divergence = monitor.observe(step=step, result=result, current_state="EVALUATED")
    assert divergence is not None
    assert monitor.forced_decision == "ABSTAIN"
    assert monitor.forced_decision != "ALLOW"
    assert divergence.to_payload()["forced_decision"] == "ABSTAIN"
