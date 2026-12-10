"""Shadow execution monitoring for the orchestrator (ELEV-12 Item 9).

A :class:`ShadowMonitor` re-checks completed critical workflow steps
against the simple invariants the Manager already guarantees: a completed
step reports DONE, the result names the step it executed, and the case
state after the step equals the step's declared target state.  The
shadow path is passive — the production path calls it after a step
completes and continues unchanged.

When the shadow path observes a divergence between the recorded result
and the contract, it records the divergence and forces the outcome to
ABSTAIN; :meth:`ShadowMonitor.write_evidence` then writes one
``shadow-divergence`` Evidence record per divergence on a case chain
through the standard append helper.

Spec: ELEV-12 Item 9; Part 3 §3.9.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from kernel.ledger.monitors import ABSTAIN

if TYPE_CHECKING:
    from kernel.ledger.chain import CaseChain
    from kernel.orchestrator import StepResult, WorkflowStep

__all__ = [
    "SHADOW_RECORD_TYPE",
    "ShadowDivergence",
    "ShadowMonitor",
]

#: Record type written when the shadow path observes a divergence.
SHADOW_RECORD_TYPE = "shadow-divergence"

#: Stage label of the shadow evidence record.
_SHADOW_STAGE = "Shadow"

#: Contracts the shadow path re-checks, in evaluation order.
SHADOW_CONTRACTS: tuple[str, ...] = (
    "status-done",
    "step-identity",
    "state-target",
)


@dataclass(frozen=True)
class ShadowDivergence:
    """A divergence between a completed step and its contract.

    Attributes:
        step_id: The step the divergence was observed on.
        contract: The contract that diverged (one of
            :data:`SHADOW_CONTRACTS`).
        expected: The value the contract requires.
        observed: The value the shadow path observed.
    """

    step_id: str
    contract: str
    expected: str
    observed: str

    def to_payload(self) -> dict[str, object]:
        """Return the Evidence payload of this divergence."""
        return {
            "step_id": self.step_id,
            "contract": self.contract,
            "expected": self.expected,
            "observed": self.observed,
            "forced_decision": ABSTAIN,
        }


class ShadowMonitor:
    """Passive shadow path re-checking critical steps against contracts.

    The monitor is attached by the caller (``manager.shadow = ...``);
    the production path stays unchanged while no monitor is attached.
    """

    def __init__(self) -> None:
        self._pending: list[ShadowDivergence] = []
        self._recorded: list[ShadowDivergence] = []

    @property
    def forced_decision(self) -> str:
        """``ABSTAIN`` once a divergence was observed, otherwise empty."""
        return ABSTAIN if self._recorded else ""

    @property
    def divergences(self) -> list[ShadowDivergence]:
        """All divergences observed so far."""
        return list(self._recorded)

    def observe(
        self,
        step: WorkflowStep,
        result: StepResult,
        current_state: str,
    ) -> ShadowDivergence | None:
        """Re-check one completed step against the shadow contracts.

        Args:
            step: The step that was executed.
            result: The recorded step result.
            current_state: The case state after the step.

        Returns:
            The divergence observed for this step, or ``None`` when the
            step satisfies every contract.
        """

        from kernel.orchestrator import StepStatus  # noqa: PLC0415 - cycle-safe

        divergence: ShadowDivergence | None = None
        if result.status != StepStatus.DONE:
            divergence = ShadowDivergence(
                step_id=step.step_id,
                contract="status-done",
                expected=StepStatus.DONE,
                observed=str(result.status),
            )
        elif result.step_id != step.step_id or result.role != step.role:
            divergence = ShadowDivergence(
                step_id=step.step_id,
                contract="step-identity",
                expected=f"{step.step_id}:{step.role}",
                observed=f"{result.step_id}:{result.role}",
            )
        elif current_state != step.target_state:
            divergence = ShadowDivergence(
                step_id=step.step_id,
                contract="state-target",
                expected=step.target_state,
                observed=current_state,
            )
        if divergence is not None:
            self._recorded.append(divergence)
            self._pending.append(divergence)
        return divergence

    async def write_evidence(self, chain: CaseChain) -> int:
        """Write the pending divergences to *chain* as Evidence.

        Each pending divergence is appended once as a
        ``shadow-divergence`` record through the standard append helper.

        Args:
            chain: The case chain the evidence is written to.

        Returns:
            The number of Evidence records written.
        """
        from kernel.ledger.records import Actor  # noqa: PLC0415 - cycle-safe

        written = 0
        actor = Actor(kind="SYSTEM", id="SYSTEM-SHADOW")
        while self._pending:
            divergence = self._pending.pop(0)
            await chain.append(
                stage=_SHADOW_STAGE,
                actor=actor,
                record_type=SHADOW_RECORD_TYPE,
                payload=divergence.to_payload(),
            )
            written += 1
        return written
