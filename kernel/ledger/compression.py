"""Compressed Merkle inclusion proofs — offline passport compression (P34-T03).

A compressed inclusion proof is a compact binary encoding of the
sibling path that proves a ledger record (for example a Decision)
belongs to a checkpoint's Merkle tree. It carries no payload data and
can be verified offline against the published root.

Wire format (all integers big-endian):

- 4 bytes  magic ``MPC1``
- 4 bytes  leaf index
- 4 bytes  tree size
- 2 bytes  path length ``n`` (number of sibling hashes)
- ceil(n/8) bytes direction bits; bit ``i`` of the stream (MSB first
  within each byte) is 1 when sibling ``i`` sits on the LEFT of the
  current node
- 32 * n bytes concatenated sibling digests (raw, not hex)

The compressed blob replaces the JSON encoding of the proof (hex
hashes, booleans and field names) and is typically about one fifth of
its size for short paths.

Spec: Part 3 §3.5; Phase 34 P34-T03.
"""

from __future__ import annotations

import struct

from kernel.ledger.proofs import InclusionProof, verify_inclusion

__all__ = [
    "CompressedProofError",
    "MAGIC",
    "compress_inclusion_proof",
    "decompress_inclusion_proof",
    "verify_compressed_proof",
]

MAGIC = b"MPC1"
_DIGEST_BYTES = 32
_MAX_PATH = 0xFFFF
_HEADER = struct.Struct(">4sIIH")


class CompressedProofError(Exception):
    """Raised when a compressed proof blob is malformed."""


def compress_inclusion_proof(proof: InclusionProof) -> bytes:
    """Encode *proof* into a compact binary blob.

    Args:
        proof: The inclusion proof to compress.

    Returns:
        The compressed proof bytes.

    Raises:
        CompressedProofError: If the proof cannot be encoded (bad
            index, tree size, path length or sibling hash format).
    """
    if proof.index < 0 or proof.index >= proof.tree_size or proof.tree_size <= 0:
        raise CompressedProofError("invalid index or tree size")
    n = len(proof.path)
    if n > _MAX_PATH:
        raise CompressedProofError("path too long")

    direction_bits = bytearray((n + 7) // 8)
    digests = bytearray()
    for i, (sibling, is_left) in enumerate(proof.path):
        if len(sibling) != 2 * _DIGEST_BYTES:
            raise CompressedProofError(f"sibling {i}: not a 32-byte digest")
        try:
            digest = bytes.fromhex(sibling)
        except ValueError as exc:
            raise CompressedProofError(f"sibling {i}: invalid hex") from exc
        if is_left:
            direction_bits[i // 8] |= 0x80 >> (i % 8)
        digests += digest

    return (
        _HEADER.pack(MAGIC, proof.index, proof.tree_size, n)
        + bytes(direction_bits)
        + bytes(digests)
    )


def decompress_inclusion_proof(blob: bytes) -> tuple[int, int, list[tuple[str, bool]]]:
    """Decode a compressed proof blob.

    Args:
        blob: The compressed proof bytes.

    Returns:
        A tuple ``(index, tree_size, path)`` where ``path`` is the
        list of ``(sibling_hash, is_left)`` pairs, leaf-to-root.

    Raises:
        CompressedProofError: If the blob is truncated or malformed.
    """
    if len(blob) < _HEADER.size:
        raise CompressedProofError("blob shorter than header")
    magic, index, tree_size, n = _HEADER.unpack(blob[: _HEADER.size])
    if magic != MAGIC:
        raise CompressedProofError("bad magic")
    if index >= tree_size or tree_size <= 0:
        raise CompressedProofError("invalid index or tree size")
    dir_len = (n + 7) // 8
    body = blob[_HEADER.size :]
    if len(body) != dir_len + n * _DIGEST_BYTES:
        raise CompressedProofError("body length mismatch")

    path: list[tuple[str, bool]] = []
    for i in range(n):
        is_left = bool(body[i // 8] & (0x80 >> (i % 8)))
        digest = body[dir_len + i * _DIGEST_BYTES : dir_len + (i + 1) * _DIGEST_BYTES]
        path.append((digest.hex(), is_left))
    return index, tree_size, path


def verify_compressed_proof(
    record_hash: str,
    blob: bytes,
    expected_root: str,
) -> bool:
    """Verify a compressed inclusion proof offline.

    Args:
        record_hash: The ledger record hash whose membership is proven.
        blob: The compressed proof bytes.
        expected_root: The published Merkle root of the checkpoint.

    Returns:
        True when the proof re-derives ``expected_root``.
    """
    try:
        index, tree_size, path = decompress_inclusion_proof(blob)
    except CompressedProofError:
        return False
    return verify_inclusion(record_hash, index, tree_size, path, expected_root)
