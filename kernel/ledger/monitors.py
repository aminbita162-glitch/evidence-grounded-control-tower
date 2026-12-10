"""Runtime ledger monitors attached to the case chain (ELEV-12 I02).

A :class:`CaseMonitor` observes every successful append on a case chain
and evaluates the past-time safety monitors of
:mod:`kernel.ledger.temporal` over the growing timeline.  When a monitor
fires, the monitor writes a ``monitor-violation`` Evidence record on the
same chain through the standard append helper and forces the outcome to
ABSTAIN — a chain with a monitor violation never supports ALLOW.

The chain calls :func:`notify` after every successful append (the single
append-path hook); with no monitor attached the call is a no-op and the
chain behaves exactly as before.

Spec: ELEV-12 Item 2; Part 3 §3.5.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, cast

from kernel.ledger.records import Actor, LedgerRecord
from kernel.ledger.temporal import (
    MonitorFinding,
    TimelineEvent,
    evaluate_timeline,
)

if TYPE_CHECKING:
    from kernel.ledger.chain import CaseChain

__all__ = [
    "ABSTAIN",
    "MONITOR_RECORD_TYPE",
    "CaseMonitor",
    "MonitorOutcome",
    "attach",
    "detach",
    "notify",
]

#: The forced decision value a monitor violation produces.
ABSTAIN = "ABSTAIN"

#: Record type written when a monitor fires.
MONITOR_RECORD_TYPE = "monitor-violation"

#: Stage label of the monitor evidence record.
_MONITOR_STAGE = "Monitor"

#: Attribute the attached monitor is stored under on the chain.
_MONITOR_ATTRIBUTE = "ledger_monitor"

_SYSTEM_ACTOR = Actor(kind="SYSTEM", id="SYSTEM-MONITOR")


class MonitorOutcome:
    """Outcome of observing one appended record.

    Attributes:
        forced_decision: ``ABSTAIN`` when a violation fired, otherwise
            an empty string.
        findings: The findings that fired for the appended record.
    """

    __slots__ = ("forced_decision", "findings")

    def __init__(self, forced_decision: str, findings: list[MonitorFinding]) -> None:
        self.forced_decision = forced_decision
        self.findings = findings


class CaseMonitor:
    """Runtime past-time monitor over one case chain.

    The monitor keeps the event timeline (record plus payload per
    append) and re-evaluates the safety monitors after every append.
    Findings already recorded on the chain are reported once.
    """

    def __init__(self, chain: CaseChain) -> None:
        self._chain = chain
        self._events: list[TimelineEvent] = []
        self._recorded: list[MonitorFinding] = []
        self._writing = False

    @property
    def forced_decision(self) -> str:
        """``ABSTAIN`` once a violation has fired, otherwise empty."""
        return ABSTAIN if self._recorded else ""

    @property
    def findings(self) -> list[MonitorFinding]:
        """All findings recorded so far."""
        return list(self._recorded)

    async def observe(
        self,
        record: LedgerRecord,
        payload: Mapping[str, object],
    ) -> MonitorOutcome:
        """Observe one appended record and enforce the monitors.

        Args:
            record: The record that was appended.
            payload: The payload that produced the record.

        Returns:
            The outcome of the observation.  When new findings fire,
            a ``monitor-violation`` Evidence record is appended on the
            chain first.
        """
        self._events.append(TimelineEvent(record=record, payload=payload))
        if self._writing or record.record_type == MONITOR_RECORD_TYPE:
            return MonitorOutcome(self.forced_decision, [])
        new_findings = [f for f in evaluate_timeline(self._events) if f not in self._recorded]
        if not new_findings:
            return MonitorOutcome(self.forced_decision, [])
        self._writing = True
        try:
            for finding in new_findings:
                await self._chain.append(
                    stage=_MONITOR_STAGE,
                    actor=_SYSTEM_ACTOR,
                    record_type=MONITOR_RECORD_TYPE,
                    payload={
                        "kind": finding.kind,
                        "seq": finding.seq,
                        "detail": finding.detail,
                        "forced_decision": ABSTAIN,
                    },
                )
        finally:
            self._writing = False
        self._recorded.extend(new_findings)
        return MonitorOutcome(ABSTAIN, new_findings)


def attach(chain: CaseChain) -> CaseMonitor:
    """Attach a runtime monitor to *chain* and return it.

    Args:
        chain: The case chain to monitor.

    Returns:
        The attached :class:`CaseMonitor`.
    """
    monitor = CaseMonitor(chain)
    setattr(chain, _MONITOR_ATTRIBUTE, monitor)
    return monitor


def detach(chain: CaseChain) -> None:
    """Detach the runtime monitor from *chain*, if one is attached."""
    if hasattr(chain, _MONITOR_ATTRIBUTE):
        delattr(chain, _MONITOR_ATTRIBUTE)


async def notify(
    chain: CaseChain,
    record: LedgerRecord,
    payload: Mapping[str, object],
) -> MonitorOutcome | None:
    """The append-path hook: forward the record to an attached monitor.

    With no monitor attached this is a no-op and returns ``None``, so a
    plain chain behaves exactly as before.

    Args:
        chain: The chain that appended the record.
        record: The appended record.
        payload: The payload that produced the record.

    Returns:
        The monitor outcome, or ``None`` when no monitor is attached.
    """
    monitor = cast("CaseMonitor | None", getattr(chain, _MONITOR_ATTRIBUTE, None))
    if monitor is None:
        return None
    return await monitor.observe(record, payload)
