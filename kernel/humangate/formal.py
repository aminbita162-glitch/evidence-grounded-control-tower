"""Formal Human Gate state machine (ELEV-12 Item 11).

The formal gate is the explicit state machine behind the Human Gate:
starting from ``AWAITING_REVIEW``, the actions APPROVE, REJECT and
OVERRIDE move the gate to ``APPROVED``, ``REJECTED`` or ``OVERRIDDEN``.
Every state is terminal except ``AWAITING_REVIEW`` — a decided gate
accepts no further transition, fail-closed.  Each applied transition
can be written to the case chain as Evidence through the standard
append helper.

Spec: ELEV-12 Item 11; Part 3 §3.5, §3.9.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from kernel.ledger.chain import CaseChain
    from kernel.ledger.records import LedgerRecord

__all__ = [
    "GATE_TRANSITIONS",
    "GATE_RECORD_TYPE",
    "AWAITING_REVIEW",
    "GateState",
    "GateAction",
    "GateTransition",
    "GateStateError",
    "FormalGate",
]

#: The state a fresh gate waits in.
AWAITING_REVIEW = "AWAITING_REVIEW"

#: The closed gate-state vocabulary.
GateState = Literal["AWAITING_REVIEW", "APPROVED", "REJECTED", "OVERRIDDEN"]

#: The closed gate-action vocabulary.
GateAction = Literal["APPROVE", "REJECT", "OVERRIDE"]

#: The explicit transition table: (state, action) -> next state.
GATE_TRANSITIONS: dict[tuple[str, str], str] = {
    (AWAITING_REVIEW, "APPROVE"): "APPROVED",
    (AWAITING_REVIEW, "REJECT"): "REJECTED",
    (AWAITING_REVIEW, "OVERRIDE"): "OVERRIDDEN",
}

#: The actions a gate in AWAITING_REVIEW accepts.
GATE_ACTIONS: tuple[str, ...] = ("APPROVE", "REJECT", "OVERRIDE")

#: Record type written for one applied gate transition.
GATE_RECORD_TYPE = "gate-transition"

#: Stage label of the gate transition record.
_GATE_STAGE = "HumanGate"


class GateStateError(Exception):
    """Raised when a gate transition is not in the state machine."""


@dataclass(frozen=True)
class GateTransition:
    """One applied gate transition.

    Attributes:
        case_id: The case the gate belongs to.
        from_state: The state the gate moved from.
        action: The applied action.
        to_state: The state the gate moved to.
        reviewer_id: The reviewer that acted.
        reviewer_role: The reviewer's role.
        proposal_hash: The proposal hash the action is bound to.
    """

    case_id: str
    from_state: str
    action: str
    to_state: str
    reviewer_id: str
    reviewer_role: str
    proposal_hash: str

    def to_payload(self) -> dict[str, object]:
        """Return the Evidence payload of this transition."""
        return {
            "case_id": self.case_id,
            "from_state": self.from_state,
            "action": self.action,
            "to_state": self.to_state,
            "reviewer_id": self.reviewer_id,
            "reviewer_role": self.reviewer_role,
            "proposal_hash": self.proposal_hash,
        }


class FormalGate:
    """The explicit Human Gate state machine of one case.

    The gate starts in :data:`AWAITING_REVIEW`; each accepted action
    moves it to its terminal state.  A decided gate accepts no further
    action.
    """

    def __init__(self, case_id: str) -> None:
        self._case_id = case_id
        self._state = AWAITING_REVIEW
        self._transitions: list[GateTransition] = []

    @property
    def case_id(self) -> str:
        """The case the gate belongs to."""
        return self._case_id

    @property
    def state(self) -> str:
        """The current gate state."""
        return self._state

    @property
    def transitions(self) -> list[GateTransition]:
        """The applied transitions, oldest to newest."""
        return list(self._transitions)

    def allowed_actions(self) -> tuple[str, ...]:
        """Return the actions the current state accepts."""
        return tuple(action for (state, action) in GATE_TRANSITIONS if state == self._state)

    def can_transition(self, action: str) -> bool:
        """Return True when *action* is allowed in the current state.

        Args:
            action: The action to check.

        Returns:
            True when the explicit table has a transition for the
            current state and the action.
        """
        return (self._state, action) in GATE_TRANSITIONS

    def apply(
        self,
        action: str,
        reviewer_id: str,
        reviewer_role: str,
        proposal_hash: str,
    ) -> GateTransition:
        """Apply one gate transition.

        Args:
            action: The action to apply.
            reviewer_id: The reviewer that acts.
            reviewer_role: The reviewer's role.
            proposal_hash: The proposal hash the action is bound to.

        Returns:
            The applied :class:`GateTransition`.

        Raises:
            GateStateError: When the reviewer identity is missing or
                the transition is not in the state machine (unknown
                action, or a decided gate).
        """
        if not reviewer_id or not reviewer_role:
            raise GateStateError("reviewer identity and role required")
        if not proposal_hash:
            raise GateStateError("proposal hash required")
        next_state = GATE_TRANSITIONS.get((self._state, action))
        if next_state is None:
            if action not in GATE_ACTIONS:
                raise GateStateError(f"unknown gate action: {action}")
            raise GateStateError(f"gate is {self._state}; the action {action} is not accepted")
        transition = GateTransition(
            case_id=self._case_id,
            from_state=self._state,
            action=action,
            to_state=next_state,
            reviewer_id=reviewer_id,
            reviewer_role=reviewer_role,
            proposal_hash=proposal_hash,
        )
        self._state = next_state
        self._transitions.append(transition)
        return transition


async def write_gate_transition_evidence(
    chain: CaseChain,
    transition: GateTransition,
) -> LedgerRecord:
    """Write one applied gate transition to *chain* as Evidence.

    Args:
        chain: The case chain the transition evidence is written to.
        transition: The applied transition to record.

    Returns:
        The appended evidence record.
    """
    from kernel.ledger.records import Actor  # noqa: PLC0415 - cycle-safe

    actor = Actor(kind="HUMAN", id=transition.reviewer_id)
    return await chain.append(
        stage=_GATE_STAGE,
        actor=actor,
        record_type=GATE_RECORD_TYPE,
        payload=transition.to_payload(),
    )
