"""Formal pre/post contracts for registered capabilities (ELEV-12 Item 10).

Each registered capability carries a pre/post contract derived from its
existing behavior: the precondition narrows the declared input model, the
postcondition re-checks the output invariants the capability already
guarantees — a closed decision vocabulary and string reason codes.  The
checks are pure assertions over the recorded SYNTHETIC fixtures and
golden scenarios; no contract invents new behavior.

A contract result is Evidence: :func:`write_contract_evidence` appends a
``contract-result`` record on a case chain through the standard append
helper.  Fail-closed: an unknown capability, a wrong-typed input or a
wrong-typed result leaves the contract unsatisfied and forces ABSTAIN.

Spec: ELEV-12 Item 10; Part 3 §3.5.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from kernel.ledger.monitors import ABSTAIN
from kernel.types.decision import DecisionValue

if TYPE_CHECKING:
    from kernel.ledger.chain import CaseChain
    from kernel.ledger.records import LedgerRecord

__all__ = [
    "CONTRACT_RECORD_TYPE",
    "ContractResult",
    "check_contract",
    "registered_capabilities",
    "write_contract_evidence",
]

#: Record type written for a checked contract.
CONTRACT_RECORD_TYPE = "contract-result"

#: Stage label of the contract evidence record.
_CONTRACT_STAGE = "Formal"

#: Closed decision vocabulary shared by the capabilities.
_DECISION_NAMES = frozenset(DecisionValue.__members__)


@dataclass(frozen=True)
class ContractResult:
    """The outcome of checking one capability contract.

    Attributes:
        capability_id: The capability the contract belongs to.
        satisfied: True when pre- and postconditions hold.
        detail: Which condition failed, or ``ok``.
    """

    capability_id: str
    satisfied: bool
    detail: str


def _reasons_are_strings(values: object) -> bool:
    """Return True when *values* is a list of strings."""
    if not isinstance(values, list):
        return False
    return all(isinstance(item, str) for item in values)


def _check_k01(inputs: object, result: object) -> tuple[bool, str]:
    """Check the K01 screening contract."""
    from capabilities.k01.screening import CaseFacts, ScreeningEvaluation

    if not isinstance(inputs, CaseFacts):
        return False, "precondition failed: inputs are not K01 case facts"
    if not isinstance(result, ScreeningEvaluation):
        return False, "postcondition failed: result is not a screening evaluation"
    decision = result.report.decision
    if decision.name not in _DECISION_NAMES:
        return False, "postcondition failed: decision outside the closed vocabulary"
    if not _reasons_are_strings(list(result.report.reasons)):
        return False, "postcondition failed: reasons are not string codes"
    return True, "ok"


def _check_k02(inputs: object, result: object) -> tuple[bool, str]:
    """Check the K02 credential contract."""
    from capabilities.k02 import CaseFacts, CredentialReport

    if not isinstance(inputs, CaseFacts):
        return False, "precondition failed: inputs are not K02 case facts"
    if not isinstance(result, CredentialReport):
        return False, "postcondition failed: result is not a credential report"
    if result.decision.name not in _DECISION_NAMES:
        return False, "postcondition failed: decision outside the closed vocabulary"
    if not _reasons_are_strings(list(result.reasons)):
        return False, "postcondition failed: reasons are not string codes"
    return True, "ok"


def _check_l01(inputs: object, result: object) -> tuple[bool, str]:
    """Check the L01 invoice audit contract."""
    from capabilities.l01 import InvoiceAudit
    from capabilities.l01.registration import AuditInput

    if not isinstance(inputs, AuditInput):
        return False, "precondition failed: inputs are not an L01 audit input"
    if not isinstance(result, InvoiceAudit):
        return False, "postcondition failed: result is not an invoice audit"
    if result.outcome.name not in _DECISION_NAMES:
        return False, "postcondition failed: outcome outside the closed vocabulary"
    if not _reasons_are_strings(list(result.reason_codes)):
        return False, "postcondition failed: reason codes are not strings"
    return True, "ok"


#: Registered capability contracts (ELEV-12 Item 10).
_CONTRACTS: dict[str, Callable[[object, object], tuple[bool, str]]] = {
    "K01": _check_k01,
    "K02": _check_k02,
    "L01": _check_l01,
}


def registered_capabilities() -> tuple[str, ...]:
    """Return the capability ids with a registered contract."""
    return tuple(sorted(_CONTRACTS))


def check_contract(capability_id: str, inputs: object, result: object) -> ContractResult:
    """Check the registered contract of *capability_id*.

    Args:
        capability_id: The capability the inputs and result belong to.
        inputs: The capability input model instance.
        result: The capability output model instance.

    Returns:
        A :class:`ContractResult`; unknown capabilities fail closed.
    """
    check = _CONTRACTS.get(capability_id)
    if check is None:
        return ContractResult(
            capability_id=capability_id,
            satisfied=False,
            detail="precondition failed: no registered contract",
        )
    satisfied, detail = check(inputs, result)
    return ContractResult(capability_id=capability_id, satisfied=satisfied, detail=detail)


async def write_contract_evidence(
    chain: CaseChain,
    result: ContractResult,
) -> LedgerRecord:
    """Write a contract result to *chain* as Evidence.

    An unsatisfied contract carries ``forced_decision`` ABSTAIN; a
    satisfied contract carries an empty forced decision.

    Args:
        chain: The case chain the evidence is written to.
        result: The contract result to record.

    Returns:
        The appended evidence record.
    """
    from kernel.ledger.records import Actor  # noqa: PLC0415 - cycle-safe

    actor = Actor(kind="SYSTEM", id="SYSTEM-FORMAL")
    forced = "" if result.satisfied else ABSTAIN
    return await chain.append(
        stage=_CONTRACT_STAGE,
        actor=actor,
        record_type=CONTRACT_RECORD_TYPE,
        payload={
            "capability_id": result.capability_id,
            "satisfied": result.satisfied,
            "detail": result.detail,
            "forced_decision": forced,
        },
    )
