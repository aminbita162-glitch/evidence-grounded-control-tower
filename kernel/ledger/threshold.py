"""Multi-party evidence witnessing with threshold signing (ELEV-12 Item 6).

A high-risk Decision gains a k-of-n witness attestation: at least
``threshold`` distinct SYNTHETIC witnesses authorized by the policy
must co-sign the Decision's evidence record hash.  The policy, the
witness public keys, the witness signatures and the aggregated
signature travel in one ``threshold-attestation`` Evidence record
written through the standard append helper, and
:func:`verify_threshold_evidence` checks the attestation offline with
no running service or database.  Fail-closed: an attestation below
the threshold raises and writes nothing, and a tampered attestation
does not check out.

Spec: ELEV-12 Item 6; Part 3 §3.5.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

from kernel.crypto.threshold import (
    aggregate_signatures,
    verify_witness_signature,
)

if TYPE_CHECKING:
    from kernel.ledger.chain import CaseChain
    from kernel.ledger.records import LedgerRecord

__all__ = [
    "THRESHOLD_RECORD_TYPE",
    "ThresholdPolicy",
    "ThresholdWitnessError",
    "witness_decision",
    "verify_threshold_evidence",
]

#: Record type of the witness attestation Evidence.
THRESHOLD_RECORD_TYPE = "threshold-attestation"

#: Stage label of the witness attestation record.
_THRESHOLD_STAGE = "Witness"

#: Decision class label a policy names.
DecisionClass = Literal["high-risk", "standard"]


class ThresholdWitnessError(Exception):
    """Raised when a witness attestation cannot be issued."""


@dataclass(frozen=True)
class ThresholdPolicy:
    """The witnessing policy of a Decision class.

    Attributes:
        decision_class: The class the policy applies to.
        threshold: The number of distinct witnesses required.
        authorized_witnesses: The authorized witness ids.
    """

    decision_class: str
    threshold: int
    authorized_witnesses: tuple[str, ...]

    def public_keys_payload(self, public_keys: dict[str, str]) -> dict[str, str]:
        """Return the authorized witnesses mapped to their public keys."""
        keys: dict[str, str] = {}
        for witness_id in sorted(self.authorized_witnesses):
            key = public_keys.get(witness_id)
            if key is None:
                raise ThresholdWitnessError(f"witness without a public key: {witness_id}")
            keys[witness_id] = key
        return keys


async def witness_decision(
    chain: CaseChain,
    policy: ThresholdPolicy,
    decision_record: LedgerRecord,
    shares: list[tuple[str, str]],
    public_keys: dict[str, str],
) -> LedgerRecord:
    """Write a threshold witness attestation for a Decision.

    Checks that at least ``policy.threshold`` distinct authorized
    witnesses signed the Decision's record hash, then appends one
    ``threshold-attestation`` Evidence record carrying the policy, the
    witness public keys, the signatures and the aggregated signature.

    Args:
        chain: The case chain the Decision lives on.
        policy: The witnessing policy of the Decision class.
        decision_record: The Decision's evidence record.
        shares: ``(witness_id, signature_hex)`` pairs over the record
            hash.
        public_keys: Witness ids mapped to their hex public keys.

    Returns:
        The appended attestation record.

    Raises:
        ThresholdWitnessError: When the Decision is not a decision
            record or the threshold is not met (fail-closed: nothing
            is written).
    """
    from kernel.crypto.threshold import verify_witness_signature as _verify_sig
    from kernel.ledger.records import Actor  # noqa: PLC0415 - cycle-safe

    if decision_record.record_type != "decision":
        raise ThresholdWitnessError(f"not a decision record: {decision_record.record_type}")
    keys = policy.public_keys_payload(public_keys)
    valid_shares: list[tuple[str, str]] = []
    seen: set[str] = set()
    for witness_id, signature in shares:
        key = keys.get(witness_id)
        if key is None or witness_id in seen:
            continue
        if _verify_sig(key, decision_record.record_hash, signature):
            valid_shares.append((witness_id, signature))
            seen.add(witness_id)
    if len(valid_shares) < policy.threshold:
        raise ThresholdWitnessError(f"threshold not met: {policy.threshold} witnesses required")
    sorted_shares = sorted(valid_shares)
    aggregated = aggregate_signatures(sorted_shares)
    actor = Actor(kind="SYSTEM", id="SYSTEM-WITNESS")
    return await chain.append(
        stage=_THRESHOLD_STAGE,
        actor=actor,
        record_type=THRESHOLD_RECORD_TYPE,
        payload={
            "decision_class": policy.decision_class,
            "threshold": policy.threshold,
            "authorized_witnesses": sorted(policy.authorized_witnesses),
            "witnesses": [witness_id for witness_id, _sig in sorted_shares],
            "signatures": dict(sorted_shares),
            "public_keys": keys,
            "aggregated_signature": aggregated,
            "decision_record_hash": decision_record.record_hash,
        },
    )


def verify_threshold_evidence(payload: dict[str, object]) -> bool:
    """Check a witness attestation offline and deterministically.

    Checks, in order: the payload names a decision class, a threshold,
    the authorized witnesses, the signing witnesses, their signatures
    and public keys; at least ``threshold`` distinct authorized
    witnesses signed the recorded decision record hash; every recorded
    signature checks out against its recorded public key; and the
    aggregated signature re-derives from the recorded shares.

    Args:
        payload: The attestation Evidence payload.

    Returns:
        True when every check passes; False otherwise.
    """
    threshold = payload.get("threshold")
    if not isinstance(threshold, int) or threshold <= 0:
        return False
    decision_class = payload.get("decision_class")
    if not isinstance(decision_class, str) or not decision_class:
        return False
    authorized = payload.get("authorized_witnesses")
    if not isinstance(authorized, list) or not all(isinstance(item, str) for item in authorized):
        return False
    witnesses = payload.get("witnesses")
    if not isinstance(witnesses, list) or not all(isinstance(item, str) for item in witnesses):
        return False
    signatures = payload.get("signatures")
    if not isinstance(signatures, dict):
        return False
    public_keys = payload.get("public_keys")
    if not isinstance(public_keys, dict):
        return False
    decision_hash = payload.get("decision_record_hash")
    if not isinstance(decision_hash, str) or len(decision_hash) != 64:
        return False
    aggregated = payload.get("aggregated_signature")
    if not isinstance(aggregated, str) or len(aggregated) != 64:
        return False

    authorized_set = set(authorized)
    keys: dict[str, str] = {}
    for witness_id, key in public_keys.items():
        if not isinstance(witness_id, str) or not isinstance(key, str):
            return False
        keys[witness_id] = key
    shares: list[tuple[str, str]] = []
    for witness_id in witnesses:
        if witness_id not in authorized_set:
            return False
        signature = signatures.get(witness_id)
        if not isinstance(signature, str):
            return False
        key = keys.get(witness_id)
        if key is None:
            return False
        if not verify_witness_signature(key, decision_hash, signature):
            return False
        shares.append((witness_id, signature))
    if len(shares) < threshold:
        return False
    return aggregated == aggregate_signatures(sorted(shares))
