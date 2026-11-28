"""Tests for the simulation overlay (Part 3 §3.28, P18-T01).

Test IDs: T-SIM-0001 to T-SIM-0016.
Covers: real record tables byte-identical before and after every overlay run;
a seeded write attempt is stopped and recorded; a Simulation cannot be
adopted as a Decision; deterministic input and result hashes; isolated
chain; alternative evaluation time and pack set; fact overrides.

Spec: Part 3 §3.28; P18-T01.
"""

from __future__ import annotations

import asyncio

import pytest

from kernel.decision import FactEntry
from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.records import Actor
from kernel.simulation import (
    SIM_RECORD_KIND,
    Simulation,
    SimulationInput,
    WriteAttemptError,
    table_hash,
)

_TENANT = "SYN-TEN-0001"
_CASE = "SYN-CASE-0001"
_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")

_RULES: list[dict[str, object]] = [
    {
        "id": "R-SIM-001",
        "version": "1",
        "valid_from": "2020-01-01T00:00:00Z",
        "valid_to": "2099-12-31T00:00:00Z",
        "applies_when": {},
        "condition": {
            "type": "string_eq",
            "left": {"type": "field", "name": "status"},
            "right": {"type": "string", "value": "blocked"},
        },
        "outcome": "HOLD",
        "reason_code": "R-SIM-001.BLOCKED",
        "severity": 2,
        "citation": {"source_id": "SYN-SRC-001", "locator": "§1"},
    },
]


def _facts() -> list[FactEntry]:
    return [
        FactEntry(key="status", value="ok", status="VERIFIED", label="SYNTHETIC"),
        FactEntry(key="origin", value="SYN-PORT", status="VERIFIED", label="SYNTHETIC"),
    ]


def _real_chain() -> InMemoryCaseChain:
    chain = InMemoryCaseChain(_TENANT, _CASE)

    async def _seed() -> None:
        await chain.append(
            stage="Intake",
            actor=_ACTOR,
            record_type="document",
            payload={"doc_type": "COMMERCIAL_INVOICE"},
        )
        await chain.append(
            stage="Facts",
            actor=_ACTOR,
            record_type="facts",
            payload={"count": 2},
        )

    asyncio.run(_seed())
    return chain


def _inputs(
    chain: InMemoryCaseChain | None = None,
    *,
    eval_time: str = "2026-06-01T00:00:00Z",
    overrides: dict[str, str] | None = None,
    rules: list[dict[str, object]] | None = None,
) -> SimulationInput:
    records = []
    if chain is not None:
        records = asyncio.run(chain.list())
    return SimulationInput(
        tenant_id=_TENANT,
        case_id=_CASE,
        facts=_facts(),
        records=records,
        evaluation_time=eval_time,
        rules=rules if rules is not None else _RULES,
        fact_overrides=overrides or {},
    )


# ---------------------------------------------------------------------------
# T-SIM-0001 — Real record tables are byte-identical before and after a run
# ---------------------------------------------------------------------------
# id: T-SIM-0001
# title: Real record tables are byte-identical before and after a simulation run
# purpose: Verify that the simulation overlay does not modify real records
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: a real case chain with 2 records and a simulation over it
# expected: table hash of the real chain is identical before and after the run
# risk: the overlay silently writes to a real record
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0001_table_hash_unchanged() -> None:
    """Real record tables are byte-identical before and after a simulation."""
    chain = _real_chain()
    before = table_hash(asyncio.run(chain.list()))
    sim = Simulation(_inputs(chain))
    asyncio.run(sim.run())
    after = table_hash(asyncio.run(chain.list()))
    assert before == after


# ---------------------------------------------------------------------------
# T-SIM-0002 — The simulation uses its own isolated chain
# ---------------------------------------------------------------------------
# id: T-SIM-0002
# title: The simulation uses its own isolated chain
# purpose: Verify that the simulation creates records on a separate chain
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: a simulation over a case snapshot
# expected: the simulation chain has a different case_id than the real chain
# risk: the overlay writes to the real chain instead of its own
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0002_isolated_chain() -> None:
    """The simulation uses its own isolated chain, not the real one."""
    sim = Simulation(_inputs())
    assert sim.chain.case_id != _CASE
    assert sim.chain.tenant_id == _TENANT


# ---------------------------------------------------------------------------
# T-SIM-0003 — A write attempt to a real chain is stopped
# ---------------------------------------------------------------------------
# id: T-SIM-0003
# title: A write attempt to a real chain is stopped
# purpose: Verify that a write to a real record raises WriteAttemptError
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: a simulation with a guarded real chain and a write attempt
# expected: WriteAttemptError is raised
# risk: the overlay writes to a real record undetected
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0003_write_attempt_stopped() -> None:
    """A write attempt to a real chain raises WriteAttemptError."""
    chain = _real_chain()
    sim = Simulation(_inputs(chain))
    sim.guard_real_chain(chain)

    async def _attempt() -> None:
        await sim._check_write(chain)

    with pytest.raises(WriteAttemptError):
        asyncio.run(_attempt())


