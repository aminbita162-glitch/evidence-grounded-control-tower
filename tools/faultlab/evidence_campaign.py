"""Evidence-linked chaos campaigns with bounded outcomes (ELEV-12 Item 7).

A campaign injects a reproducible sequence of SYNTHETIC faults.  Every
injected fault must produce a bounded outcome — ABSTAIN or ESCALATE —
and a fault that yields any other value (ALLOW above all) is a
violation: the campaign records the fail-closed outcome ESCALATE and
flags the violation.  Each fault and its outcome are written to a case
chain as Evidence carrying the campaign hash, and the campaign's
resilience delta is a deterministic function of the campaign
definition and its observed outcomes.

Spec: ELEV-12 Item 7; Part 3 §3.16.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from kernel.ledger.chain import CaseChain
    from kernel.ledger.records import LedgerRecord

__all__ = [
    "CAMPAIGN_RECORD_TYPE",
    "BOUNDED_OUTCOMES",
    "CampaignFault",
    "FaultOutcome",
    "Violation",
    "EvidenceCampaign",
    "resilience_delta",
]

#: Record type written for one injected fault and its outcome.
CAMPAIGN_RECORD_TYPE = "fault-outcome"

#: The bounded outcome vocabulary of an injected fault.
BOUNDED_OUTCOMES: frozenset[str] = frozenset({"ABSTAIN", "ESCALATE"})

#: Stage label of the campaign evidence records.
_CAMPAIGN_STAGE = "FaultLab"

#: Handler that simulates one injected fault and returns its outcome.
FaultHandler = Callable[[], str]

Outcome = Literal["ABSTAIN", "ESCALATE"]


class Violation(Exception):
    """Raised when a fault registration or outcome leaves the bounds."""


@dataclass(frozen=True)
class CampaignFault:
    """One registered fault of a campaign.

    Attributes:
        name: The fault name.
        kill_point: The kill point the fault is injected at.
        expected_outcome: The bounded outcome the fault must produce.
    """

    name: str
    kill_point: str
    expected_outcome: str


@dataclass(frozen=True)
class FaultOutcome:
    """The observed outcome of one injected fault.

    Attributes:
        fault: The fault that was injected.
        outcome: The bounded outcome recorded for the fault.
        violated: True when the raw outcome left the bounded
            vocabulary and the campaign forced the fail-closed
            outcome.
    """

    fault: CampaignFault
    outcome: str
    violated: bool


@dataclass
class EvidenceCampaign:
    """A reproducible chaos campaign with bounded outcomes.

    Attributes:
        campaign_id: The campaign identifier.
        seed: The campaign seed; identical definitions and seeds
            reproduce identical campaign hashes and deltas.
    """

    campaign_id: str
    seed: str
    _faults: dict[str, CampaignFault] = field(default_factory=dict)
    _handlers: dict[str, FaultHandler] = field(default_factory=dict)
    _outcomes: list[FaultOutcome] = field(default_factory=list)

    def register_fault(
        self,
        name: str,
        kill_point: str,
        expected_outcome: str,
        handler: FaultHandler | None = None,
    ) -> CampaignFault:
        """Register one fault with its bounded expected outcome.

        Args:
            name: The fault name.
            kill_point: The kill point the fault is injected at.
            expected_outcome: The outcome the fault must produce;
                must be ABSTAIN or ESCALATE.
            handler: An optional SYNTHETIC handler simulating the
                fault; without one the expected outcome stands.

        Returns:
            The registered :class:`CampaignFault`.

        Raises:
            Violation: When the expected outcome is outside the
                bounded vocabulary.
        """
        if expected_outcome not in BOUNDED_OUTCOMES:
            raise Violation(f"unbounded expected outcome: {expected_outcome}")
        fault = CampaignFault(
            name=name,
            kill_point=kill_point,
            expected_outcome=expected_outcome,
        )
        self._faults[name] = fault
        if handler is not None:
            self._handlers[name] = handler
        return fault

    def inject(self, name: str) -> FaultOutcome:
        """Inject one registered fault and record its bounded outcome.

        A raw outcome outside the bounded vocabulary is a violation:
        the recorded outcome is the fail-closed ESCALATE and the
        observation is flagged.

        Args:
            name: The registered fault to inject.

        Returns:
            The observed :class:`FaultOutcome`.

        Raises:
            Violation: When the fault is not registered.
        """
        fault = self._faults.get(name)
        if fault is None:
            raise Violation(f"unknown fault: {name}")
        handler = self._handlers.get(name)
        raw = handler() if handler is not None else fault.expected_outcome
        if raw in BOUNDED_OUTCOMES:
            outcome = FaultOutcome(fault=fault, outcome=raw, violated=False)
        else:
            outcome = FaultOutcome(fault=fault, outcome="ESCALATE", violated=True)
        self._outcomes.append(outcome)
        return outcome

    def run(self) -> list[FaultOutcome]:
        """Inject every registered fault in name order."""
        self._outcomes.clear()
        for name in sorted(self._faults):
            self.inject(name)
        return list(self._outcomes)

    @property
    def outcomes(self) -> list[FaultOutcome]:
        """The observed outcomes, in injection order."""
        return list(self._outcomes)

    def campaign_hash(self) -> str:
        """Return the deterministic hash of the campaign definition.

        ``H(canonical({id, seed, faults}))`` — the observed outcomes
        are not part of the definition.
        """
        definition = {
            "campaign_id": self.campaign_id,
            "seed": self.seed,
            "faults": [
                {
                    "name": fault.name,
                    "kill_point": fault.kill_point,
                    "expected_outcome": fault.expected_outcome,
                }
                for fault in sorted(self._faults.values(), key=lambda f: f.name)
            ],
        }
        canonical = json.dumps(definition, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def resilience_delta(campaign: EvidenceCampaign) -> float:
    """Return the reproducible resilience delta of a run campaign.

    The delta is the share of injected faults whose observed outcome is
    bounded and matches the registered expectation.  A fault whose raw
    outcome left the bounds drags the delta down even though the
    recorded outcome is fail-closed.  A campaign without faults has
    the delta 0.0 — no injected fault, no demonstrated resilience.

    Args:
        campaign: The campaign whose observed outcomes are measured.

    Returns:
        The delta in ``[0.0, 1.0]``.
    """
    outcomes = campaign.outcomes
    if not outcomes:
        return 0.0
    sound = sum(
        1
        for observed in outcomes
        if not observed.violated and observed.outcome == observed.fault.expected_outcome
    )
    return sound / len(outcomes)


async def write_campaign_evidence(
    chain: CaseChain,
    campaign: EvidenceCampaign,
) -> list[LedgerRecord]:
    """Write each injected fault and its outcome to *chain* as Evidence.

    One ``fault-outcome`` record per fault, each carrying the campaign
    id and the campaign hash.

    Args:
        chain: The case chain the campaign evidence is written to.
        campaign: The run campaign whose outcomes are recorded.

    Returns:
        The appended evidence records, in outcome order.
    """
    from kernel.ledger.records import Actor  # noqa: PLC0415 - cycle-safe

    actor = Actor(kind="SYSTEM", id="SYSTEM-FAULTLAB")
    campaign_hash = campaign.campaign_hash()
    records: list[LedgerRecord] = []
    for observed in campaign.outcomes:
        record = await chain.append(
            stage=_CAMPAIGN_STAGE,
            actor=actor,
            record_type=CAMPAIGN_RECORD_TYPE,
            payload={
                "campaign_id": campaign.campaign_id,
                "campaign_hash": campaign_hash,
                "fault": observed.fault.name,
                "kill_point": observed.fault.kill_point,
                "outcome": observed.outcome,
                "violated": observed.violated,
            },
        )
        records.append(record)
    return records
