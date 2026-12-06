"""Project-owned animated PNG encoder (P31-T08).

Standard library only.  ``encode_apng`` assembles PNG frames of equal size and
colour type into one animated PNG: the first frame is the default image
(``IDAT``), every frame has a frame control chunk (``fcTL``) and later frames
carry their image data in frame data chunks (``fdAT``).  Consecutive frames
with equal image data are merged into one frame whose delay is the sum, so
equal input frames give equal output bytes and a still part of the capture
costs one frame.

Spec: Part 4 §4.10; P31-T08.
"""

from __future__ import annotations

import struct
import zlib
from dataclasses import dataclass

__all__ = [
    "PNG_SIGNATURE",
    "MIN_DELAY_MS",
    "ApngError",
    "Frame",
    "read_png",
    "encode_apng",
]

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
#: The shortest frame delay allowed: at most 12 frames per second.
MIN_DELAY_MS = 84


class ApngError(ValueError):
    """A frame cannot be encoded."""


@dataclass(frozen=True)
class Frame:
    """One decoded PNG frame: its header and its compressed image data."""

    width: int
    height: int
    header: bytes
    data: bytes


def _chunks(png: bytes) -> list[tuple[bytes, bytes]]:
    if not png.startswith(PNG_SIGNATURE):
        raise ApngError("not a PNG file")
    chunks: list[tuple[bytes, bytes]] = []
    offset = len(PNG_SIGNATURE)
    while offset < len(png):
        (length,) = struct.unpack(">I", png[offset : offset + 4])
        kind = png[offset + 4 : offset + 8]
        body = png[offset + 8 : offset + 8 + length]
        (crc,) = struct.unpack(">I", png[offset + 8 + length : offset + 12 + length])
        if zlib.crc32(kind + body) & 0xFFFFFFFF != crc:
            raise ApngError(f"bad CRC in chunk {kind!r}")
        chunks.append((kind, body))
        offset += 12 + length
    return chunks


def read_png(png: bytes) -> Frame:
    """Return the header and concatenated image data of a non-animated PNG."""
    chunks = _chunks(png)
    if not chunks or chunks[0][0] != b"IHDR":
        raise ApngError("PNG does not start with IHDR")
    header = chunks[0][1]
    width, height = struct.unpack(">II", header[:8])
    if header[12] != 0:
        raise ApngError("interlaced frames are not supported")
    data = b"".join(body for kind, body in chunks if kind == b"IDAT")
    if not data:
        raise ApngError("PNG has no image data")
    return Frame(width=width, height=height, header=header, data=data)


def _chunk(kind: bytes, body: bytes) -> bytes:
    crc = zlib.crc32(kind + body) & 0xFFFFFFFF
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", crc)


def encode_apng(frames: list[bytes], delays_ms: list[int], *, plays: int = 0) -> bytes:
    """Encode PNG *frames* shown for *delays_ms* each into an animated PNG.

    *plays* is the loop count (0 loops forever).  Every delay must be at least
    :data:`MIN_DELAY_MS` so the frame rate stays at or below 12 per second.
    """
    if not frames or len(frames) != len(delays_ms):
        raise ApngError("frames and delays must be non-empty and of equal length")
    if any(delay < MIN_DELAY_MS for delay in delays_ms):
        raise ApngError(
            f"a frame delay is below {MIN_DELAY_MS} ms (more than 12 frames per second)"
        )
    decoded = [read_png(frame) for frame in frames]
    first = decoded[0]
    if any(f.header != first.header for f in decoded):
        raise ApngError("all frames must have the same size and colour type")
    merged: list[tuple[bytes, int]] = []
    for frame, delay in zip(decoded, delays_ms, strict=True):
        if merged and merged[-1][0] == frame.data:
            merged[-1] = (frame.data, merged[-1][1] + delay)
        else:
            merged.append((frame.data, delay))
    out = [PNG_SIGNATURE, _chunk(b"IHDR", first.header)]
    out.append(_chunk(b"acTL", struct.pack(">II", len(merged), plays)))
    sequence = 0
    for index, (data, delay) in enumerate(merged):
        control = struct.pack(
            ">IIIIIHHBB", sequence, first.width, first.height, 0, 0, delay, 1000, 0, 0
        )
        out.append(_chunk(b"fcTL", control))
        sequence += 1
        if index == 0:
            out.append(_chunk(b"IDAT", data))
        else:
            out.append(_chunk(b"fdAT", struct.pack(">I", sequence) + data))
            sequence += 1
    out.append(_chunk(b"IEND", b""))
    return b"".join(out)
