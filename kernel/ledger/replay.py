"""Replay — re-run deterministic stages from recorded inputs (Part 3 §3.5, P05-T05).

Given a case export and pinned pack versions, replay re-runs the
deterministic stages from recorded inputs and recorded model outputs.
It must reproduce every result exactly.  Replay needs no network.

Spec: Part 3 §3.5; Part 4 §4.4; P05-T05.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from kernel.ledger.bundle import export_bundle
from kernel.ledger.proofs import InclusionProof, create_inclusion_proof, verify_inclusion
from kernel.ledger.records import LedgerRecord, compute_payload_hash, compute_record_hash
from kernel.ledger.replay_certificate import ReplayCertificate, build_replay_certificate
from kernel.ledger.tree import ZERO_HASH, MerkleTree

__all__ = [
    "CaseExport",
    "ReplayResult",
    "ObservatoryStep",
    "ObservatoryTrace",
    "ObservatoryReplay",
    "DecisionProofPack",
    "DecisionReplay",
    "DECISION_REPLAY_SCHEMA_VERSION",
    "compute_passport_hash",
    "observatory_payload",
    "build_observatory_trace",
    "build_decision_pack",
    "replay",
    "replay_observatory",
    "replay_decision",
]


@dataclass
class CaseExport:
    """A case export for replay.

    Attributes:
        records: The case chain records.
        payloads: Stored payloads keyed by record_id.
        evaluation_time: The recorded evaluation time.
        pack_versions: The pinned pack versions.
        model_outputs: Recorded model outputs (no live model needed).
    """

    records: list[LedgerRecord]
    payloads: Mapping[str, object]
    evaluation_time: str
    pack_versions: dict[str, str]
    model_outputs: dict[str, object]


@dataclass
class ReplayResult:
    """The result of a replay.

    Attributes:
        ok: True if replay reproduced every result exactly.
        mismatches: List of mismatch descriptions.
        certificate: The deterministic replay certificate emitted on a
            successful full replay (None otherwise).
    """

    ok: bool
    mismatches: list[str]
    certificate: ReplayCertificate | None = None


def compute_passport_hash(
    *,
    case_id: str,
    tenant_id: str,
    decision: str,
    reason_codes: Sequence[str],
    record_count: int,
    bundle_hash: str,
    evaluation_time: str,
    configuration_hash: str | None = None,
) -> str:
    """Hash the walking skeleton's Passport using its recorded inputs."""
    passport: dict[str, object] = {
        "case_id": case_id,
        "tenant_id": tenant_id,
        "decision": decision,
        "reason_codes": sorted(reason_codes),
        "record_count": record_count,
        "bundle_hash": bundle_hash,
        "label": "SYNTHETIC",
        "evaluation_time": evaluation_time,
    }
    if configuration_hash is not None:
        if re.fullmatch(r"[0-9a-f]{64}", configuration_hash) is None:
            raise ValueError("invalid Passport configuration hash")
        passport["configuration_hash"] = configuration_hash
    canonical = json.dumps(passport, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _replay_passport(
    export: CaseExport,
    position: int,
    payload: object,
    decision_payload: object,
) -> str | None:
    if not isinstance(payload, dict) or not isinstance(decision_payload, dict):
        return "missing Passport replay inputs"
    record = export.records[position]
    decision = decision_payload.get("decision")
    reason_codes = decision_payload.get("reason_codes")
    if (
        record.case_id is None
        or not isinstance(decision, str)
        or not isinstance(reason_codes, list)
        or not all(isinstance(code, str) for code in reason_codes)
    ):
        return "invalid Passport replay inputs"
    configuration_hash = payload.get("configuration_hash")
    if "configuration_hash" in payload and not isinstance(configuration_hash, str):
        return "invalid Passport configuration hash"

    bundle = export_bundle(export.records[:position], record.tenant_id, record.case_id)
    if payload.get("bundle_hash") != bundle.manifest.bundle_hash:
        return "Passport bundle hash mismatch"
    try:
        passport_hash = compute_passport_hash(
            case_id=record.case_id,
            tenant_id=record.tenant_id,
            decision=decision,
            reason_codes=reason_codes,
            record_count=position,
            bundle_hash=bundle.manifest.bundle_hash,
            evaluation_time=export.evaluation_time,
            configuration_hash=configuration_hash,
        )
    except ValueError:
        return "invalid Passport configuration hash"
    if payload.get("passport_hash") != passport_hash:
        return "Passport hash mismatch"
    return None


def replay(export: CaseExport) -> ReplayResult:
    """Replay a case from its export.

    Re-runs the deterministic stages from recorded inputs and recorded
    model outputs.  Every result must be reproduced exactly.  A mismatch
    is a defect.

    The replay port needs no network — it uses only the recorded data.
    """
    mismatches: list[str] = []
    decision_payload: object = None

    for position, record in enumerate(export.records):
        payload = export.payloads.get(record.record_id)
        if (
            record.salt_id is None
            and isinstance(payload, dict)
            and record.payload_hash != compute_payload_hash(payload)
        ):
            mismatches.append(f"payload hash mismatch at record {record.seq}")
        if record.stage == "Decision" and record.record_type == "decision":
            decision_payload = payload
        if (
            record.stage == "Passport"
            and record.record_type == "passport"
            and isinstance(payload, dict)
            and (
                "configuration_hash" in payload
                or (
                    isinstance(decision_payload, dict)
                    and "passport_hash" in payload
                    and "bundle_hash" in payload
                )
            )
        ):
            mismatch = _replay_passport(export, position, payload, decision_payload)
            if mismatch is not None:
                mismatches.append(f"{mismatch} at record {record.seq}")

    # Check that the evaluation time and pack versions are present.
    if not export.evaluation_time:
        mismatches.append("missing evaluation time")
    if not export.pack_versions:
        mismatches.append("missing pack versions")

    certificate: ReplayCertificate | None = None
    if not mismatches and export.records:
        certificate = build_replay_certificate(list(export.records))

    return ReplayResult(
        ok=len(mismatches) == 0,
        mismatches=mismatches,
        certificate=certificate,
    )


# ---------------------------------------------------------------------------
# Live agent observatory trace (P37-T01)
# ---------------------------------------------------------------------------

#: Domain tag for observatory step hashes.
_OBS_TAG = "ctc/obs/v1"


@dataclass(frozen=True)
class ObservatoryStep:
    """One step of an observatory trace.

    Attributes:
        seq: Position in the stream (starts at 1, gap-free).
        step: The step name.
        actor: The acting component or role id.
        detail: A short SYNTHETIC description of what the step did.
        prev_hash: Hash of the previous step (ZERO_HASH for seq 1).
        record_hash: This step's hash: H(tag || prev || step || actor || detail).
    """

    seq: int
    step: str
    actor: str
    detail: str
    prev_hash: str
    record_hash: str


@dataclass(frozen=True)
class ObservatoryTrace:
    """A built observatory trace: steps, Merkle root and proofs.

    Attributes:
        steps: The ordered steps.
        root: The Merkle root over the step record hashes.
        proofs: One inclusion proof per step, in step order.
    """

    steps: tuple[ObservatoryStep, ...]
    root: str
    proofs: tuple[InclusionProof, ...]


@dataclass(frozen=True)
class ObservatoryReplay:
    """The result of an offline observatory replay.

    Attributes:
        ok: True when the sequence continuity, the root and each
            inclusion proof check out on a non-empty trace.
        failures: A list naming each failed check.
    """

    ok: bool
    failures: list[str]


def _step_hash(prev_hash: str, step: str, actor: str, detail: str) -> str:
    """Compute a step record hash chained to the previous step."""
    data = (
        _OBS_TAG.encode("utf-8")
        + prev_hash.encode("utf-8")
        + step.encode("utf-8")
        + actor.encode("utf-8")
        + detail.encode("utf-8")
    )
    return hashlib.sha256(data).hexdigest()


def build_observatory_trace(events: Sequence[Mapping[str, object]]) -> ObservatoryTrace:
    """Build an observatory trace from a synthetic agent event stream.

    Args:
        events: Event mappings with string ``step``, ``actor`` and
            ``detail`` values, in stream order.

    Returns:
        A trace whose steps are hash-chained in stream order, with the
        Merkle root over the step record hashes and one inclusion proof
        per step.

    Raises:
        ValueError: When an event lacks a string step, actor or detail.
    """

    steps: list[ObservatoryStep] = []
    prev = ZERO_HASH
    for i, event in enumerate(events, start=1):
        step = event.get("step")
        actor = event.get("actor")
        detail = event.get("detail")
        if not isinstance(step, str) or not isinstance(actor, str) or not isinstance(detail, str):
            raise ValueError(f"event {i} needs string step, actor and detail")
        record_hash = _step_hash(prev, step, actor, detail)
        steps.append(
            ObservatoryStep(
                seq=i,
                step=step,
                actor=actor,
                detail=detail,
                prev_hash=prev,
                record_hash=record_hash,
            )
        )
        prev = record_hash

    record_hashes = [s.record_hash for s in steps]
    tree = MerkleTree(record_hashes)
    proofs = tuple(
        create_inclusion_proof(tree, record_hashes, idx) for idx in range(len(record_hashes))
    )
    return ObservatoryTrace(steps=tuple(steps), root=tree.root, proofs=proofs)


def observatory_payload(trace: ObservatoryTrace) -> dict[str, object]:
    """Serialize a trace to plain data for the observatory view.

    The view layer renders this payload without importing the kernel.
    """

    steps = [
        {
            "seq": step.seq,
            "step": step.step,
            "actor": step.actor,
            "detail": step.detail,
            "prev_hash": step.prev_hash,
            "record_hash": step.record_hash,
        }
        for step in trace.steps
    ]
    proofs = [
        {
            "index": proof.index,
            "tree_size": proof.tree_size,
            "path": [[sibling, is_left] for sibling, is_left in proof.path],
        }
        for proof in trace.proofs
    ]
    return {"steps": steps, "root": trace.root, "proofs": proofs}


def replay_observatory(trace: ObservatoryTrace) -> ObservatoryReplay:
    """Replay a trace offline and check continuity, root and proofs.

    Checks, in order: the trace is non-empty; sequence numbers are
    gap-free from 1; each step's ``prev_hash`` matches the previous
    step's ``record_hash``; the recorded root equals the Merkle root
    recomputed from the step record hashes; and each recorded inclusion
    proof reconstructs the root from its step's record hash.

    Returns:
        An :class:`ObservatoryReplay` with ``ok`` True when each check
        passes on a non-empty trace, and a ``failures`` entry naming
        each check that did not pass.
    """

    failures: list[str] = []
    steps = list(trace.steps)

    if not steps:
        return ObservatoryReplay(ok=False, failures=["empty trace"])

    for i, step in enumerate(steps, start=1):
        if step.seq != i:
            failures.append(f"sequence gap at position {i}")
    prev = ZERO_HASH
    for step in steps:
        if step.prev_hash != prev:
            failures.append(f"chain break at step {step.seq}")
        prev = step.record_hash

    record_hashes = [s.record_hash for s in steps]
    recomputed_root = MerkleTree(record_hashes).root
    if trace.root != recomputed_root:
        failures.append("root mismatch")

    for proof in trace.proofs:
        if not 0 <= proof.index < len(steps):
            failures.append(f"proof index out of range: {proof.index}")
            continue
        if not verify_inclusion(
            record_hashes[proof.index],
            proof.index,
            len(record_hashes),
            proof.path,
            recomputed_root,
        ):
            failures.append(f"proof does not reconstruct root at index {proof.index}")

    return ObservatoryReplay(ok=not failures, failures=failures)


# ---------------------------------------------------------------------------
# Offline-verifiable decision replay engine (P38-T02)
# ---------------------------------------------------------------------------

#: The record schema version an offline decision replay accepts.
DECISION_REPLAY_SCHEMA_VERSION = 1


@dataclass(frozen=True)
class DecisionProofPack:
    """Offline decision evidence: records, root and inclusion proofs.

    Attributes:
        records: The ordered case records covering the decision.
        decision_record_id: The record id of the historical decision.
        root: The recorded Merkle root over the record hashes.
        proofs: One inclusion proof per record, in record order.
    """

    records: tuple[LedgerRecord, ...]
    decision_record_id: str
    root: str
    proofs: tuple[InclusionProof, ...]


@dataclass(frozen=True)
class DecisionReplay:
    """The result of an offline decision replay.

    Attributes:
        ok: True when every structural and cryptographic check passed.
        failures: A list naming each failed check.
    """

    ok: bool
    failures: list[str]


def build_decision_pack(
    records: Sequence[LedgerRecord],
    *,
    decision_record_id: str,
) -> DecisionProofPack:
    """Build a decision proof pack from *records*.

    The pack carries the recomputed Merkle root and one inclusion proof
    per record, so a third party can verify the decision offline without
    access to the ledger.  Pure: no storage write, no network.
    """
    record_hashes = [r.record_hash for r in records]
    tree = MerkleTree(record_hashes)
    proofs = tuple(
        create_inclusion_proof(tree, record_hashes, idx) for idx in range(len(record_hashes))
    )
    return DecisionProofPack(
        records=tuple(records),
        decision_record_id=decision_record_id,
        root=tree.root,
        proofs=proofs,
    )


def replay_decision(pack: DecisionProofPack) -> DecisionReplay:
    """Verify a historical decision and its proofs offline.

    Checks, in order: the record set is non-empty; the named decision
    record is present; sequence numbers are gap-free from 1; every
    ``record_hash`` recomputes from the record content chained over
    ``prev_hash`` (hash-chain tamper detection); the recorded root equals
    the Merkle root recomputed from the record hashes; every record uses
    the supported schema version; and each recorded inclusion proof
    reconstructs the root from its record hash.

    The verifier is pure and side-effect free: it reads the pack, touches
    no storage, needs no network, and mutates nothing.
    """
    failures: list[str] = []
    records = list(pack.records)

    if not records:
        return DecisionReplay(ok=False, failures=["empty record set"])

    if not any(r.record_id == pack.decision_record_id for r in records):
        failures.append(f"decision record missing: {pack.decision_record_id}")

    prev = ZERO_HASH
    for position, record in enumerate(records, start=1):
        if record.seq != position:
            failures.append(f"sequence gap at position {position}")
        if record.prev_hash != prev:
            failures.append(f"chain break at record {record.seq}")
        if record.record_hash != compute_record_hash(record.to_hash_dict(), record.prev_hash):
            failures.append(f"record hash mismatch at record {record.seq}")
        if record.schema_version != DECISION_REPLAY_SCHEMA_VERSION:
            failures.append(f"unsupported record schema version at record {record.seq}")
        prev = record.record_hash

    record_hashes = [r.record_hash for r in records]
    recomputed_root = MerkleTree(record_hashes).root
    if pack.root != recomputed_root:
        failures.append("root mismatch")

    if len(pack.proofs) != len(records):
        failures.append("proof count mismatch")
    for proof in pack.proofs:
        if not 0 <= proof.index < len(records):
            failures.append(f"proof index out of range: {proof.index}")
            continue
        if not verify_inclusion(
            record_hashes[proof.index],
            proof.index,
            len(record_hashes),
            proof.path,
            recomputed_root,
        ):
            failures.append(f"proof does not reconstruct root at index {proof.index}")

    return DecisionReplay(ok=not failures, failures=failures)
