"""Past-time temporal-logic safety monitors over ledger timelines (ELEV-12 I02).

The functions here evaluate the safety conditions of the evidence ledger
as past-time temporal properties over an ordered timeline of events.  An
event pairs a :class:`~kernel.ledger.records.LedgerRecord` with the payload
that produced it.  Every function is pure and deterministic: the same
timeline always yields the same findings, so a monitor result can be
replayed and checked offline.

Monitors
--------
``sequence_continuity``
    The timeline is gap-free (``seq`` starts at 1 and increases by 1),
    the first ``prev_hash`` is the zero hash, every later ``prev_hash``
    equals the previous record's ``record_hash``, and every
    ``record_hash`` re-derives from the record content.
``allow_after_hold``
    No ALLOW Decision appears while a HOLD Decision is unresolved.  A
    HOLD is resolved by a later Human-Gate approval record with outcome
    APPROVE.
``budget_non_exceedance``
    The cumulative usage declared per budget meter on the chain never
    exceeds the declared limit for that meter.

Spec: ELEV-12 Item 2; Part 3 §3.5.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

from kernel.ledger.records import (
    ZERO_HASH,
    LedgerRecord,
    compute_record_hash,
)

__all__ = [
    "MONITOR_KINDS",
    "MonitorFinding",
    "TimelineEvent",
    "check_allow_after_hold",
    "check_budget_non_exceedance",
    "check_sequence_continuity",
    "evaluate_timeline",
]

#: Closed monitor-kind vocabulary for findings.
MONITOR_KINDS: tuple[str, ...] = (
    "allow-after-hold",
    "sequence-discontinuity",
    "budget-exceedance",
)

MonitorKind = Literal[
    "allow-after-hold",
    "sequence-discontinuity",
    "budget-exceedance",
]

#: Record type of a Decision record.
_DECISION_RECORD_TYPE = "decision"

#: Record type of a Human-Gate approval record.
_APPROVAL_RECORD_TYPE = "approval"

#: Payload key carrying the decision value of a Decision record.
_DECISION_KEY = "decision"

#: Payload key carrying the gate outcome of an approval record.
_OUTCOME_KEY = "outcome"


@dataclass(frozen=True)
class TimelineEvent:
    """One ledger record paired with the payload that produced it.

    Attributes:
        record: The appended ledger record.
        payload: The payload mapping that produced the record.
    """

    record: LedgerRecord
    payload: Mapping[str, object]


@dataclass(frozen=True)
class MonitorFinding:
    """A past-time safety monitor violation.

    Attributes:
        kind: The monitor that fired (one of :data:`MONITOR_KINDS`).
        seq: Sequence number of the offending record.
        detail: Human-readable description of the violation.
    """

    kind: MonitorKind
    seq: int
    detail: str


def _decision_value(event: TimelineEvent) -> str | None:
    """Return the decision value when the event is a Decision record."""
    if event.record.record_type != _DECISION_RECORD_TYPE:
        return None
    value = event.payload.get(_DECISION_KEY)
    if isinstance(value, str):
        return value
    return None


def _is_human_gate_approval(event: TimelineEvent) -> bool:
    """Return True when the event is an APPROVE Human-Gate record."""
    if event.record.record_type != _APPROVAL_RECORD_TYPE:
        return False
    outcome = event.payload.get(_OUTCOME_KEY)
    return isinstance(outcome, str) and outcome == "APPROVE"


def check_sequence_continuity(events: Sequence[TimelineEvent]) -> list[MonitorFinding]:
    """Check that the timeline is gap-free and hash-chained.

    A gap in the sequence numbers, a broken ``prev_hash`` link, a wrong
    zero-hash start, or a ``record_hash`` that no longer re-derives from
    the record content is a violation.

    Args:
        events: The ordered timeline (append order).

    Returns:
        Findings for every discontinuity detected.
    """
    findings: list[MonitorFinding] = []
    previous: LedgerRecord | None = None
    for event in events:
        record = event.record
        expected_seq = 1 if previous is None else previous.seq + 1
        if record.seq != expected_seq:
            findings.append(
                MonitorFinding(
                    kind="sequence-discontinuity",
                    seq=record.seq,
                    detail=f"sequence gap: expected seq {expected_seq}",
                )
            )
        expected_prev = ZERO_HASH if previous is None else previous.record_hash
        if record.prev_hash != expected_prev:
            findings.append(
                MonitorFinding(
                    kind="sequence-discontinuity",
                    seq=record.seq,
                    detail="prev_hash does not link to the previous record",
                )
            )
        recomputed = compute_record_hash(record.to_hash_dict(), record.prev_hash)
        if recomputed != record.record_hash:
            findings.append(
                MonitorFinding(
                    kind="sequence-discontinuity",
                    seq=record.seq,
                    detail="record_hash does not re-derive from the record content",
                )
            )
        previous = record
    return findings


def check_allow_after_hold(events: Sequence[TimelineEvent]) -> list[MonitorFinding]:
    """Check that no ALLOW follows an unresolved HOLD without gate evidence.

    A HOLD Decision stays unresolved until an APPROVE Human-Gate record
    appears later in the timeline.  An ALLOW Decision that appears while a
    HOLD is unresolved is a violation.

    Args:
        events: The ordered timeline (append order).

    Returns:
        Findings for every ALLOW-after-HOLD violation detected.
    """
    findings: list[MonitorFinding] = []
    unresolved_hold_seq: int | None = None
    for event in events:
        if _is_human_gate_approval(event):
            unresolved_hold_seq = None
            continue
        decision = _decision_value(event)
        if decision == "HOLD":
            if unresolved_hold_seq is None:
                unresolved_hold_seq = event.record.seq
            continue
        if decision == "ALLOW" and unresolved_hold_seq is not None:
            findings.append(
                MonitorFinding(
                    kind="allow-after-hold",
                    seq=event.record.seq,
                    detail=(
                        f"ALLOW at seq {event.record.seq} follows unresolved "
                        f"HOLD at seq {unresolved_hold_seq} without gate evidence"
                    ),
                )
            )
    return findings


def check_budget_non_exceedance(
    events: Sequence[TimelineEvent],
) -> list[MonitorFinding]:
    """Check that cumulative budget usage per meter stays within its limit.

    A record declares budget usage when its payload carries string keys
    ``budget_meter``, ``budget_used`` and ``budget_limit`` with numeric
    usage and limit values.  Usage accumulates per meter across the whole
    timeline; the cumulative total passing the declared limit is a
    violation.

    Args:
        events: The ordered timeline (append order).

    Returns:
        Findings for every budget exceedance detected.
    """
    findings: list[MonitorFinding] = []
    used_per_meter: dict[str, float] = {}
    for event in events:
        meter = event.payload.get("budget_meter")
        used = event.payload.get("budget_used")
        limit = event.payload.get("budget_limit")
        if not isinstance(meter, str):
            continue
        if not isinstance(used, (int, float)) or not isinstance(limit, (int, float)):
            continue
        total = used_per_meter.get(meter, 0.0) + float(used)
        used_per_meter[meter] = total
        if total > float(limit):
            findings.append(
                MonitorFinding(
                    kind="budget-exceedance",
                    seq=event.record.seq,
                    detail=(
                        f"budget meter {meter} cumulative usage {total:g} "
                        f"exceeds limit {float(limit):g}"
                    ),
                )
            )
    return findings


def evaluate_timeline(events: Sequence[TimelineEvent]) -> list[MonitorFinding]:
    """Run every past-time monitor over the timeline.

    Args:
        events: The ordered timeline (append order).

    Returns:
        All findings, in monitor order (continuity, gate, budget).
    """
    findings: list[MonitorFinding] = []
    findings.extend(check_sequence_continuity(events))
    findings.extend(check_allow_after_hold(events))
    findings.extend(check_budget_non_exceedance(events))
    return findings
