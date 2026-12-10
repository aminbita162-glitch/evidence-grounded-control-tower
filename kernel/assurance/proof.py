"""Proof-carrying decisions (A1): emit and re-execute proof objects.

``emit_proof`` builds a :class:`ProofObject` — one step per rule plus a
final aggregation step — and records it on the existing case-chain
append path (``CaseChain.append``, the same ledger function the
existing Evidence helpers use) with record type ``PROOF_OBJECT``.
The original Decision record is never altered.  The offline verifier
lives in ``tools/verify-proof`` and imports nothing from kernel.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from kernel.assurance.ir import IRNode, canonical_ir, evaluate_ir, referenced_facts
from kernel.ledger.chain import CaseChain
from kernel.ledger.records import Actor

__all__ = [
    "ProofStep",
    "ProofObject",
    "PROOF_OBJECT_RECORD_TYPE",
    "PROOF_STAGE",
    "AGGREGATION_RULE_ID",
    "emit_proof",
    "build_proof",
    "proof_payload",
    "decision_outcome",
]

#: Ledger record type of a recorded proof object.
PROOF_OBJECT_RECORD_TYPE = "PROOF_OBJECT"
#: Pipeline stage that produces assurance records.
PROOF_STAGE = "Assurance"
#: The rule id of the final aggregation step.
AGGREGATION_RULE_ID = "aggregate"


@dataclass(frozen=True)
class ProofStep:
    """One executed rule step of a proof object.

    Attributes:
        step_id: Deterministic step identifier (``step-0001`` style).
        rule_id: The rule the step executes (``rule-0001`` style or
            ``aggregate`` for the final aggregation step).
        rule_ir_hash: SHA-256 hex digest of the rule's canonical IR.
        inputs: The fact ids the rule references, sorted.
        output: The evaluated output of the rule.
    """

    step_id: str
    rule_id: str
    rule_ir_hash: str
    inputs: tuple[str, ...]
    output: object


#: A proof object: one step per rule, the last step is the aggregation.
ProofObject = tuple[ProofStep, ...]


def _rule_ir_hash(node: IRNode) -> str:
    """Hash the canonical serialization of *node*."""
    return hashlib.sha256(canonical_ir(node).encode("utf-8")).hexdigest()


def decision_outcome(proof: ProofObject) -> str:
    """Return the aggregation outcome (``ALLOW``/``DENY``) of *proof*."""
    if not proof:
        return "DENY"
    return "ALLOW" if proof[-1].output is True else "DENY"


def build_proof(
    facts: Mapping[str, object],
    rules: Sequence[IRNode],
) -> ProofObject:
    """Build the proof object for *rules* over *facts* (pure, no I/O).

    One step per rule (in rule order), then the aggregation step whose
    output is ``True`` exactly when every rule output is ``True``.
    """
    fact_map: dict[str, object] = dict(facts)
    steps: list[ProofStep] = []
    outputs: list[object] = []
    for index, node in enumerate(rules, start=1):
        output = evaluate_ir(node, fact_map)
        outputs.append(output)
        steps.append(
            ProofStep(
                step_id=f"step-{index:04d}",
                rule_id=f"rule-{index:04d}",
                rule_ir_hash=_rule_ir_hash(node),
                inputs=referenced_facts(node),
                output=output,
            )
        )
    aggregate = all(bool(o) for o in outputs)
    steps.append(
        ProofStep(
            step_id=f"step-{len(rules) + 1:04d}",
            rule_id=AGGREGATION_RULE_ID,
            rule_ir_hash=_rule_ir_hash(IRNode(op="and", args=tuple(bool(o) for o in outputs))),
            inputs=tuple(sorted({f for s in steps for f in s.inputs})),
            output=aggregate,
        )
    )
    return tuple(steps)


def proof_payload(decision_id: str, proof: ProofObject) -> dict[str, object]:
    """Serialize *proof* into a ledger payload mapping."""
    return {
        "decision_id": decision_id,
        "steps": [
            {
                "step_id": s.step_id,
                "rule_id": s.rule_id,
                "rule_ir_hash": s.rule_ir_hash,
                "inputs": list(s.inputs),
                "output": s.output,
            }
            for s in proof
        ],
        "outcome": decision_outcome(proof),
    }


async def emit_proof(
    decision_id: str,
    facts: Mapping[str, object],
    rules: Sequence[IRNode],
    *,
    chain: CaseChain | None = None,
) -> ProofObject:
    """Build the proof object for *decision_id* and record it.

    The proof is built purely from *facts* and *rules*; when a
    ``chain`` is given the result is recorded with the existing ledger
    append function (``CaseChain.append``, the same path the existing
    Evidence helpers use) as a ``PROOF_OBJECT`` record.  The original
    Decision record is never modified.
    """
    proof = build_proof(facts, rules)
    if chain is not None:
        await chain.append(
            stage=PROOF_STAGE,
            actor=Actor(kind="SYSTEM", id="ASSURANCE"),
            record_type=PROOF_OBJECT_RECORD_TYPE,
            payload=proof_payload(decision_id, proof),
        )
    return proof
