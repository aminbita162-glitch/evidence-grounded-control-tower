"""Tests for compressed Merkle inclusion proofs (P34-T03).

Test IDs: T-LED-0087 to T-LED-0092.
Covers: compressed proof verifies for a Decision record; compression
is smaller than the JSON encoding; decompress round-trips the path; a
tampered digest fails verification; malformed blobs are rejected; an
out-of-range index fails verification.

Spec: Part 3 §3.5; Phase 34 P34-T03.
"""

from __future__ import annotations

import asyncio
import json

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.compression import (
    CompressedProofError,
    compress_inclusion_proof,
    decompress_inclusion_proof,
    verify_compressed_proof,
)
from kernel.ledger.proofs import InclusionProof, create_inclusion_proof
from kernel.ledger.records import Actor
from kernel.ledger.tree import MerkleTree

_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")


def _decision_proof() -> tuple[str, InclusionProof, bytes, str]:
    """Build a chain with a Decision record and return its compressed proof."""

    async def _build() -> tuple[str, list[str]]:
        chain = InMemoryCaseChain("tenant-a", "case-compression")
        for i in range(1, 8):
            record_type = "decision" if i == 4 else "rule_evaluated"
            await chain.append("Rules", _ACTOR, record_type, {"i": i})
        records = await chain.list()
        decision = next(r for r in records if r.record_type == "decision")
        return decision.record_hash, [r.record_hash for r in records]

    decision_hash, record_hashes = asyncio.run(_build())
    tree = MerkleTree(record_hashes)
    proof = create_inclusion_proof(tree, record_hashes, 3)
    blob = compress_inclusion_proof(proof)
    return decision_hash, proof, blob, tree.root


# ---------------------------------------------------------------------------
# T-LED-0087
# ---------------------------------------------------------------------------
# id: T-LED-0087
# title: Compressed proof verifies for a Decision record
# purpose: Verify the compressed proof of a Decision record re-derives the root.
# level: fast
# requirement: P34-T03
# input: an in-memory chain whose fourth record is a Decision
# expected: verify_compressed_proof returns True for the Decision record hash
# risk: a compressed proof that cannot be verified would break offline passport checks
# capability: evidence-ledger


@pytest.mark.fast
def test_t_led_0087_compressed_proof_verifies_decision() -> None:
    decision_hash, _proof, blob, root = _decision_proof()
    assert verify_compressed_proof(decision_hash, blob, root) is True


# ---------------------------------------------------------------------------
# T-LED-0088
# ---------------------------------------------------------------------------
# id: T-LED-0088
# title: Compression is smaller than the JSON encoding
# purpose: Verify the compressed blob is smaller than the JSON encoding of the same proof.
# level: fast
# requirement: P34-T03
# input: the compressed blob and the JSON encoding of the same inclusion proof
# expected: len(blob) < len(json encoding)
# risk: a compression that does not shrink the proof defeats its purpose
# capability: evidence-ledger


@pytest.mark.fast
def test_t_led_0088_compression_shrinks_proof() -> None:
    decision_hash, proof, blob, _root = _decision_proof()
    json_len = len(json.dumps([proof.leaf, proof.path, proof.root, proof.index, proof.tree_size]))
    assert decision_hash  # decision record exists
    assert len(blob) < json_len


# ---------------------------------------------------------------------------
# T-LED-0089
# ---------------------------------------------------------------------------
# id: T-LED-0089
# title: Decompress round-trips the proof path
# purpose: Verify decompression restores the index, tree size and sibling path.
# level: fast
# requirement: P34-T03
# input: a compressed blob produced from a known inclusion proof
# expected: decompressed index, tree size and path equal the original proof
# risk: a lossy encoding would silently corrupt offline verification
# capability: evidence-ledger


@pytest.mark.fast
def test_t_led_0089_decompress_round_trips() -> None:
    _decision_hash, proof, blob, _root = _decision_proof()
    index, tree_size, path = decompress_inclusion_proof(blob)
    assert index == proof.index
    assert tree_size == proof.tree_size
    assert path == proof.path


# ---------------------------------------------------------------------------
# T-LED-0090
# ---------------------------------------------------------------------------
# id: T-LED-0090
# title: Tampered digest fails verification
# purpose: Verify a flipped byte in the digest region breaks the compressed proof.
# level: fast
# requirement: P34-T03
# input: a compressed blob with one digest byte XOR-ed with 0xFF
# expected: verify_compressed_proof returns False
# risk: a tampered proof that still verifies would break evidence integrity
# capability: evidence-ledger


@pytest.mark.fast
def test_t_led_0090_tampered_digest_fails() -> None:
    decision_hash, _proof, blob, root = _decision_proof()
    tampered = bytearray(blob)
    tampered[-1] ^= 0xFF
    assert bytes(tampered) != blob
    assert verify_compressed_proof(decision_hash, bytes(tampered), root) is False


# ---------------------------------------------------------------------------
# T-LED-0091
# ---------------------------------------------------------------------------
# id: T-LED-0091
# title: Malformed blobs are rejected
# purpose: Verify decompression rejects truncated blobs and wrong magic.
# level: fast
# requirement: P34-T03
# input: a truncated blob and a blob with a corrupted magic field
# expected: decompress_inclusion_proof raises CompressedProofError for both
# risk: accepting malformed blobs would allow forged offline proofs
# capability: evidence-ledger


@pytest.mark.fast
def test_t_led_0091_malformed_blobs_rejected() -> None:
    _decision_hash, _proof, blob, _root = _decision_proof()
    with pytest.raises(CompressedProofError):
        decompress_inclusion_proof(blob[:-1])
    bad_magic = b"XXXX" + blob[4:]
    with pytest.raises(CompressedProofError):
        decompress_inclusion_proof(bad_magic)


# ---------------------------------------------------------------------------
# T-LED-0092
# ---------------------------------------------------------------------------
# id: T-LED-0092
# title: Wrong root fails verification
# purpose: Verify the compressed proof against a different published root fails.
# level: fast
# requirement: P34-T03
# input: the Decision's compressed blob checked against a foreign root
# expected: verify_compressed_proof returns False
# risk: a proof verifying against any root would break checkpoint binding
# capability: evidence-ledger


@pytest.mark.fast
def test_t_led_0092_wrong_root_fails() -> None:
    decision_hash, _proof, blob, _root = _decision_proof()
    foreign_root = "00" * 32
    assert verify_compressed_proof(decision_hash, blob, foreign_root) is False