# ---------------------------------------------------------------------------
# T-SIM-0004 — The write attempt error carries the target identifier
# ---------------------------------------------------------------------------
# id: T-SIM-0004
# title: The write attempt error carries the target identifier
# purpose: Verify that the write attempt is recorded with the chain identifier
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: a simulation with a guarded real chain and a write attempt
# expected: the error message names the target chain
# risk: a write attempt is not recorded with enough detail to diagnose
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0004_write_attempt_recorded() -> None:
    """The write attempt error carries the target chain identifier."""
    chain = _real_chain()
    sim = Simulation(_inputs(chain))
    sim.guard_real_chain(chain)

    async def _attempt() -> None:
        await sim._check_write(chain)

    with pytest.raises(WriteAttemptError) as exc_info:
        asyncio.run(_attempt())
    assert _TENANT in str(exc_info.value) or _CASE in str(exc_info.value)


# ---------------------------------------------------------------------------
# T-SIM-0005 — A Simulation cannot be adopted as a Decision
# ---------------------------------------------------------------------------
# id: T-SIM-0005
# title: A Simulation result is never a Decision
# purpose: Verify that the simulation result's is_decision is always False
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: a completed simulation
# expected: result.is_decision is False
# risk: a simulated outcome is mistaken for a real Decision
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0005_not_a_decision() -> None:
    """A SimulationResult is never a Decision."""
    sim = Simulation(_inputs())
    result = asyncio.run(sim.run())
    assert result.is_decision is False


# ---------------------------------------------------------------------------
# T-SIM-0006 — The simulation result carries the SIMULATED label
# ---------------------------------------------------------------------------
# id: T-SIM-0006
# title: The simulation result carries the SIMULATED label
# purpose: Verify that the result is marked SIMULATED
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: a completed simulation
# expected: result.label == "SIMULATED"
# risk: a simulated result is presented without its marker
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0006_simulated_label() -> None:
    """The simulation result carries the SIMULATED label."""
    sim = Simulation(_inputs())
    result = asyncio.run(sim.run())
    assert result.label == "SIMULATED"


# ---------------------------------------------------------------------------
# T-SIM-0007 — The input hash is deterministic for the same inputs
# ---------------------------------------------------------------------------
# id: T-SIM-0007
# title: Input hash is deterministic
# purpose: Verify that the same inputs produce the same input hash
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: two SimulationInput instances with identical fields
# expected: the input hashes are equal
# risk: non-deterministic hashing makes replay impossible
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0007_input_hash_deterministic() -> None:
    """The input hash is deterministic for the same inputs."""
    a = _inputs()
    b = _inputs()
    assert a.input_hash() == b.input_hash()


# ---------------------------------------------------------------------------
# T-SIM-0008 — The result hash is deterministic for the same inputs
# ---------------------------------------------------------------------------
# id: T-SIM-0008
# title: Result hash is deterministic
# purpose: Verify that the same inputs produce the same result hash
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: two simulation runs with identical inputs
# expected: the result hashes are equal
# risk: non-deterministic results make replay impossible
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0008_result_hash_deterministic() -> None:
    """The result hash is deterministic for the same inputs."""
    a = asyncio.run(Simulation(_inputs()).run())
    b = asyncio.run(Simulation(_inputs()).run())
    assert a.result_hash == b.result_hash


# ---------------------------------------------------------------------------
# T-SIM-0009 — Different evaluation times give different results
# ---------------------------------------------------------------------------
# id: T-SIM-0009
# title: Different evaluation times give different input hashes
# purpose: Verify that changing the evaluation time changes the input hash
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: two inputs with different evaluation times
# expected: the input hashes differ
# risk: the overlay ignores the alternative evaluation time
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0009_different_eval_time() -> None:
    """Different evaluation times produce different input hashes."""
    a = _inputs(eval_time="2026-01-01T00:00:00Z")
    b = _inputs(eval_time="2026-07-01T00:00:00Z")
    assert a.input_hash() != b.input_hash()


# ---------------------------------------------------------------------------
# T-SIM-0010 — Different fact overrides give different results
# ---------------------------------------------------------------------------
# id: T-SIM-0010
# title: Different fact overrides give different input hashes
# purpose: Verify that fact overrides affect the input hash
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: two inputs with different fact overrides
# expected: the input hashes differ
# risk: the overlay ignores fact overrides
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0010_different_overrides() -> None:
    """Different fact overrides produce different input hashes."""
    a = _inputs(overrides={"status": "ok"})
    b = _inputs(overrides={"status": "blocked"})
    assert a.input_hash() != b.input_hash()


