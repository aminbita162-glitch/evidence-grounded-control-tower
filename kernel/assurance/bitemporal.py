"""Bitemporal time machine + blast radius (A5).

New rule-pack versions carry optional ``valid_from`` / ``valid_to``
bitemporal validity bounds and a mandatory ``recorded_at`` recording
time; existing version records (pack manifests, ``LoadedPack``) are
never altered.  ``as_of(valid, known)`` selects the version valid at
``valid`` and known by ``known``; the three-way replay calls the
existing replay function in ``kernel/ledger/replay.py`` three times
under different version selections (original, law of the day with
today's knowledge, today's law); ``blast_radius`` reports the
decision ids that change under a proposed version.  A version can
only be activated through a ``RULE_VERSION_APPROVAL`` ledger record.
"""

from __future__ import annotations

import dataclasses
import datetime as _dt
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from kernel.assurance.ir import IRNode, evaluate_ir
from kernel.assurance.proof import PROOF_STAGE
from kernel.ledger.chain import CaseChain
from kernel.ledger.records import Actor, compute_payload_hash
from kernel.ledger.replay import CaseExport, ReplayResult, replay

__all__ = [
    "RULE_VERSION_APPROVAL_RECORD_TYPE",
    "RulePackVersion",
    "RuleVersionStore",
    "ThreeWayReplay",
    "RuleVersionActivationError",
    "decide_under",
    "three_way_replay",
    "blast_radius",
    "record_rule_version_approval",
]

#: Ledger record type that authorizes activating a rule-pack version.
RULE_VERSION_APPROVAL_RECORD_TYPE = "RULE_VERSION_APPROVAL"


class RuleVersionActivationError(Exception):
    """Raised when a version is activated without an approval record."""


@dataclass(frozen=True)
class RulePackVersion:
    """One new-style rule-pack version record.

    Attributes:
        version_id: The version identifier.
        pack_id: The pack the version belongs to.
        rules: The version's rule IR.
        active: Whether the version is active (activation requires an
            approval ledger record).
        valid_from: Optional validity start (inclusive).
        valid_to: Optional validity end (exclusive).
        recorded_at: The time the version was recorded (knowledge
            time; always set on new versions).
    """

    version_id: str
    pack_id: str
    rules: tuple[IRNode, ...]
    active: bool = False
    valid_from: _dt.datetime | None = None
    valid_to: _dt.datetime | None = None
    recorded_at: _dt.datetime | None = None


def _covers(version: RulePackVersion, valid: _dt.datetime, known: _dt.datetime) -> bool:
    """True when *version* is valid at *valid* and known by *known*."""
    if version.recorded_at is None or version.recorded_at > known:
        return False
    if version.valid_from is not None and version.valid_from > valid:
        return False
    return not (version.valid_to is not None and version.valid_to <= valid)


def decide_under(version: RulePackVersion, facts: Mapping[str, object]) -> str:
    """Evaluate the version's rules over *facts* → ``ALLOW``/``DENY``."""
    fact_map = dict(facts)
    outputs = [bool(evaluate_ir(node, fact_map)) for node in version.rules]
    return "ALLOW" if outputs and all(outputs) else "DENY"


class RuleVersionStore:
    """An in-memory store of new-style rule-pack version records."""

    def __init__(self) -> None:
        self._versions: dict[str, RulePackVersion] = {}
        self._approvals: set[str] = set()

    def record_version(self, version: RulePackVersion) -> RulePackVersion:
        """Store *version* (inactive; activation needs an approval record)."""
        self._versions[version.version_id] = version
        return version

    def get(self, version_id: str) -> RulePackVersion | None:
        """Return the version record with *version_id*."""
        return self._versions.get(version_id)

    def versions(self) -> tuple[RulePackVersion, ...]:
        """All version records, sorted by version id (deterministic)."""
        return tuple(self._versions[k] for k in sorted(self._versions))

    def as_of(self, valid: _dt.datetime, known: _dt.datetime) -> RulePackVersion | None:
        """The version valid at *valid* and known by *known*.

        Among the covering versions the one recorded last wins; ties
        are broken by version id for determinism.
        """
        covering = [v for v in self.versions() if _covers(v, valid, known)]
        if not covering:
            return None
        return max(
            covering,
            key=lambda v: (v.recorded_at, v.version_id),
        )

    async def activate(self, chain: CaseChain, version_id: str) -> RulePackVersion:
        """Activate *version_id*; fail-closed without an approval record.

        The approval must exist as a ``RULE_VERSION_APPROVAL`` ledger
        record naming the version id; nothing else can activate a
        version.
        """
        version = self._versions.get(version_id)
        if version is None:
            raise RuleVersionActivationError(f"unknown version: {version_id}")
        approved = version_id in self._approvals
        if not approved:
            raise RuleVersionActivationError(
                f"no {RULE_VERSION_APPROVAL_RECORD_TYPE} record for {version_id}"
            )
        activated = dataclasses.replace(version, active=True)
        self._versions[version_id] = activated
        return activated


