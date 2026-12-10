"""Decision boundary certificates (A2).

A boundary certificate names the minimal acquirable fact set that
flips a DENY decision to ALLOW, carries its cost, and embeds the
witness proof object that re-executes to ALLOW under the augmented
facts.  Recorded on the existing case-chain append path with record
type ``BOUNDARY_CERTIFICATE``.  The ids ``declared_value`` and
``claimed_origin`` are never acquirable.
"""

from __future__ import annotations

import itertools
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

from kernel.assurance.ir import IRNode
from kernel.assurance.proof import (
    PROOF_STAGE,
    ProofObject,
    build_proof,
    decision_outcome,
)
from kernel.ledger.chain import CaseChain
from kernel.ledger.records import Actor

__all__ = [
    "BoundaryCertificate",
    "BOUNDARY_CERTIFICATE_RECORD_TYPE",
    "NEVER_ACQUIRABLE",
    "compute_boundary",
    "acquirable_fact_ids",
    "certificate_payload",
]

#: Ledger record type of a recorded boundary certificate.
BOUNDARY_CERTIFICATE_RECORD_TYPE = "BOUNDARY_CERTIFICATE"
#: Fact ids that are never included in a change set.
NEVER_ACQUIRABLE = ("declared_value", "claimed_origin")
#: The exhaustive subset search stops after this subset size.
MAX_SUBSET_SIZE = 3


@dataclass(frozen=True)
class BoundaryCertificate:
    """The decision boundary certificate of one decision.

    Attributes:
        decision_id: The decision the certificate bounds.
        target: Always ``ALLOW`` (the boundary target).
        change_set: The acquired fact ids (never ``declared_value``
            or ``claimed_origin``).
        cost: The number of acquired facts (``0`` when no subset of
            size up to three flips the decision).
        witness: The proof object that re-executes to ALLOW under
            the augmented facts (empty when none was found).
    """

    decision_id: str
    target: Literal["ALLOW"]
    change_set: tuple[str, ...]
    cost: int
    witness: ProofObject


def _decide(decision: object, facts: Mapping[str, object]) -> str:
    """Run *decision* over *facts* (callable or ``decide`` method)."""
    if callable(decision):
        return str(decision(dict(facts)))
    decide = getattr(decision, "decide", None)
    if callable(decide):
        return str(decide(dict(facts)))
    raise TypeError("decision must be callable or expose decide(facts)")


def _acquired_value(fact: object) -> object:
    """The value an acquired fact contributes to the augmented facts."""
    if isinstance(fact, Mapping):
        if "value" in fact:
            return fact["value"]
        return {k: v for k, v in fact.items() if k != "acquirable"}
    return fact


def acquirable_fact_ids(facts: Mapping[str, object]) -> tuple[str, ...]:
    """Return the sorted ids of acquirable facts.

    A fact is acquirable when its value is a mapping containing
    ``"acquirable"`` with value ``True``; the reserved ids
    ``declared_value`` and ``claimed_origin`` are never acquirable.
    """
    ids: list[str] = []
    for fact_id, value in facts.items():
        if fact_id in NEVER_ACQUIRABLE:
            continue
        if isinstance(value, Mapping) and value.get("acquirable") is True:
            ids.append(fact_id)
    return tuple(sorted(ids))


def _augmented(facts: Mapping[str, object], subset: Sequence[str]) -> dict[str, object]:
    """Facts with every fact of *subset* acquired in sorted order."""
    augmented = dict(facts)
    for fact_id in sorted(subset):
        augmented[fact_id] = _acquired_value(facts[fact_id])
    return augmented


def compute_boundary(
    decision: object,
    facts: Mapping[str, object],
    ir: Sequence[IRNode],
    *,
    decision_id: str = "",
) -> BoundaryCertificate:
    """Compute the boundary certificate of *decision* over *facts*.

    Exhaustive search over subsets of acquirable fact ids of size 1,
    then 2, then 3 (in sorted id order, deterministic): the first
    subset that makes the decision ``ALLOW`` is the change set.  If
    none is found within size 3 the change set is empty and the cost
    is 0.  The witness is the proof object built from *ir* over the
    augmented facts; it re-executes to ALLOW.  When a ``chain`` is
    given the certificate is recorded with the existing ledger append
    function as a ``BOUNDARY_CERTIFICATE`` record.
    """
    candidates = acquirable_fact_ids(facts)
    found: tuple[str, ...] = ()
    for size in range(1, MAX_SUBSET_SIZE + 1):
        for subset in itertools.combinations(candidates, size):
            if _decide(decision, _augmented(facts, subset)) == "ALLOW":
                found = tuple(sorted(subset))
                break
        if found:
            break
    if not found:
        certificate = BoundaryCertificate(
            decision_id=decision_id,
            target="ALLOW",
            change_set=(),
            cost=0,
            witness=(),
        )
    else:
        augmented = _augmented(facts, found)
        witness = build_proof(augmented, ir)
        certificate = BoundaryCertificate(
            decision_id=decision_id,
            target="ALLOW",
            change_set=found,
            cost=len(found),
            witness=witness,
        )
    return certificate


async def record_boundary_certificate(
    chain: CaseChain,
    certificate: BoundaryCertificate,
) -> None:
    """Record *certificate* on the existing ledger append path."""
    await chain.append(
        stage=PROOF_STAGE,
        actor=Actor(kind="SYSTEM", id="ASSURANCE"),
        record_type=BOUNDARY_CERTIFICATE_RECORD_TYPE,
        payload=certificate_payload(certificate),
    )


def certificate_payload(certificate: BoundaryCertificate) -> dict[str, object]:
    """Serialize *certificate* into a ledger payload mapping."""
    from kernel.assurance.proof import proof_payload

    return {
        "decision_id": certificate.decision_id,
        "target": certificate.target,
        "change_set": list(certificate.change_set),
        "cost": certificate.cost,
        "witness": proof_payload(certificate.decision_id, certificate.witness),
        "witness_outcome": decision_outcome(certificate.witness) if certificate.witness else "",
    }
