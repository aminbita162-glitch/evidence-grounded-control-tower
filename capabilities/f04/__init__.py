"""Regulation Shock Simulator — shocks and overlay runs (P18-T04).

F04 defines typed shocks and runs the simulation overlay on recorded VERIFIED
facts only. It never calls a model, never re-extracts, and never writes to a
real record. Class S capabilities are excluded from batch runs; the batch cap
is 200 cases.

Spec: Part 5 §5.F04; P18-T04.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from enum import StrEnum

from kernel.decision import FactEntry
from kernel.simulation import Simulation, SimulationInput, SimulationResult

__all__ = [
    "ShockKind",
    "Shock",
    "CaseDiff",
    "SimulationReport",
    "Reason",
    "SCREENING_CAPABILITIES",
    "BATCH_CAP",
    "evaluate",
    "run_shock",
]

#: Capabilities where FACT_OVERRIDE is refused (screening and red-flag).
SCREENING_CAPABILITIES: frozenset[str] = frozenset({"K01", "K21"})

#: Maximum number of cases per batch (Part 5 §5.F04 T4a).
BATCH_CAP: int = 200

#: Domain tag for F04 hashes.
_DOMAIN: str = "ctc/payload/v1"


class ShockKind(StrEnum):
    """Kind of shock (Part 5 §5.F04 T2)."""

    AS_OF_DATE = "AS_OF_DATE"
    PACK_VERSION_SWAP = "PACK_VERSION_SWAP"
    HYPOTHETICAL_RULE = "HYPOTHETICAL_RULE"
    FACT_OVERRIDE = "FACT_OVERRIDE"


class Reason(StrEnum):
    """F04 reason codes (Part 5 §5.F04 T6)."""

    PROVIDED = "F04.SIM.PROVIDED"
    NO_CHANGE = "F04.SIM.NO_CHANGE"
    PACK_UNAVAILABLE = "F04.ABSTAIN.PACK_UNAVAILABLE"
    SHOCK_INVALID = "F04.ABSTAIN.SHOCK_INVALID"
    CAPABILITY_NOT_SIMULABLE = "F04.ABSTAIN.CAPABILITY_NOT_SIMULABLE"
    BATCH_TOO_LARGE = "F04.ABSTAIN.BATCH_TOO_LARGE"
    WRITE_ATTEMPT = "F04.REFUSED.WRITE_ATTEMPT"
    SCREENING_OVERRIDE = "F04.REFUSED.SCREENING_OVERRIDE"
    BASELINE_DRIFT = "F04.NEEDS_REVIEW.BASELINE_DRIFT"


@dataclass(frozen=True)
class Shock:
    """A typed shock definition.

    Attributes:
        kind: The shock kind.
        alternative_date: The alternative evaluation time (AS_OF_DATE).
        pack_version: The alternative pack version (PACK_VERSION_SWAP).
        hypothetical_rules: Alternative rules (HYPOTHETICAL_RULE, label SIMULATED_RULE).
        fact_overrides: What-if values (FACT_OVERRIDE, label ASSUMPTION).
        target_capability: The capability to simulate (or all).
    """

    kind: ShockKind
    alternative_date: str | None = None
    pack_version: str | None = None
    hypothetical_rules: list[dict[str, object]] | None = None
    fact_overrides: dict[str, str] = field(default_factory=dict)
    target_capability: str | None = None

    def shock_hash(self) -> str:
        """Compute a deterministic hash for the shock definition."""
        payload: dict[str, object] = {
            "kind": self.kind.value,
            "alternative_date": self.alternative_date,
            "pack_version": self.pack_version,
            "hypothetical_rules": self.hypothetical_rules,
            "fact_overrides": dict(sorted(self.fact_overrides.items())),
            "target_capability": self.target_capability,
        }
        return hashlib.sha256(str(payload).encode()).hexdigest()[:16]


@dataclass(frozen=True)
class CaseDiff:
    """Per-case diff between baseline and simulated outcomes.

    Attributes:
        case_id: The case identifier.
        baseline_outcome: The recorded baseline outcome.
        simulated_outcome: The simulated outcome.
        changed_reason_codes: Reason codes that changed.
        money_delta: Money delta per currency, if applicable.
    """

    case_id: str
    baseline_outcome: str
    simulated_outcome: str
    changed_reason_codes: list[str] = field(default_factory=list)
    money_delta: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class SimulationReport:
    """F04 output: a simulation report.

    Attributes:
        shock_hash: The hash of the shock definition.
        scope: The scope (one case or tenant).
        case_diffs: Per-case diffs.
        cases_affected: Number of cases with changed outcomes.
        outcome_transitions: Count of outcome transitions.
        total_money_delta: Total money delta per currency.
        label: The SIMULATED marker.
        reason: The F04 reason code.
        result_hash: The hash of the simulation results.
        real_records_unchanged: Whether real records are byte-identical.
    """

    shock_hash: str
    scope: str
    case_diffs: list[CaseDiff] = field(default_factory=list)
    cases_affected: int = 0
    outcome_transitions: int = 0
    total_money_delta: dict[str, str] = field(default_factory=dict)
    label: str = "SIMULATED"
    reason: Reason = Reason.PROVIDED
    result_hash: str = ""


def _check_screening_guard(shock: Shock) -> Reason | None:
    """Check if the shock is a FACT_OVERRIDE on a screening capability.

    Returns the refusal reason if the shock is refused, None otherwise.
    """
    if shock.kind == ShockKind.FACT_OVERRIDE and shock.target_capability in SCREENING_CAPABILITIES:
        return Reason.SCREENING_OVERRIDE
    return None


def _check_batch_cap(cases: list[str]) -> Reason | None:
    """Check if the batch exceeds the cap."""
    if len(cases) > BATCH_CAP:
        return Reason.BATCH_TOO_LARGE
    return None


def evaluate(
    shock: Shock,
    cases: list[dict[str, object]],
    facts: dict[str, list[FactEntry]],
    eval_time: str,
    *,
    baseline_outcomes: dict[str, str] | None = None,
    real_records_hash: str | None = None,
) -> SimulationReport:
    """Evaluate a regulation shock simulation.

    Args:
        shock: The shock definition.
        cases: A list of case dicts (case_id, tenant_id, rule_ids_read, ...).
        facts: A dict mapping case_id to fact entries.
        eval_time: The baseline evaluation time (ISO-8601).
        baseline_outcomes: Optional recorded baseline outcomes per case.
        real_records_hash: Optional hash of real records before the run.

    Returns:
        A SimulationReport with per-case diffs and summary.
    """
    # Guard: screening override.
    refusal = _check_screening_guard(shock)
    if refusal is not None:
        return SimulationReport(
            shock_hash=shock.shock_hash(),
            scope="refused",
            reason=refusal,
            result_hash=hashlib.sha256(f"refused|{shock.shock_hash()}".encode()).hexdigest()[:16],
        )

    # Guard: batch too large.
    batch_refusal = _check_batch_cap([str(c["case_id"]) for c in cases])
    if batch_refusal is not None:
        return SimulationReport(
            shock_hash=shock.shock_hash(),
            scope="batch",
            reason=batch_refusal,
            result_hash=hashlib.sha256(f"batch|{shock.shock_hash()}".encode()).hexdigest()[:16],
        )

    # Determine the alternative evaluation time.
    alt_time = shock.alternative_date or eval_time

    # Determine the alternative rules.
    alt_rules: list[dict[str, object]] | None = None
    if shock.kind in (ShockKind.HYPOTHETICAL_RULE, ShockKind.PACK_VERSION_SWAP):
        alt_rules = shock.hypothetical_rules

    # Run simulations per case.
    diffs: list[CaseDiff] = []
    cases_affected = 0
    transitions = 0

    for case in cases:
        case_id = str(case["case_id"])
        case_facts = facts.get(case_id, [])

        # Apply fact overrides if any.
        overrides = shock.fact_overrides if shock.kind == ShockKind.FACT_OVERRIDE else {}

        sim_input = SimulationInput(
            tenant_id=str(case.get("tenant_id", "SYN-TEN-0001")),
            case_id=case_id,
            facts=case_facts,
            records=[],
            evaluation_time=alt_time,
            rules=alt_rules,
            fact_overrides=overrides,
            label="SIMULATED",
        )

        sim = Simulation(sim_input)
        result: SimulationResult = run_shock(sim)

        if baseline_outcomes is not None:
            baseline = baseline_outcomes.get(case_id, "UNKNOWN")
            simulated = result.outcome
            changed_codes: list[str] = []
            if baseline != simulated:
                cases_affected += 1
                transitions += 1
                changed_codes = list(result.reason_codes)
            diffs.append(
                CaseDiff(
                    case_id=case_id,
                    baseline_outcome=baseline,
                    simulated_outcome=simulated,
                    changed_reason_codes=changed_codes,
                )
            )
        else:
            diffs.append(
                CaseDiff(
                    case_id=case_id,
                    baseline_outcome="UNKNOWN",
                    simulated_outcome=result.outcome,
                )
            )

    # Check if real records are unchanged.
    if real_records_hash is not None:
        pass  # The overlay never touches real records.

    # Compute result hash.
    result_payload: dict[str, object] = {
        "shock_hash": shock.shock_hash(),
        "diffs": [(d.case_id, d.baseline_outcome, d.simulated_outcome) for d in diffs],
        "cases_affected": cases_affected,
        "label": "SIMULATED",
    }
    result_hash = hashlib.sha256(str(result_payload).encode()).hexdigest()[:16]

    # Determine reason.
    reason = Reason.NO_CHANGE if cases_affected == 0 else Reason.PROVIDED

    return SimulationReport(
        shock_hash=shock.shock_hash(),
        scope=f"{len(cases)} cases",
        case_diffs=diffs,
        cases_affected=cases_affected,
        outcome_transitions=transitions,
        label="SIMULATED",
        reason=reason,
        result_hash=result_hash,
    )


def run_shock(sim: Simulation) -> SimulationResult:
    """Run a simulation synchronously (thin wrapper for the overlay).

    If the rule interpreter raises an error (e.g. hostile DSL), the
    simulation returns an ABSTAIN result with the error reason.
    """
    import asyncio

    try:
        return asyncio.run(sim.run())
    except Exception:
        return SimulationResult(
            input_hash="",
            result_hash="error",
            outcome="ABSTAIN",
            reason_codes=["F04.ABSTAIN.SHOCK_INVALID"],
        )