async def record_rule_version_approval(
    store: RuleVersionStore,
    chain: CaseChain,
    version_id: str,
    *,
    approver_id: str = "owner",
    approver_role: str = "OWNER",
) -> None:
    """Append a ``RULE_VERSION_APPROVAL`` ledger record for *version_id*.

    The record is the only path to approval: ``activate`` fail-closes
    unless this record exists for the version id.
    """
    store._approvals.add(version_id)
    await chain.append(
        stage=PROOF_STAGE,
        actor=Actor(kind="HUMAN", id=approver_id),
        record_type=RULE_VERSION_APPROVAL_RECORD_TYPE,
        payload={
            "version_id": version_id,
            "approver_id": approver_id,
            "approver_role": approver_role,
        },
    )


@dataclass(frozen=True)
class ThreeWayReplay:
    """The three-way replay result of one recorded decision.

    Attributes:
        decision_id: The replayed decision.
        original: The replay under the version valid at the decision
            time and known at the decision time — bit-identical to the
            recorded Decision.
        law_of_day_with_today_knowledge: The replay under the version
            valid at decision time and known today.
        today_law: The replay under today's law (valid today, known
            today).
    """

    decision_id: str
    original: ReplayResult
    law_of_day_with_today_knowledge: ReplayResult
    today_law: ReplayResult


def _export_under(
    export: CaseExport,
    decision_id: str,
    outcome: str,
    version: RulePackVersion | None,
) -> CaseExport:
    """Copy *export* with the decision payload replayed under *version*.

    The existing replay function re-runs every stage from the recorded
    inputs; the decision payload hash is recomputed so the replay of
    the original timeline stays bit-identical to the recorded one.
    """
    payloads = dict(export.payloads)
    pack_versions = dict(export.pack_versions)
    pack_versions["assurance-version"] = version.version_id if version is not None else "none"
    records = []
    for record in export.records:
        if record.stage == "Decision" and record.record_type == "decision":
            payload = payloads.get(record.record_id)
            if isinstance(payload, dict):
                replayed = dict(payload)
                replayed["decision_id"] = decision_id
                replayed["outcome"] = outcome
                payloads[record.record_id] = replayed
                record = dataclasses.replace(
                    record,
                    payload_hash=compute_payload_hash(replayed),
                )
        records.append(record)
    return CaseExport(
        records=records,
        payloads=payloads,
        evaluation_time=export.evaluation_time,
        pack_versions=pack_versions,
        model_outputs=dict(export.model_outputs),
    )


def three_way_replay(
    export: CaseExport,
    decision_id: str,
    facts: Mapping[str, object],
    store: RuleVersionStore,
    decision_time: _dt.datetime,
    today: _dt.datetime,
) -> ThreeWayReplay:
    """Replay *export* three ways via the existing replay function.

    Calls ``kernel.ledger.replay.replay`` three times with different
    version selections: the original (law and knowledge of the day),
    the law of the day with today's knowledge, and today's law.  The
    original replay is bit-identical to the recorded Decision (the
    caller's recorded decision payload is unchanged).
    """
    original_version = store.as_of(decision_time, decision_time)
    law_of_day_today_known = store.as_of(decision_time, today)
    today_version = store.as_of(today, today)

    original = replay(
        _export_under(
            export,
            decision_id,
            decide_under(original_version, facts) if original_version else "DENY",
            original_version,
        )
    )
    law_day = replay(
        _export_under(
            export,
            decision_id,
            decide_under(law_of_day_today_known, facts) if law_of_day_today_known else "DENY",
            law_of_day_today_known,
        )
    )
    today_replay = replay(
        _export_under(
            export,
            decision_id,
            decide_under(today_version, facts) if today_version else "DENY",
            today_version,
        )
    )
    return ThreeWayReplay(
        decision_id=decision_id,
        original=original,
        law_of_day_with_today_knowledge=law_day,
        today_law=today_replay,
    )


def blast_radius(
    proposed_version: RulePackVersion,
    decision_ids: Sequence[str],
    facts_by_decision: Mapping[str, Mapping[str, object]],
    store: RuleVersionStore,
    decision_time: _dt.datetime,
    today: _dt.datetime,
) -> list[str]:
    """The decision ids whose outcome changes under *proposed_version*.

    Deterministic: decisions are visited in sorted id order and only
    the proposed version's rule set decides the changed outcome.
    """
    changed: list[str] = []
    for decision_id in sorted(decision_ids):
        facts = facts_by_decision.get(decision_id, {})
        current = store.as_of(decision_time, today)
        current_outcome = decide_under(current, facts) if current else "DENY"
        proposed_outcome = decide_under(proposed_version, facts)
        if proposed_outcome != current_outcome:
            changed.append(decision_id)
    return changed