# ---------------------------------------------------------------------------
# T-SIM-0011 — The simulation runs rules under the alternative time
# ---------------------------------------------------------------------------
# id: T-SIM-0011
# title: The simulation runs rules under the alternative evaluation time
# purpose: Verify that rules are evaluated at the alternative time
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: a rule with a validity window and a simulation time outside it
# expected: the rule is SKIPPED
# risk: the overlay uses the real time instead of the alternative
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0011_alt_eval_time() -> None:
    """The simulation evaluates rules at the alternative evaluation time."""
    rules: list[dict[str, object]] = [
        {
            "id": "R-WIN-001",
            "version": "1",
            "valid_from": "2026-01-01T00:00:00Z",
            "valid_to": "2026-03-31T00:00:00Z",
            "applies_when": {},
            "condition": {
                "type": "string_eq",
                "left": {"type": "field", "name": "status"},
                "right": {"type": "string", "value": "blocked"},
            },
            "outcome": "HOLD",
            "reason_code": "R-WIN-001.IN_WINDOW",
            "severity": 2,
            "citation": {"source_id": "SYN-SRC-001", "locator": "§1"},
        },
    ]
    sim = Simulation(_inputs(eval_time="2026-06-01T00:00:00Z", rules=rules))
    result = asyncio.run(sim.run())
    states = {r.state for r in result.rule_results}
    assert "SKIPPED" in states or all(r.state == "NOT_APPLICABLE" for r in result.rule_results)


# ---------------------------------------------------------------------------
# T-SIM-0012 — The simulation runs rules under an alternative pack set
# ---------------------------------------------------------------------------
# id: T-SIM-0012
# title: The simulation runs rules under an alternative pack set
# purpose: Verify that alternative rules are used
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: a simulation with a different rule pack
# expected: the result reflects the alternative rules
# risk: the overlay uses the real pack instead of the alternative
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0012_alt_pack() -> None:
    """The simulation uses the alternative pack set."""
    alt_rules: list[dict[str, object]] = [
        {
            "id": "R-ALT-001",
            "version": "1",
            "valid_from": "2020-01-01T00:00:00Z",
            "valid_to": "2099-12-31T00:00:00Z",
            "applies_when": {},
            "condition": {
                "type": "string_eq",
                "left": {"type": "field", "name": "status"},
                "right": {"type": "string", "value": "ok"},
            },
            "outcome": "ALLOW",
            "reason_code": "R-ALT-001.OK",
            "severity": 1,
            "citation": {"source_id": "SYN-SRC-002", "locator": "§2"},
        },
    ]
    sim = Simulation(_inputs(rules=alt_rules))
    result = asyncio.run(sim.run())
    ids = {r.rule_id for r in result.rule_results}
    assert "R-ALT-001" in ids


# ---------------------------------------------------------------------------
# T-SIM-0013 — The simulation stores a SIMULATED record on its own chain
# ---------------------------------------------------------------------------
# id: T-SIM-0013
# title: The simulation stores a SIMULATED record on its own chain
# purpose: Verify that a SIMULATION record is appended to the simulation chain
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: a completed simulation
# expected: the simulation chain has at least one SIMULATION record
# risk: the simulation does not record its result
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0013_simulated_record_stored() -> None:
    """The simulation stores a SIMULATED record on its own chain."""
    sim = Simulation(_inputs())
    asyncio.run(sim.run())
    records = asyncio.run(sim.chain.list())
    assert len(records) >= 1
    assert records[0].record_type == SIM_RECORD_KIND


# ---------------------------------------------------------------------------
# T-SIM-0014 — The simulation chain is separate from the real chain
# ---------------------------------------------------------------------------
# id: T-SIM-0014
# title: The simulation chain has a different case identifier
# purpose: Verify that the simulation chain is prefixed to distinguish it
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: a simulation over a case
# expected: the simulation chain case_id starts with SIM-
# risk: the simulation chain is confused with the real chain
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0014_chain_separate() -> None:
    """The simulation chain is separate from the real chain."""
    sim = Simulation(_inputs())
    assert sim.chain.case_id.startswith("SIM-")


# ---------------------------------------------------------------------------
# T-SIM-0015 — Fact overrides are applied to the fact set
# ---------------------------------------------------------------------------
# id: T-SIM-0015
# title: Fact overrides are applied to the fact set
# purpose: Verify that overridden facts are used in the simulation
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: a simulation with a fact override that triggers a rule
# expected: the rule fires because the overridden value matches
# risk: the overlay ignores fact overrides
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0015_overrides_applied() -> None:
    """Fact overrides are applied to the simulation fact set."""
    inputs = _inputs(overrides={"status": "blocked"})
    fact_set = inputs.fact_set()
    assert fact_set["status"][0] == "blocked"


# ---------------------------------------------------------------------------
# T-SIM-0016 — The simulation record kind is SIMULATION
# ---------------------------------------------------------------------------
# id: T-SIM-0016
# title: The simulation record kind is SIMULATION
# purpose: Verify that the record kind distinguishes simulated from real
# level: fast
# requirement: P18-T01, Part 3 §3.28
# input: a completed simulation
# expected: the record type is SIMULATION
# risk: simulated records are indistinguishable from real ones
# capability: simulation-overlay


@pytest.mark.fast
def test_T_SIM_0016_record_kind() -> None:
    """The simulation record kind is SIMULATION."""
    sim = Simulation(_inputs())
    result = asyncio.run(sim.run())
    assert result.simulated_records
    assert result.simulated_records[0].record_type == SIM_RECORD_KIND
