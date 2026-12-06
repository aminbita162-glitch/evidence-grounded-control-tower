"""Tests T-MED-0001 to T-MED-0020: hero capture and encoder (P31-T08).

Spec: Part 4 section 4.10; P31-T08.
"""

from __future__ import annotations

import hashlib
import json
import struct
import zlib
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from tools.media.apng import ApngError, encode_apng, read_png
from tools.media.capture import build_app, load_seed, page_html, run_steps, scan_content

REPO = Path(__file__).resolve().parents[2]
MEDIA = REPO / "docs" / "media"
HERO = MEDIA / "hero.png"
POSTER = MEDIA / "hero-poster.png"
TIMING = MEDIA / "hero-timing.json"
ALT = (
    "Animated capture of a synthetic case moving from creation to its Passport in the "
    "interactive API documentation."
)


def _read_chunks(data: bytes) -> list[tuple[bytes, bytes]]:
    """Independent PNG chunk reader (does not use the encoder module)."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    chunks: list[tuple[bytes, bytes]] = []
    offset = 8
    while offset < len(data):
        length = int.from_bytes(data[offset : offset + 4], "big")
        kind = data[offset + 4 : offset + 8]
        body = data[offset + 8 : offset + 8 + length]
        crc = int.from_bytes(data[offset + 8 + length : offset + 12 + length], "big")
        assert zlib.crc32(kind + body) & 0xFFFFFFFF == crc
        chunks.append((kind, body))
        offset += 12 + length
    return chunks


def _hero() -> list[tuple[bytes, bytes]]:
    return _read_chunks(HERO.read_bytes())


def _delays_ms() -> list[float]:
    delays = []
    for kind, body in _hero():
        if kind == b"fcTL":
            num, den = struct.unpack(">HH", body[20:24])
            delays.append(1000.0 * num / (den or 100))
    return delays


def _timing() -> dict[str, object]:
    data = json.loads(TIMING.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _frames() -> list[tuple[bytes, int]]:
    rows = _timing()["frames"]
    assert isinstance(rows, list)
    return [((MEDIA / str(r["frame"])).read_bytes(), int(r["delay_ms"])) for r in rows]


def _tiny_png(colour: int, width: int = 2) -> bytes:
    raw = b"".join(b"\x00" + bytes([colour, 0, 0]) * width for _ in range(2))
    header = struct.pack(">IIBBBBB", width, 2, 8, 2, 0, 0, 0)

    def chunk(kind: bytes, body: bytes) -> bytes:
        return (
            struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
        )

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


def _steps() -> list[dict[str, object]]:
    with TestClient(build_app()) as client:
        return run_steps(client, load_seed())


# ---------------------------------------------------------------------------
# T-MED-0001
# ---------------------------------------------------------------------------
# id: T-MED-0001
# title: The animation is at most 5 MB
# purpose: The hero capture file stays within the size limit.
# level: fast
# requirement: P31-T08
# input: docs/media/hero.png
# expected: size at most 5 MB
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0001_size_limit() -> None:
    """T-MED-0001: The animation is at most 5 MB."""
    assert 0 < HERO.stat().st_size <= 5 * 1024 * 1024


# ---------------------------------------------------------------------------
# T-MED-0002
# ---------------------------------------------------------------------------
# id: T-MED-0002
# title: The animation is at most 960 pixels wide
# purpose: Width and height of the animation equal the frames and the width limit holds.
# level: fast
# requirement: P31-T08
# input: IHDR of the animation and of every frame
# expected: width at most 960, equal sizes
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0002_dimensions() -> None:
    """T-MED-0002: The animation is at most 960 pixels wide."""
    header = _hero()[0]
    assert header[0] == b"IHDR"
    width, height = struct.unpack(">II", header[1][:8])
    assert width <= 960
    for frame, _delay in _frames():
        assert read_png(frame).width == width
        assert read_png(frame).height == height


# ---------------------------------------------------------------------------
# T-MED-0003
# ---------------------------------------------------------------------------
# id: T-MED-0003
# title: The frame rate is at most 12 frames per second
# purpose: Every frame delay is at least one twelfth of a second.
# level: fast
# requirement: P31-T08
# input: fcTL delays
# expected: every delay at least 1000/12 ms
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0003_frame_rate() -> None:
    """T-MED-0003: The frame rate is at most 12 frames per second."""
    delays = _delays_ms()
    assert delays
    assert min(delays) >= 1000 / 12


# ---------------------------------------------------------------------------
# T-MED-0004
# ---------------------------------------------------------------------------
# id: T-MED-0004
# title: The capture runs about thirty seconds
# purpose: The summed frame delays equal the timing file and lie near thirty seconds.
# level: fast
# requirement: P31-T08
# input: fcTL delays and hero-timing.json
# expected: 25 to 35 seconds, equal to the timing file
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0004_duration() -> None:
    """T-MED-0004: The capture runs about thirty seconds."""
    total = sum(_delays_ms())
    assert total == pytest.approx(float(str(_timing()["duration_ms"])))
    assert 25_000 <= total <= 35_000


# ---------------------------------------------------------------------------
# T-MED-0005
# ---------------------------------------------------------------------------
# id: T-MED-0005
# title: The animation control chunk loops forever
# purpose: An independent chunk reader finds acTL before the image data with loop count zero.
# level: fast
# requirement: P31-T08
# input: docs/media/hero.png
# expected: acTL present, num_plays 0
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0005_animation_control_loops() -> None:
    """T-MED-0005: The animation control chunk loops forever."""
    kinds = [kind for kind, _body in _hero()]
    assert kinds.index(b"acTL") < kinds.index(b"IDAT")
    body = dict(_hero())[b"acTL"]
    _frames_count, plays = struct.unpack(">II", body)
    assert plays == 0


# ---------------------------------------------------------------------------
# T-MED-0006
# ---------------------------------------------------------------------------
# id: T-MED-0006
# title: The chunk reader finds every frame
# purpose: The frame count of acTL equals the fcTL chunks; sequence numbers run without gaps.
# level: fast
# requirement: P31-T08
# input: docs/media/hero.png
# expected: consistent frame and sequence numbering
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0006_every_frame_present() -> None:
    """T-MED-0006: The chunk reader finds every frame."""
    chunks = _hero()
    count, _plays = struct.unpack(">II", dict(chunks)[b"acTL"])
    controls = [b for k, b in chunks if k == b"fcTL"]
    data = [b for k, b in chunks if k == b"fdAT"]
    assert len(controls) == count
    assert len(data) == count - 1
    sequence = [int.from_bytes(b[:4], "big") for k, b in chunks if k in (b"fcTL", b"fdAT")]
    assert sequence == list(range(len(sequence)))
    assert chunks[-1][0] == b"IEND"


# ---------------------------------------------------------------------------
# T-MED-0007
# ---------------------------------------------------------------------------
# id: T-MED-0007
# title: The animation is the encoding of the stored frames
# purpose: Encoding the stored frame sequence with its timing gives the committed animation.
# level: fast
# requirement: P31-T08
# input: docs/media/hero-frames and hero-timing.json
# expected: byte equality
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0007_animation_from_stored_frames() -> None:
    """T-MED-0007: The animation is the encoding of the stored frames."""
    frames = _frames()
    assert encode_apng([f for f, _ in frames], [d for _, d in frames], plays=0) == HERO.read_bytes()


# ---------------------------------------------------------------------------
# T-MED-0008
# ---------------------------------------------------------------------------
# id: T-MED-0008
# title: The encoder gives equal bytes for equal frames
# purpose: Two encodings of equal frames are equal; equal neighbours merge into one frame.
# level: fast
# requirement: P31-T08
# input: small SYNTHETIC frames
# expected: equal bytes and merged frames
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0008_equal_frames_equal_bytes() -> None:
    """T-MED-0008: The encoder gives equal bytes for equal frames."""
    red, blue = _tiny_png(200), _tiny_png(20)
    first = encode_apng([red, red, blue], [100, 100, 200])
    assert first == encode_apng([red, red, blue], [100, 100, 200])
    count, _plays = struct.unpack(">II", dict(_read_chunks(first))[b"acTL"])
    assert count == 2


# ---------------------------------------------------------------------------
# T-MED-0009
# ---------------------------------------------------------------------------
# id: T-MED-0009
# title: The encoder refuses more than 12 frames per second
# purpose: A frame delay below the limit is refused.
# level: fast
# requirement: P31-T08
# input: a 50 ms delay
# expected: ApngError
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0009_rejects_fast_frames() -> None:
    """T-MED-0009: The encoder refuses more than 12 frames per second."""
    with pytest.raises(ApngError):
        encode_apng([_tiny_png(1), _tiny_png(2)], [50, 100])


# ---------------------------------------------------------------------------
# T-MED-0010
# ---------------------------------------------------------------------------
# id: T-MED-0010
# title: The encoder refuses frames of different sizes
# purpose: Frames must share size and colour type.
# level: fast
# requirement: P31-T08
# input: frames of width 2 and 3
# expected: ApngError
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0010_rejects_mixed_sizes() -> None:
    """T-MED-0010: The encoder refuses frames of different sizes."""
    with pytest.raises(ApngError):
        encode_apng([_tiny_png(1, 2), _tiny_png(1, 3)], [100, 100])


# ---------------------------------------------------------------------------
# T-MED-0011
# ---------------------------------------------------------------------------
# id: T-MED-0011
# title: The poster is a static frame of the capture
# purpose: The poster has no animation chunk and equals the last stored frame.
# level: fast
# requirement: P31-T08
# input: hero-poster.png
# expected: static PNG equal to the final frame
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0011_static_poster() -> None:
    """T-MED-0011: The poster is a static frame of the capture."""
    poster = POSTER.read_bytes()
    assert b"acTL" not in [k for k, _ in _read_chunks(poster)]
    assert poster == _frames()[-1][0]


# ---------------------------------------------------------------------------
# T-MED-0012
# ---------------------------------------------------------------------------
# id: T-MED-0012
# title: The timing file lists exactly the stored frames
# purpose: Every stored frame is listed once with its hash and delay.
# level: fast
# requirement: P31-T08
# input: hero-frames and hero-timing.json
# expected: equal file set and hashes
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0012_timing_file_matches_frames() -> None:
    """T-MED-0012: The timing file lists exactly the stored frames."""
    rows = _timing()["frames"]
    assert isinstance(rows, list)
    listed = {str(r["frame"]): str(r["sha256"]) for r in rows}
    stored = {
        f"hero-frames/{p.name}": hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (MEDIA / "hero-frames").glob("*.png")
    }
    assert listed == stored


# ---------------------------------------------------------------------------
# T-MED-0013
# ---------------------------------------------------------------------------
# id: T-MED-0013
# title: The capture carries the fixed alternative text
# purpose: The timing file and the README use the fixed alternative text for the animation.
# level: fast
# requirement: P31-T08
# input: hero-timing.json and README.md
# expected: fixed text in both
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0013_alternative_text() -> None:
    """T-MED-0013: The capture carries the fixed alternative text."""
    assert _timing()["alt"] == ALT
    assert f"![{ALT}](docs/media/hero.png)" in (REPO / "README.md").read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# T-MED-0014
# ---------------------------------------------------------------------------
# id: T-MED-0014
# title: The captured page carries the SYNTHETIC label
# purpose: The page header shows the on-screen label SYNTHETIC DATA.
# level: fast
# requirement: P31-T08
# input: the capture page
# expected: label present in the header
# risk: RSK-P-14
# capability: none
@pytest.mark.fast
def test_T_MED_0014_on_screen_label() -> None:
    """T-MED-0014: The captured page carries the SYNTHETIC label."""
    html = page_html()
    assert '<span class="label">SYNTHETIC DATA</span>' in html
    assert _timing()["label"] == "SYNTHETIC DATA"


# ---------------------------------------------------------------------------
# T-MED-0015
# ---------------------------------------------------------------------------
# id: T-MED-0015
# title: The capture script is repeatable from its seed
# purpose: Two runs of the capture steps from the seed show equal content.
# level: fast
# requirement: P31-T08
# input: two runs on fresh stacks
# expected: equal content
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0015_repeatable_from_seed() -> None:
    """T-MED-0015: The capture script is repeatable from its seed."""
    assert _steps() == _steps()
    assert load_seed()["seed"] == _timing()["seed"]


# ---------------------------------------------------------------------------
# T-MED-0016
# ---------------------------------------------------------------------------
# id: T-MED-0016
# title: The capture runs one case from creation to its Passport
# purpose: The steps start with case creation and end with a Passport verified offline.
# level: fast
# requirement: P31-T08
# input: the capture steps
# expected: creation first, verified Passport last, all 200
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_MED_0016_creation_to_passport() -> None:
    """T-MED-0016: The capture runs one case from creation to its Passport."""
    steps = _steps()
    requests = [str(s["request"]) for s in steps]
    assert requests[1] == "POST /api/v1/cases"
    assert requests[-1] == "GET /capture/passport"
    assert all(s["status"] == 200 for s in steps)
    passport = steps[-1]["response"]
    assert isinstance(passport, dict)
    assert passport["standalone_verifier"] == "pass"
    assert passport["case_label"] == "SYNTHETIC"
    assert "not an API operation" in str(passport["source"])


# ---------------------------------------------------------------------------
# T-MED-0017
# ---------------------------------------------------------------------------
# id: T-MED-0017
# title: No personal data or real host name in the captured pages
# purpose: The page and every shown request and response pass the content scan.
# level: fast
# requirement: P31-T08
# input: capture page and step content
# expected: no hit
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0017_no_personal_data_or_hosts() -> None:
    """T-MED-0017: No personal data or real host name in the captured pages."""
    assert scan_content(page_html()) == []
    assert scan_content(json.dumps(_steps())) == []


# ---------------------------------------------------------------------------
# T-MED-0018
# ---------------------------------------------------------------------------
# id: T-MED-0018
# title: The content scan finds seeded personal data and host names
# purpose: An e-mail address, a phone number and a real host name are detected.
# level: fast
# requirement: P31-T08
# input: a seeded text
# expected: each kind found
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0018_scan_detects_seeds() -> None:
    """T-MED-0018: The content scan finds seeded personal data and host names."""
    hits = scan_content(
        "write to person@example.com, call +44 20 7946 0000, open portal.customs.gov"
    )
    assert any(h.startswith("e-mail address") for h in hits)
    assert any(h.startswith("phone number") for h in hits)
    assert "host name: portal.customs.gov" in hits


# ---------------------------------------------------------------------------
# T-MED-0019
# ---------------------------------------------------------------------------
# id: T-MED-0019
# title: The media files carry no metadata
# purpose: Animation, poster and frames hold no text, time or EXIF chunks.
# level: fast
# requirement: P31-T08
# input: every PNG under docs/media
# expected: only image and animation chunks
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0019_no_metadata_chunks() -> None:
    """T-MED-0019: The media files carry no metadata."""
    allowed = {b"IHDR", b"IDAT", b"IEND", b"acTL", b"fcTL", b"fdAT", b"sRGB", b"gAMA", b"pHYs"}
    for path in [HERO, POSTER, *(MEDIA / "hero-frames").glob("*.png")]:
        kinds = {k for k, _ in _read_chunks(path.read_bytes())}
        assert kinds <= allowed, (path.name, kinds - allowed)


# ---------------------------------------------------------------------------
# T-MED-0020
# ---------------------------------------------------------------------------
# id: T-MED-0020
# title: The capture uses a fixed seed, fixed timing and the loopback host
# purpose: The seed file fixes seed, viewport and holds; the script contacts only 127.0.0.1.
# level: fast
# requirement: P31-T08
# input: tools/media/seed.json and capture.py
# expected: fixed values, loopback only
# risk: an unsafe hero capture
# capability: none
@pytest.mark.fast
def test_T_MED_0020_fixed_seed_and_loopback() -> None:
    """T-MED-0020: The capture uses a fixed seed, fixed timing and the loopback host."""
    seed = load_seed()
    assert seed["seed"] == 42
    assert seed["viewport"] == [960, 600]
    holds = seed["hold_ms"]
    assert isinstance(holds, dict)
    assert min(int(v) for v in holds.values()) >= 84
    source = (REPO / "tools/media/capture.py").read_text(encoding="utf-8")
    assert "http://127.0.0.1:" in source
    assert "https://" not in source
