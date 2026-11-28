"""Isolated simulation overlay (Part 3 §3.28, P18-T01).

A :class:`Simulation` takes a case snapshot, an alternative evaluation time
and/or an alternative pack activation set, runs Rules and Decision under its
own identifiers, and stores a SIMULATED record with input and result hashes.
A Simulation can never become a Decision; adopting its outcome requires a
normal new evaluation on the case chain. A write to a real record from the
overlay is a defect that stops the run.

Spec: Part 3 §3.28; P18-T01.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass, field

from kernel.canonical import canonical_bytes
from kernel.decision import FactEntry
from kernel.hashing import domain_hash
from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.records import Actor, LedgerRecord
from kernel.rules.interpreter import FactSet, RuleResult, interpret

__all__ = [
    "Simulation",
    "SimulationInput",
    "SimulationResult",
    "SimulationError",
    "WriteAttemptError",
    "SIM_DOMAIN",
    "SIM_RECORD_KIND",
    "table_hash",
    "run_simulation",
]

#: Domain tag for simulation hashes.
SIM_DOMAIN: str = "ctc/payload/v1"

#: Record kind label for simulated records.
SIM_RECORD_KIND: str = "SIMULATION"

#: The actor for simulated records.
_SIM_ACTOR: Actor = Actor(kind="SYSTEM", id="SIMULATION-OVERLAY")


class SimulationError(Exception):
    """Base error for simulation overlay defects."""


class WriteAttemptError(SimulationError):
    """A write to a real record was attempted from the overlay.

    Raised when the overlay tries to append to a chain that is not the
    simulation's own isolated chain. The attempt is recorded and the run
    stops (F04.REFUSED.WRITE_ATTEMPT).
    """

    def __init__(self, target: str) -> None:
        self.target: str = target
        super().__init__(f"write attempt to real record: {target}")


@dataclass(frozen=True)
class SimulationInput:
    """Inputs to a simulation run.

    Attributes:
        tenant_id: The tenant identifier (copied from the case snapshot).
        case_id: The case identifier (copied from the case snapshot).
        facts: The fact entries from the case snapshot (VERIFIED only).
        records: The ledger records from the case snapshot (read-only).
        evaluation_time: The alternative evaluation time ISO-8601 string.
        rules: The alternative rule pack (list of rule dicts) or None to
            use the same rules as the snapshot.
        fact_overrides: Optional fact overrides keyed by fact key.
        label: The weakest label among the inputs (default SIMULATED).
    """

    tenant_id: str
    case_id: str
    facts: list[FactEntry] = field(default_factory=list)
    records: list[LedgerRecord] = field(default_factory=list)
    evaluation_time: str = ""
    rules: list[dict[str, object]] | None = None
    fact_overrides: dict[str, str] = field(default_factory=dict)
    label: str = "SIMULATED"

    def input_hash(self) -> str:
        """Compute the deterministic input hash."""
        payload: dict[str, object] = {
            "tenant_id": self.tenant_id,
            "case_id": self.case_id,
            "facts": sorted((f.key, f.value, f.status, f.label) for f in self.facts),
            "evaluation_time": self.evaluation_time,
            "overrides": dict(sorted(self.fact_overrides.items())),
            "label": self.label,
        }
        if self.rules is not None:
            payload["rules"] = json.loads(json.dumps(self.rules, sort_keys=True))
        return domain_hash(SIM_DOMAIN, payload)

    def fact_set(self) -> FactSet:
        """Build a FactSet for the interpreter, applying overrides."""
        base: dict[str, tuple[str, str, tuple[str, ...]]] = {
            f.key: (f.value, f.status, ()) for f in self.facts
        }
        for key, value in self.fact_overrides.items():
            base[key] = (value, "VERIFIED", ())
        return base


@dataclass(frozen=True)
class SimulationResult:
    """Result of a simulation run.

    A SimulationResult is never a Decision. It carries the SIMULATED marker
    and cannot be adopted as a Decision without a normal new evaluation.

    Attributes:
        input_hash: The hash of the simulation inputs.
        result_hash: The hash of the simulation outputs.
        outcome: The simulated outcome string (never usable as a Decision).
        reason_codes: The reason codes from the simulated evaluation.
        rule_results: The rule results from the simulated evaluation.
        simulated_records: The records appended to the simulation chain.
        label: The SIMULATED marker.
    """

    input_hash: str
    result_hash: str
    outcome: str
    reason_codes: list[str] = field(default_factory=list)
    rule_results: list[RuleResult] = field(default_factory=list)
    simulated_records: list[LedgerRecord] = field(default_factory=list)
    label: str = "SIMULATED"

    @property
    def is_decision(self) -> bool:
        """A SimulationResult can never be a Decision."""
        return False


def table_hash(records: Sequence[LedgerRecord]) -> str:
    """Compute a deterministic hash over a sequence of ledger records.

    Used to verify that real record tables are byte-identical before and
    after a simulation run.
    """
    payload: list[dict[str, object]] = [
        {
            "seq": r.seq,
            "record_id": r.record_id,
            "record_hash": r.record_hash,
            "prev_hash": r.prev_hash,
            "record_type": r.record_type,
            "payload_hash": r.payload_hash,
        }
        for r in records
    ]
    return hashlib.sha256(canonical_bytes(payload)).hexdigest()


class Simulation:
    """The isolated simulation overlay (Part 3 §3.28).

    A Simulation runs Rules and Decision under its own identifiers on a
    separate :class:`InMemoryCaseChain`. It never writes to a real case
    chain. A write attempt to a real chain raises :class:`WriteAttemptError`
    and stops the run.

    Args:
        inputs: The simulation inputs (case snapshot + alternatives).
    """

    def __init__(self, inputs: SimulationInput) -> None:
        self._inputs: SimulationInput = inputs
        self._chain: InMemoryCaseChain = InMemoryCaseChain(
            inputs.tenant_id, f"SIM-{inputs.case_id}"
        )
        self._write_blocked: bool = True
        self._real_chains: list[InMemoryCaseChain] = []

    def guard_real_chain(self, chain: InMemoryCaseChain) -> None:
        """Register a real chain that must not be written to.

        If the overlay attempts to append to this chain, a
        :class:`WriteAttemptError` is raised.
        """
        self._real_chains.append(chain)

    async def _check_write(self, chain: InMemoryCaseChain) -> None:
        """Guard against writes to real chains."""
        if self._write_blocked and chain in self._real_chains:
            raise WriteAttemptError(f"chain {chain.tenant_id}/{chain.case_id}")

    async def run(
        self,
        rules: list[dict[str, object]] | None = None,
    ) -> SimulationResult:
        """Run the simulation overlay and return the result.

        Args:
            rules: The rule pack to evaluate (defaults to the input rules).

        Returns:
            A :class:`SimulationResult` with input and result hashes.

        Raises:
            WriteAttemptError: If a write to a real record is attempted.
        """
        pack = rules if rules is not None else (self._inputs.rules or [])
        fact_set: FactSet = self._inputs.fact_set()
        rule_results: list[RuleResult] = interpret(pack, fact_set, self._inputs.evaluation_time)
        rule_failures: list[str] = [r.reason_code for r in rule_results if r.outcome == "HOLD"]
        # Determine simulated outcome (never a real Decision).
        if rule_failures:
            outcome = "HOLD"
            reason_codes: list[str] = list(rule_failures)
        else:
            hold_count = sum(1 for r in rule_results if r.outcome == "HOLD")
            escalate_count = sum(1 for r in rule_results if r.outcome == "ESCALATE")
            if escalate_count:
                outcome = "ESCALATE"
                reason_codes = [r.reason_code for r in rule_results if r.outcome == "ESCALATE"]
            elif hold_count:
                outcome = "HOLD"
                reason_codes = [r.reason_code for r in rule_results if r.outcome == "HOLD"]
            else:
                outcome = "ALLOW"
                reason_codes = []

        # Store a SIMULATED record on the simulation chain.
        sim_payload: dict[str, object] = {
            "kind": SIM_RECORD_KIND,
            "input_hash": self._inputs.input_hash(),
            "outcome": outcome,
            "reason_codes": reason_codes,
            "rule_results": [
                {
                    "rule_id": r.rule_id,
                    "state": r.state,
                    "outcome": r.outcome,
                    "reason_code": r.reason_code,
                }
                for r in rule_results
            ],
            "label": self._inputs.label,
        }
        result_hash: str = domain_hash(SIM_DOMAIN, sim_payload)
        sim_payload["result_hash"] = result_hash
        record: LedgerRecord = await self._chain.append(
            stage="Simulation",
            actor=_SIM_ACTOR,
            record_type=SIM_RECORD_KIND,
            payload=sim_payload,
        )
        return SimulationResult(
            input_hash=self._inputs.input_hash(),
            result_hash=result_hash,
            outcome=outcome,
            reason_codes=reason_codes,
            rule_results=rule_results,
            simulated_records=[record],
            label=self._inputs.label,
        )

    @property
    def chain(self) -> InMemoryCaseChain:
        """The simulation's own isolated chain (never a real chain)."""
        return self._chain


def run_simulation(inputs: SimulationInput) -> SimulationResult:
    """Run a simulation synchronously and return the result.

    Args:
        inputs: The simulation inputs.

    Returns:
        A :class:`SimulationResult`.
    """
    import asyncio

    sim: Simulation = Simulation(inputs)
    return asyncio.run(sim.run())
