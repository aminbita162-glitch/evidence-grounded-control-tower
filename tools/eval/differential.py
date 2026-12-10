"""Evidence-bound differential testing (ELEV-12 Item 12).

The differential harness compares the production outcome of a
SYNTHETIC case with the outcome of an independent reference
implementation and writes every discrepancy to a case chain as
Evidence.  The harness is generic: the caller supplies the two
outcomes; the reference itself lives outside the production tree and
is imported by the test house alone.

Spec: ELEV-12 Item 12; Part 3 §3.5.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from kernel.ledger.chain import CaseChain
    from kernel.ledger.records import LedgerRecord

__all__ = [
    "DIFFERENTIAL_RECORD_TYPE",
    "Discrepancy",
    "compare_outcomes",
    "write_discrepancy_evidence",
]

#: Record type written when production and reference disagree.
DIFFERENTIAL_RECORD_TYPE = "differential-discrepancy"

#: Stage label of the discrepancy record.
_DIFFERENTIAL_STAGE = "Differential"


@dataclass(frozen=True)
class Discrepancy:
    """A disagreement between production and the reference.

    Attributes:
        case_id: The SYNTHETIC case identifier the outcomes belong to.
        production_outcome: The production decision value.
        reference_outcome: The reference decision value.
        reference_version: The version of the reference implementation.
    """

    case_id: str
    production_outcome: str
    reference_outcome: str
    reference_version: str

    def to_payload(self) -> dict[str, object]:
        """Return the Evidence payload of this discrepancy."""
        return {
            "case_id": self.case_id,
            "production_outcome": self.production_outcome,
            "reference_outcome": self.reference_outcome,
            "reference_version": self.reference_version,
        }


def compare_outcomes(
    case_id: str,
    production_outcome: str,
    reference_outcome: str,
    reference_version: str,
) -> Discrepancy | None:
    """Compare the production and reference outcomes of one case.

    Args:
        case_id: The SYNTHETIC case identifier.
        production_outcome: The production decision value.
        reference_outcome: The reference decision value.
        reference_version: The version of the reference implementation.

    Returns:
        A :class:`Discrepancy` when the outcomes differ, otherwise
        ``None``.
    """
    if production_outcome == reference_outcome:
        return None
    return Discrepancy(
        case_id=case_id,
        production_outcome=production_outcome,
        reference_outcome=reference_outcome,
        reference_version=reference_version,
    )


async def write_discrepancy_evidence(
    chain: CaseChain,
    discrepancy: Discrepancy,
) -> LedgerRecord:
    """Write one discrepancy to *chain* as Evidence.

    Args:
        chain: The case chain the discrepancy evidence is written to.
        discrepancy: The discrepancy to record.

    Returns:
        The appended evidence record.
    """
    from kernel.ledger.records import Actor  # noqa: PLC0415 - cycle-safe

    actor = Actor(kind="SYSTEM", id="SYSTEM-DIFFERENTIAL")
    return await chain.append(
        stage=_DIFFERENTIAL_STAGE,
        actor=actor,
        record_type=DIFFERENTIAL_RECORD_TYPE,
        payload=discrepancy.to_payload(),
    )
