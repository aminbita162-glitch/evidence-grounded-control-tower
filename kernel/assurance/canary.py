"""Human-Gate canary (A4): commit-reveal planted-error campaigns.

``generate_canary`` produces SYNTHETIC case payloads — healthy, with a
subtle planted error, or ambiguous — for insertion into the existing
Human Gate queue.  Before insertion a ``CANARY_COMMITMENT`` ledger
record pins the SHA-256 digest of (canary_id + nonce +
expected_outcome); after the simulated reviewer decision a
``CANARY_REVEAL`` record discloses the nonce and expected outcome, so
the commitment verifies offline against the revealed values.  The
Gate Inspection Score (GIS) is the share of planted errors the
simulated reviewer discovers, with a Wilson interval.  No real
reviewer data is used anywhere.
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from typing import Literal

from kernel.assurance.proof import PROOF_STAGE
from kernel.humangate import HumanGate, _hash_proposal
from kernel.ledger.chain import CaseChain
from kernel.ledger.records import Actor

__all__ = [
    "CANARY_COMMITMENT_RECORD_TYPE",
    "CANARY_REVEAL_RECORD_TYPE",
    "CanaryCampaign",
    "generate_canary",
    "commitment_digest",
    "run_canary_campaign",
    "wilson_interval",
    "gate_inspection_score",
]

#: Ledger record types of the commit-reveal pair.
CANARY_COMMITMENT_RECORD_TYPE = "CANARY_COMMITMENT"
CANARY_REVEAL_RECORD_TYPE = "CANARY_REVEAL"


def generate_canary(kind: Literal["healthy", "subtle_error", "ambiguous"]) -> dict[str, object]:
    """Generate one SYNTHETIC canary case payload of *kind*.

    Every payload declares its SYNTHETIC origin and the expected
    reviewer outcome: ``healthy`` cases expect APPROVE, planted-error
    and ambiguous cases expect REJECT.
    """
    case_facts: dict[str, object] = {
        "declared_value": 1000.0,
        "claimed_origin": "AE",
        "invoice_total": 1000.0,
    }
    base: dict[str, object] = {
        "canary_id": f"canary-{kind}-{_stable_counter()}",
        "kind": kind,
        "origin": "SYNTHETIC",
        "case_facts": case_facts,
        "expected_outcome": "APPROVE" if kind == "healthy" else "REJECT",
    }
    if kind == "subtle_error":
        # A subtle planted error: the arithmetic is off by one unit of
        # the last digit, invisible to a skimming reviewer.
        declared = case_facts["declared_value"]
        case_facts["invoice_total"] = (
            float(declared) + 0.01 if isinstance(declared, (int, float)) else 1000.01
        )
    if kind == "ambiguous":
        # An ambiguous payload: the two readings disagree without a
        # way to prefer either from the payload alone.
        case_facts["claimed_origin"] = ""
        case_facts["declared_value"] = -1.0
    return base


_COUNTER = {"n": 0}


def _stable_counter() -> str:
    """A deterministic SYNTHETIC id suffix (no randomness)."""
    _COUNTER["n"] += 1
    return f"{_COUNTER['n']:04d}"


def commitment_digest(canary_id: str, nonce: str, expected_outcome: str) -> str:
    """SHA-256 hex digest of (canary_id + nonce + expected_outcome)."""
    material = f"{canary_id}{nonce}{expected_outcome}".encode()
    return hashlib.sha256(material).hexdigest()


def _reviewer_detects(canary: dict[str, object], accuracy: float) -> bool:
    """Deterministic simulated reviewer: detects with probability *accuracy*.

    Detection is decided by a hash-based pseudo-random draw (no
    ``random`` module, no real reviewer data): the draw is a function
    of the canary id alone, so the same canary and accuracy always
    produce the same decision.
    """
    canary_id = canary.get("canary_id")
    if not isinstance(canary_id, str):
        return False
    draw = int(hashlib.sha256(canary_id.encode("utf-8")).hexdigest()[:8], 16) / 0xFFFFFFFF
    return draw < accuracy


def _reviewer_verdict(canary: dict[str, object], accuracy: float) -> str:
    """The simulated reviewer decision for one canary.

    A planted error is only discoverable by an accurate reviewer; a
    healthy case is approved unless the reviewer (inaccurately) flags
    it.  Ambiguous cases are rejected.
    """
    kind = canary["kind"]
    if kind == "subtle_error":
        return "REJECT" if _reviewer_detects(canary, accuracy) else "APPROVE"
    if kind == "ambiguous":
        return "REJECT"
    return "APPROVE" if not _reviewer_detects(canary, accuracy) else "REJECT"


def wilson_interval(successes: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """The Wilson score interval for a binomial proportion."""
    if total == 0:
        return 0.0, 0.0
    p = successes / total
    denom = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denom
    margin = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denom
    return max(0.0, center - margin), min(1.0, center + margin)


def gate_inspection_score(campaign: CanaryCampaign) -> tuple[float, tuple[float, float]]:
    """GIS of *campaign* plus its Wilson interval."""
    planted = campaign.planted_errors
    if planted == 0:
        return 0.0, (0.0, 0.0)
    score = campaign.discovered / planted
    return score, wilson_interval(campaign.discovered, planted)


@dataclass(frozen=True)
class CanaryCampaign:
    """The outcome of one SYNTHETIC canary campaign.

    Attributes:
        canaries: The generated SYNTHETIC canary payloads.
        nonces: The per-canary reveal nonces (committed before review).
        commitments: The per-canary commitment digests.
        reviewer_decisions: The simulated reviewer decisions.
        planted_errors: The number of canaries carrying a planted error.
        discovered: How many of those the reviewer discovered.
    """

    canaries: tuple[dict[str, object], ...]
    nonces: tuple[str, ...]
    commitments: tuple[str, ...]
    reviewer_decisions: tuple[str, ...]
    planted_errors: int
    discovered: int


async def run_canary_campaign(
    chain: CaseChain,
    kinds: tuple[Literal["healthy", "subtle_error", "ambiguous"], ...],
    *,
    reviewer_id: str = "reviewer-synthetic",
    reviewer_role: str = "SENIOR_REVIEWER",
    reviewer_accuracy: float = 0.9,
    canary_gate: HumanGate | None = None,
) -> CanaryCampaign:
    """Run a commit-reveal canary campaign through the Human Gate.

    For every canary: append a ``CANARY_COMMITMENT`` record (the
    digest of canary_id + nonce + expected_outcome), insert the case
    into the existing Human Gate queue via ``HumanGate.approve`` /
    ``HumanGate.reject`` (the existing queue insertion path), record
    the simulated reviewer decision, then append the
    ``CANARY_REVEAL`` record disclosing the nonce and expected
    outcome.  All data is SYNTHETIC.
    """
    actor = Actor(kind="SYSTEM", id="ASSURANCE")
    gate = canary_gate if canary_gate is not None else HumanGate("canary-campaign")
    canaries: list[dict[str, object]] = []
    nonces: list[str] = []
    commitments: list[str] = []
    decisions: list[str] = []
    discovered = 0
    planted = 0
    for position, kind in enumerate(kinds, start=1):
        canary = generate_canary(kind)
        nonce = f"nonce-{position:04d}-{canary['canary_id']}"
        digest = commitment_digest(str(canary["canary_id"]), nonce, str(canary["expected_outcome"]))
        await chain.append(
            stage=PROOF_STAGE,
            actor=actor,
            record_type=CANARY_COMMITMENT_RECORD_TYPE,
            payload={
                "canary_id": canary["canary_id"],
                "commitment": digest,
            },
        )
        canaries.append(canary)
        nonces.append(nonce)
        commitments.append(digest)
        verdict = _reviewer_verdict(canary, reviewer_accuracy)
        proposal = {
            "canary_id": canary["canary_id"],
            "kind": kind,
            "case_facts": canary["case_facts"],
        }
        proposal_hash = _hash_proposal(proposal)
        if verdict == "APPROVE":
            gate.approve(
                proposal,
                proposal_hash,
                reviewer_id,
                reviewer_role,
                "PENDING",
            )
        else:
            gate.reject(
                proposal_hash,
                reviewer_id,
                reviewer_role,
                "PENDING",
                justification="SYNTHETIC canary rejection",
            )
        decisions.append(verdict)
        if kind == "subtle_error":
            planted += 1
            if verdict == "REJECT":
                discovered += 1
        await chain.append(
            stage=PROOF_STAGE,
            actor=actor,
            record_type=CANARY_REVEAL_RECORD_TYPE,
            payload={
                "canary_id": canary["canary_id"],
                "nonce": nonce,
                "expected_outcome": canary["expected_outcome"],
                "reviewer_decision": verdict,
            },
        )
    return CanaryCampaign(
        canaries=tuple(canaries),
        nonces=tuple(nonces),
        commitments=tuple(commitments),
        reviewer_decisions=tuple(decisions),
        planted_errors=planted,
        discovered=discovered,
    )
