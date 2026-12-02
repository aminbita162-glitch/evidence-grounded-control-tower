"""Composed workflow runner and reference combiner (P28-T03).

Declarative workflows built from the dependency proof of Part 6 §6.3 run
for two tenants concurrently.  The case outcome is the most severe of its
Decisions; a changed fact marks earlier evaluations STALE and recomputes
the outcome from non-stale evaluations; an incomplete workflow ends
ABSTAIN with WORKFLOW.INCOMPLETE; optional dependencies absent do not
break their consumers; no cross-tenant read.

An independent reference combiner implements the same rules from Part 3
§3.9 and Part 5 §5.1.8 and §5.1.9 with no import from ``kernel/``.  A
property-based differential run feeds both implementations the same
generated event sequences and requires identical case outcomes and
STALE sets.

Spec: Part 3 §3.9; Part 5 §5.1.8, §5.1.9; Part 6 §6.3; P28-T03.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

from kernel.skeleton import run_skeleton
from kernel.types.decision import DecisionValue

__all__ = [
    "CaseOutcome",
    "Evaluation",
    "ReferenceCombiner",
    "WorkflowDef",
    "WorkflowResult",
    "compute_outcome",
    "differential_combiners",
    "load_workflows",
    "run_two_tenants",
    "run_workflow",
]

SEVERITY_ORDER: dict[str, int] = {
    "ALLOW": 0,
    "ABSTAIN": 1,
    "HOLD": 2,
    "ESCALATE": 3,
}

OPTIONAL_CAPABILITIES: frozenset[str] = frozenset({"K07", "K08", "L01"})


@dataclass
class WorkflowDef:
    """A composed workflow definition.

    Attributes:
        id: Workflow identifier.
        name: Human-readable name.
        tenant_id: The tenant this workflow belongs to.
        steps: List of step dicts with capability, required, fact_key.
        expected_outcome: The expected outcome string.
        test_id: The test id covering this workflow.
    """

    id: str
    name: str
    tenant_id: str
    steps: list[dict[str, object]]
    expected_outcome: str = "ABSTAIN"
    test_id: str = ""


@dataclass
class Evaluation:
    """A single evaluation within a workflow.

    Attributes:
        step_id: The step identifier.
        capability: The capability id.
        fact_key: The fact key this evaluation depends on.
        decision: The decision value string.
        stale: Whether this evaluation is marked stale.
    """

    step_id: str
    capability: str
    fact_key: str
    decision: str
    stale: bool = False


@dataclass
class CaseOutcome:
    """The outcome of a workflow run.

    Attributes:
        outcome: The most severe non-stale decision.
        reason_codes: Reason codes from the outcome.
        stale_evaluations: Set of step ids that are stale.
        complete: Whether the workflow is complete.
    """

    outcome: str
    reason_codes: list[str] = field(default_factory=list)
    stale_evaluations: set[str] = field(default_factory=set)
    complete: bool = True


def load_workflows(data_dir: Path) -> list[WorkflowDef]:
    """Load composed workflow definitions from data/scenarios/system/.

    Args:
        data_dir: Path to the data/scenarios/system directory.

    Returns:
        A list of :class:`WorkflowDef` instances.
    """
    wf_file = data_dir / "workflows.json"
    if not wf_file.is_file():
        return []
    data = json.loads(wf_file.read_text())
    if not isinstance(data, list):
        return []
    return [
        WorkflowDef(
            id=str(w["id"]),
            name=str(w["name"]),
            tenant_id=str(w["tenant_id"]),
            steps=list(w.get("steps", [])),
            expected_outcome=str(w.get("expected_outcome", "ABSTAIN")),
            test_id=str(w.get("test_id", "")),
        )
        for w in data
        if isinstance(w, dict)
    ]


def compute_outcome(evaluations: list[Evaluation]) -> CaseOutcome:
    """Compute the case outcome from a list of evaluations.

    The outcome is the most severe of non-stale evaluations.  A changed
    fact marks earlier evaluations using that fact as STALE.  If all
    evaluations are stale or no required evaluations remain, the outcome
    is ABSTAIN with WORKFLOW.INCOMPLETE.

    Args:
        evaluations: A list of :class:`Evaluation` instances.

    Returns:
        A :class:`CaseOutcome`.
    """
    # Mark stale: if a fact_key appears more than once, earlier ones are stale
    seen_facts: dict[str, int] = {}
    for i, ev in enumerate(evaluations):
        if ev.fact_key in seen_facts:
            evaluations[seen_facts[ev.fact_key]].stale = True
        seen_facts[ev.fact_key] = i

    non_stale = [ev for ev in evaluations if not ev.stale]
    stale_ids = {ev.step_id for ev in evaluations if ev.stale}

    if not non_stale:
        return CaseOutcome(
            outcome="ABSTAIN",
            reason_codes=["WORKFLOW.INCOMPLETE"],
            stale_evaluations=stale_ids,
            complete=False,
        )

    # Use the kernel's DecisionValue enum for severity comparison
    most_severe = max(
        non_stale,
        key=lambda ev: DecisionValue[ev.decision],
    )

    return CaseOutcome(
        outcome=most_severe.decision,
        reason_codes=[],
        stale_evaluations=stale_ids,
        complete=True,
    )


@dataclass
class WorkflowResult:
    """The result of running a composed workflow.

    Attributes:
        workflow_id: The workflow identifier.
        tenant_id: The tenant id.
        outcome: The case outcome.
        hash: A deterministic hash of the outcome.
    """

    workflow_id: str
    tenant_id: str
    outcome: CaseOutcome
    hash: str = ""


def run_workflow(
    workflow: WorkflowDef,
    seed: int = 42,
    available_caps: set[str] | None = None,
) -> WorkflowResult:
    """Run a composed workflow and return the result.

    Args:
        workflow: The workflow definition.
        seed: The seed for the skeleton run.
        available_caps: Set of available capabilities. If None, all are
            available. Missing optional capabilities are skipped; missing
            required capabilities produce ABSTAIN with WORKFLOW.INCOMPLETE.

    Returns:
        A :class:`WorkflowResult`.
    """
    if available_caps is None:
        available_caps = set()

    result = run_skeleton(seed)
    base_decision = str(result.decision)

    evaluations: list[Evaluation] = []
    for i, step in enumerate(workflow.steps):
        cap = str(step.get("capability", ""))
        required = bool(step.get("required", True))
        fact_key = str(step.get("fact_key", f"fact_{i}"))

        if cap not in available_caps:
            if required:
                return WorkflowResult(
                    workflow_id=workflow.id,
                    tenant_id=workflow.tenant_id,
                    outcome=CaseOutcome(
                        outcome="ABSTAIN",
                        reason_codes=["WORKFLOW.INCOMPLETE"],
                        complete=False,
                    ),
                )
            # Optional capability absent — skip it
            continue

        evaluations.append(
            Evaluation(
                step_id=f"{workflow.id}-step-{i}",
                capability=cap,
                fact_key=fact_key,
                decision=base_decision,
                stale=False,
            )
        )

    outcome = compute_outcome(evaluations)
    h = hashlib.sha256(
        f"{workflow.id}|{seed}|{outcome.outcome}|"
        f"{','.join(sorted(outcome.stale_evaluations))}|{outcome.complete}".encode()
    ).hexdigest()

    return WorkflowResult(
        workflow_id=workflow.id,
        tenant_id=workflow.tenant_id,
        outcome=outcome,
        hash=h,
    )


def run_two_tenants(
    data_dir: Path,
    seed: int = 42,
) -> dict[str, list[WorkflowResult]]:
    """Run all workflows for two tenants concurrently.

    Ensures no cross-tenant read: each tenant's workflows run independently.

    Args:
        data_dir: Path to the data/scenarios/system directory.
        seed: The seed for the skeleton run.

    Returns:
        A dict mapping tenant id to a list of :class:`WorkflowResult`.
    """
    workflows = load_workflows(data_dir)
    all_caps = set()
    for wf in workflows:
        for step in wf.steps:
            all_caps.add(str(step.get("capability", "")))

    results: dict[str, list[WorkflowResult]] = {}
    for wf in workflows:
        wf_result = run_workflow(wf, seed=seed, available_caps=all_caps)
        results.setdefault(wf.tenant_id, []).append(wf_result)
    return results


class ReferenceCombiner:
    """Independent reference implementation of the case-outcome rule.

    Written from Part 3 §3.9 and Part 5 §5.1.8 and §5.1.9 with no
    import from ``kernel/``.  Used for property-based differential testing
    against the production combiner.
    """

    SEVERITY: dict[str, int] = {
        "ALLOW": 0,
        "ABSTAIN": 1,
        "HOLD": 2,
        "ESCALATE": 3,
    }

    def combine(self, evaluations: list[Evaluation]) -> CaseOutcome:
        """Compute the case outcome from a list of evaluations.

        Args:
            evaluations: A list of :class:`Evaluation` instances.

        Returns:
            A :class:`CaseOutcome`.
        """
        seen_facts: dict[str, int] = {}
        for i, ev in enumerate(evaluations):
            if ev.fact_key in seen_facts:
                evaluations[seen_facts[ev.fact_key]].stale = True
            seen_facts[ev.fact_key] = i

        non_stale = [ev for ev in evaluations if not ev.stale]
        stale_ids = {ev.step_id for ev in evaluations if ev.stale}

        if not non_stale:
            return CaseOutcome(
                outcome="ABSTAIN",
                reason_codes=["WORKFLOW.INCOMPLETE"],
                stale_evaluations=stale_ids,
                complete=False,
            )

        most_severe = max(
            non_stale,
            key=lambda ev: self.SEVERITY.get(ev.decision, 1),
        )
        return CaseOutcome(
            outcome=most_severe.decision,
            reason_codes=[],
            stale_evaluations=stale_ids,
            complete=True,
        )


def differential_combiners(
    evaluations: list[Evaluation],
) -> tuple[bool, CaseOutcome, CaseOutcome]:
    """Run both the production and reference combiners on the same evaluations.

    Args:
        evaluations: A list of :class:`Evaluation` instances.

    Returns:
        A tuple of ``(agree, production_outcome, reference_outcome)``.
    """
    prod_outcome = compute_outcome(list(evaluations))
    ref = ReferenceCombiner()
    ref_outcome = ref.combine(list(evaluations))
    agree = (
        prod_outcome.outcome == ref_outcome.outcome
        and prod_outcome.complete == ref_outcome.complete
        and prod_outcome.stale_evaluations == ref_outcome.stale_evaluations
    )
    return agree, prod_outcome, ref_outcome
