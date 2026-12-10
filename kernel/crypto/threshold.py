"""Threshold witness cryptography (ELEV-12 Item 6).

Ed25519 primitives for k-of-n witness co-signing: each witness signs
the same bound message with a detached signature, the collected
signatures aggregate deterministically over their sorted canonical
form, and the threshold check counts distinct authorized witnesses
whose signatures check out.  Uses the cryptography library already in
the lock file; no new dependency.

Spec: ELEV-12 Item 6; Part 3 §3.5.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

__all__ = [
    "THRESHOLD_TAG",
    "WitnessKeys",
    "generate_witness_keys",
    "witness_message",
    "sign_witness_message",
    "verify_witness_signature",
    "aggregate_signatures",
    "verify_threshold",
]

#: Domain tag for witness messages and signature aggregation.
THRESHOLD_TAG = "ctc/threshold/v1"


@dataclass(frozen=True)
class WitnessKeys:
    """A SYNTHETIC witness key pair.

    Attributes:
        witness_id: The witness identifier.
        private_hex: Hex-encoded Ed25519 private key bytes.
        public_hex: Hex-encoded Ed25519 public key bytes.
    """

    witness_id: str
    private_hex: str
    public_hex: str


def generate_witness_keys(witness_id: str) -> WitnessKeys:
    """Generate a fresh SYNTHETIC witness key pair.

    Args:
        witness_id: The identifier of the witness.

    Returns:
        A :class:`WitnessKeys` pair for the witness.
    """
    private = Ed25519PrivateKey.generate()
    private_bytes = private.private_bytes_raw()
    public_bytes = private.public_key().public_bytes_raw()
    return WitnessKeys(
        witness_id=witness_id,
        private_hex=private_bytes.hex(),
        public_hex=public_bytes.hex(),
    )


def witness_message(bound_hash: str) -> bytes:
    """Build the witness message for a bound record hash.

    ``tag || bound_hash``
    """
    return THRESHOLD_TAG.encode("utf-8") + bound_hash.encode("utf-8")


def sign_witness_message(private_hex: str, bound_hash: str) -> str:
    """Sign the witness message for *bound_hash* with a witness key.

    Args:
        private_hex: Hex-encoded Ed25519 private key bytes.
        bound_hash: The hash the signature is bound to.

    Returns:
        The hex-encoded detached signature.
    """
    private = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(private_hex))
    signature = private.sign(witness_message(bound_hash))
    return signature.hex()


def verify_witness_signature(
    public_hex: str,
    bound_hash: str,
    signature_hex: str,
) -> bool:
    """Check one witness signature over the bound hash.

    Args:
        public_hex: Hex-encoded Ed25519 public key bytes.
        bound_hash: The hash the signature claims to be bound to.
        signature_hex: The hex-encoded detached signature.

    Returns:
        True when the signature checks out; False otherwise,
        including malformed keys or signatures.
    """
    try:
        public = Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_hex))
        public.verify(bytes.fromhex(signature_hex), witness_message(bound_hash))
        return True
    except ValueError, InvalidSignature:
        return False


def aggregate_signatures(shares: list[tuple[str, str]]) -> str:
    """Aggregate witness signature shares deterministically.

    The aggregation is order-independent: it hashes the canonical form
    of the shares sorted by witness id.

    Args:
        shares: ``(witness_id, signature_hex)`` pairs.

    Returns:
        The hex-encoded digest standing for the aggregated signature.
    """
    hasher = hashlib.sha256()
    hasher.update(THRESHOLD_TAG.encode("utf-8"))
    for witness_id, signature_hex in sorted(shares):
        hasher.update(witness_id.encode("utf-8"))
        hasher.update(signature_hex.encode("utf-8"))
    return hasher.hexdigest()


def verify_threshold(
    bound_hash: str,
    shares: list[tuple[str, str]],
    public_keys: dict[str, str],
    threshold: int,
) -> bool:
    """Check that at least *threshold* distinct witnesses signed.

    A share counts when its witness is in *public_keys* and its
    signature checks out.  A witness signing twice counts once.

    Args:
        bound_hash: The hash the signatures are bound to.
        shares: ``(witness_id, signature_hex)`` pairs.
        public_keys: Authorized witness ids mapped to their hex public
            keys.
        threshold: The number of distinct valid witnesses required.

    Returns:
        True when at least *threshold* distinct authorized witnesses
        produced valid signatures; False otherwise.
    """
    valid: set[str] = set()
    for witness_id, signature_hex in shares:
        public_hex = public_keys.get(witness_id)
        if public_hex is None:
            continue
        if verify_witness_signature(public_hex, bound_hash, signature_hex):
            valid.add(witness_id)
    return len(valid) >= threshold
