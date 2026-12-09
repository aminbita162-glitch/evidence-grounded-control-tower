"""Docs gate — README and documentation checks (P00-T09, completed in P31-T09).

Checks ``README.md`` against the fixed texts of ``<<<P8-README-FIXED>>>`` and
the phase table of ``tools/gate/phases.toml``:

* Required lines present (honesty lines 1-2, project name, tagline).
* No code blocks (triple backtick).
* Forbidden patterns absent (marketing adjectives, compliance claims).
* Build Progress rows equal the phase count in ``phases.toml``.
* Links resolve (local relative links exist).
* The tick is set only by the phase-end command (no hand-edited ticks).

Completed in P31-T09:

* README section order and titles, required fixed lines, no indented code.
* In README.md and docs/: links resolve (internal files and anchors, external
  links only to allowlisted hosts), every documented example runs to its
  documented output, dates are month-level, English only, no marketing
  adjectives.
* Generated documents (README, badges, NOTICE, summaries, guide, residual-risk
  report) equal their regeneration; planned-work rows resolve.
* Every claim of the claims register cites resolving evidence and appears at
  its locations.
* Media limits of the hero capture.
* The clean-clone test (``tools/docs/cleanclone.py``) follows only the
  quickstart in a fresh clone within its documented time.

Invokable as ``python -m tools.gate.gates.docs``.
Exit codes: 0 all checks pass, 1 any check fails, 2 misconfiguration.

Spec: Part 6 §6.2, Part 8 §8.3, P00-T09.
"""

from __future__ import annotations

import json
import os
import re
import sys
import tomllib
from pathlib import Path

__all__ = [
    "DocsError",
    "REQUIRED_HONESTY_LINES",
    "PROJECT_NAME",
    "PROJECT_TAGLINE",
    "FORBIDDEN_PATTERNS",
    "load_phases_count",
    "check_required_lines",
    "check_no_code_blocks",
    "check_forbidden_patterns",
    "check_build_progress",
    "check_links",
    "check_ticks",
    "check_docs",
    "check_section_order",
    "check_readme_lines",
    "check_indented_code",
    "check_text_rules",
    "scanned_documents",
    "check_document_tree",
    "check_generated_documents",
    "check_claim_evidence",
    "check_media",
    "check_clean_clone",
    "check_complete",
    "main",
]


class DocsError(Exception):
    """A docs gate configuration error."""


REQUIRED_HONESTY_LINES: tuple[str, ...] = (
    "A person's worth lies in their honesty.",
    "This holds regardless of position, title or role.",
)

PROJECT_NAME = "Evidence-Grounded Control Tower"
PROJECT_TAGLINE = "Evidence-grounded advisory pre-checks for customs and transit cases."

FORBIDDEN_PATTERNS: tuple[str, ...] = (
    "powerful",
    "elegant",
    "seamless",
    "robust",
    "cutting-edge",
    "industry-leading",
    "world-class",
    "revolutionary",
    "game-changing",
    "next-generation",
    "state-of-the-art",
    "best-in-class",
    "lightning-fast",
    "blazing fast",
    "compliant with",
    "in compliance with",
    "certified",
    "conforms to",
    "conformant",
    "meets the requirements of",
    "guarantees",
    "guaranteed",
    "risk-free",
    "no risk",
    "fully mitigated",
    "eliminates all",
)


def _repo_root() -> Path:
    """Resolve the repository root, respecting GATE_ROOT if set."""
    gate_root = os.environ.get("GATE_ROOT")
    if gate_root:
        return Path(gate_root).resolve()
    return Path(__file__).resolve().parents[3]


def _gate_dir() -> Path:
    """The ``tools/gate`` package directory (parent of this module's package)."""
    return Path(__file__).resolve().parents[1]


def load_phases_count(path: Path) -> int:
    """Count the ``[phase.PNN]`` entries in a ``phases.toml`` file."""
    try:
        with path.open("rb") as stream:
            raw: object = tomllib.load(stream)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise DocsError(f"cannot load phases.toml: {exc}") from exc
    phase_table: object = raw.get("phase") if isinstance(raw, dict) else None
    if not isinstance(phase_table, dict):
        raise DocsError("phases.toml has no [phase.*] tables")
    return len(phase_table)


def check_required_lines(text: str) -> list[str]:
    """Check that the honesty lines, project name and tagline are present."""
    errors: list[str] = []
    for line in REQUIRED_HONESTY_LINES:
        if line not in text:
            errors.append(f"missing required line: {line}")
    if PROJECT_NAME not in text:
        errors.append(f"missing project name: {PROJECT_NAME}")
    if PROJECT_TAGLINE not in text:
        errors.append(f"missing project tagline: {PROJECT_TAGLINE}")
    return errors


def check_no_code_blocks(text: str) -> list[str]:
    """Check that the README contains no triple-backtick code blocks."""
    if "```" in text:
        return ["README contains a fenced code block (triple backtick)"]
    return []


def check_forbidden_patterns(text: str) -> list[str]:
    """Check that no forbidden patterns appear in the README."""
    errors: list[str] = []
    lower = text.lower()
    for pattern in FORBIDDEN_PATTERNS:
        if pattern.lower() in lower:
            errors.append(f"forbidden pattern in README: {pattern}")
    return errors


def check_build_progress(text: str, phases_count: int) -> list[str]:
    """Check that the Build Progress row count matches the phases count."""
    rows = re.findall(r"^\|\s*P\d{2}\s*\|", text, re.MULTILINE)
    if len(rows) != phases_count:
        return [f"Build Progress has {len(rows)} rows, expected {phases_count}"]
    return []


def check_links(text: str, readme_path: Path) -> list[str]:
    """Check that markdown links in the README resolve."""
    errors: list[str] = []
    for match in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", text):
        url = match.group(1).strip()
        if url.startswith(("http://", "https://", "#", "mailto:")):
            continue
        target = readme_path.parent / url
        if not target.exists():
            errors.append(f"broken link: {url}")
    return errors


def check_ticks(text: str, last_completed_phase: str | None) -> list[str]:
    """Check that no Build Progress row has a hand-edited tick.

    A tick is allowed only for phases at or before the last completed phase
    recorded in ``STATE.json``.  When no state is available, no ticks are
    allowed at all (nothing has been completed).
    """
    errors: list[str] = []
    if last_completed_phase is None:
        completed_num = -1
    else:
        try:
            completed_num = int(last_completed_phase[1:])
        except ValueError, IndexError:
            completed_num = -1
    for match in re.finditer(r"^\|\s*(P\d{2})\s*\|.*$", text, re.MULTILINE):
        line = match.group(0)
        phase = match.group(1)
        phase_num = int(phase[1:])
        if "✓" in line and phase_num > completed_num:
            errors.append(f"Build Progress row {phase} has a tick but the phase is not completed")
    return errors


def check_docs(
    readme_path: Path,
    phases_path: Path,
    state_path: Path | None = None,
) -> list[str]:
    """Run all docs checks.  Returns a list of error messages (empty = pass)."""
    if not readme_path.is_file():
        return [f"README not found: {readme_path}"]
    try:
        text = readme_path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"cannot read README: {exc}"]

    try:
        phases_count = load_phases_count(phases_path)
    except DocsError as exc:
        return [str(exc)]

    errors: list[str] = []
    errors.extend(check_required_lines(text))
    errors.extend(check_no_code_blocks(text))
    errors.extend(check_forbidden_patterns(text))
    errors.extend(check_build_progress(text, phases_count))
    errors.extend(check_links(text, readme_path))

    last_completed: str | None = None
    if state_path is not None and state_path.is_file():
        try:
            raw: object = json.loads(state_path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                value = raw.get("last_completed_phase")
                if isinstance(value, str):
                    last_completed = value
        except OSError, json.JSONDecodeError:
            pass
    errors.extend(check_ticks(text, last_completed))

    return errors


# ---------------------------------------------------------------------------
# Completed docs gate (P31-T09)
# ---------------------------------------------------------------------------

SECTION_TITLES: tuple[str, ...] = (
    "1 Hero capture",
    "2 Level label",
    "3 Author",
    "4 What it is and is not",
    "5 Problem and outcome",
    "6 Architecture at a glance",
    "7 Capabilities",
    "8 Trust model",
    "9 Build Progress",
    "10 Quality gates",
    "11 Requirements and standards conformance",
    "12 Data, security and licence",
    "13 Usage guide and version",
    "14 Operational Surface (Candidate)",
)

REQUIRED_README_LINES: tuple[str, ...] = (
    "Enterprise Production-Grade Tier 5",
    "Level labels describe an engineering target, not a present claim.",
    "AI Architect Amin Azimi - End to End System Development & Business Challenge",
    "Azimi Innovation Lab",
    "Project: Evidence-Grounded Control Tower",
    "SYNTHETIC DATA",
    "Animated capture of a synthetic case moving from creation to its Passport in the "
    "interactive API documentation.",
    "Outputs are advisory pre-checks based on the listed sources and labels.",
    "A person decides before any irreversible action.",
    "Test data is SYNTHETIC unless a record states another origin.",
    "The product does not provide legal advice or customs advice.",
    "Residual risks are listed in the register with their scores, controls and acceptance "
    "status. Scores are estimates made with the stated scales and are not measurements. This "
    "statement makes no claim of compliance, certification or conformity with any standard or "
    "regulation.",
)

#: Marketing adjectives banned in every scanned document.
MARKETING_WORDS: tuple[str, ...] = (
    "powerful",
    "elegant",
    "seamless",
    "robust",
    "cutting-edge",
    "world-class",
    "revolutionary",
    "game-changing",
    "next-generation",
    "state-of-the-art",
    "best-in-class",
    "industry-leading",
    "lightning-fast",
    "blazing fast",
)

#: Documents not scanned for dates, language and wording: the owner's and the
#: gate's own records, and the release plan.
UNSCANNED_PREFIXES: tuple[str, ...] = (
    "docs/ledger/",
    "docs/phase-reports/",
    "docs/decisions/",
    "docs/release/",
)

_DAY_DATE_RE = re.compile(
    r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2} (?:January|February|March|April|May|June|July|August"
    r"|September|October|November|December) \d{4}\b"
)
_NON_ENGLISH_RE = re.compile(r"[\u0370-\u03ff\u0400-\u04ff\u0590-\u06ff\u0750-\u077f\u3040-\u9fff]")
_MAX_MEDIA_BYTES = 5 * 1024 * 1024


def check_section_order(text: str) -> list[str]:
    """Check that the README section titles appear exactly and in the fixed order."""
    lines = text.splitlines()
    errors: list[str] = []
    if tuple(lines[:2]) != REQUIRED_HONESTY_LINES:
        errors.append("README lines 1 and 2 are not the honesty statement")
    titles = tuple(line[3:] for line in lines if line.startswith("## "))
    if titles != SECTION_TITLES:
        errors.append(f"README section titles differ from the fixed order: {list(titles)}")
    return errors


def check_readme_lines(text: str) -> list[str]:
    """Check the fixed lines of Part 8 §8.3 and the month-level version line."""
    errors = [
        f"missing required line: {line}" for line in REQUIRED_README_LINES if line not in text
    ]
    if not re.search(r"^Version 1, [A-Z][a-z]+ \d{4}\.?$", text, re.MULTILINE):
        errors.append("missing version and month line")
    return errors


def check_indented_code(text: str) -> list[str]:
    """Check that no indented or tilde code block appears in the README."""
    if "~~~" in text or re.search(r"^(?:    |\t)\S", text, re.MULTILINE):
        return ["README contains an indented or tilde code block"]
    return []


def check_text_rules(text: str, name: str) -> list[str]:
    """Month-level dates, English only and no marketing adjectives in one document."""
    errors: list[str] = []
    for match in _DAY_DATE_RE.finditer(text):
        errors.append(f"{name}: date finer than a month: {match.group(0)}")
    if _NON_ENGLISH_RE.search(text):
        errors.append(f"{name}: text outside English")
    lower = text.lower()
    for word in MARKETING_WORDS:
        if re.search(rf"\b{re.escape(word)}\b", lower):
            errors.append(f"{name}: marketing adjective: {word}")
    return errors


def scanned_documents(root: Path) -> list[Path]:
    """Return README.md and the Markdown documents under docs/ that the gate scans."""
    paths = [root / "README.md"] if (root / "README.md").is_file() else []
    docs = root / "docs"
    if docs.is_dir():
        for path in sorted(docs.rglob("*.md")):
            relative = path.relative_to(root).as_posix()
            if not relative.startswith(UNSCANNED_PREFIXES):
                paths.append(path)
    return paths


def check_document_tree(root: Path) -> list[str]:
    """Links, examples, dates, language and wording of every scanned document."""
    from tools.docs.examples import check_examples
    from tools.docs.links import check_links

    errors: list[str] = []
    documents = scanned_documents(root)
    for path in documents:
        text = path.read_text(encoding="utf-8")
        name = path.relative_to(root).as_posix()
        errors.extend(check_text_rules(text, name))
        errors.extend(check_links(path, root))
    _count, example_errors = check_examples(documents)
    errors.extend(example_errors)
    return errors


def check_generated_documents(root: Path) -> list[str]:
    """Generated README, badges, notices, summaries, guide and risk report are current."""
    errors: list[str] = []
    if not (root / "tools" / "docs" / "readme.py").is_file():
        return errors
    from tools.docs import guide, notices, readme, residual

    expected = {**readme.outputs(root), **notices.generate(root)}
    for relative, text in expected.items():
        target = root / relative
        if not target.is_file() or target.read_text(encoding="utf-8") != text:
            errors.append(f"stale generated file: {relative}")
    errors.extend(readme.check_planned_work(readme.planned_work(root), root))
    errors.extend(residual.check(root))
    source = (root / guide.GUIDE_MD).read_text(encoding="utf-8")
    html_path = root / guide.GUIDE_HTML
    if not html_path.is_file() or html_path.read_text(encoding="utf-8") != guide.render_html(
        source
    ):
        errors.append(f"stale generated file: {guide.GUIDE_HTML.as_posix()}")
    manifest = json.loads((root / guide.GUIDE_MANIFEST).read_text(encoding="utf-8"))
    import hashlib

    if manifest.get("source_sha256") != hashlib.sha256(html_path.read_bytes()).hexdigest():
        errors.append("printed guide was not produced from the current HTML")
    pdf = (root / guide.GUIDE_PDF).read_bytes()
    if manifest.get("pdf_sha256") != hashlib.sha256(pdf).hexdigest():
        errors.append("printed guide differs from its manifest")
    return errors


def check_claim_evidence(root: Path) -> list[str]:
    """Every registered claim cites evidence that exists and appears where it says."""
    register = root / "claims" / "register.json"
    if not register.is_file():
        return []
    data = json.loads(register.read_text(encoding="utf-8"))
    index = root / "test-house" / "INDEX.md"
    test_ids = (
        set(
            re.findall(
                r"^\| (T-[A-Z0-9]+-\d{4}) \|", index.read_text(encoding="utf-8"), re.MULTILINE
            )
        )
        if index.is_file()
        else set()
    )
    sources_file = root / "data" / "registry" / "sources.yaml"
    sources = (
        set(re.findall(r"source_id: (\S+)", sources_file.read_text(encoding="utf-8")))
        if sources_file.is_file()
        else set()
    )
    errors: list[str] = []
    for claim in data.get("claims", []):
        if not isinstance(claim, dict):
            continue
        evidence = [str(e) for e in claim.get("evidence", []) or []]
        if not evidence:
            errors.append(f"claim {claim.get('id')} has no evidence")
        for item in evidence:
            if item not in test_ids and item not in sources and not item.startswith("gate:"):
                errors.append(f"claim {claim.get('id')}: evidence does not resolve: {item}")
        for location in claim.get("locations", []) or []:
            path = root / str(location)
            if path.is_file() and str(claim.get("wording")) not in path.read_text(encoding="utf-8"):
                errors.append(f"claim {claim.get('id')}: wording not found in {location}")
    return errors


def check_media(root: Path) -> list[str]:
    """Media limits of the hero capture (P31-T08): size, width, frame rate, looping."""
    hero = root / "docs" / "media" / "hero.png"
    if not hero.is_file():
        return []
    data = hero.read_bytes()
    errors: list[str] = []
    if len(data) > _MAX_MEDIA_BYTES:
        errors.append("hero capture is larger than 5 MB")
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return [*errors, "hero capture is not a PNG file"]
    offset, chunks = 8, []
    while offset + 8 <= len(data):
        length = int.from_bytes(data[offset : offset + 4], "big")
        chunks.append((data[offset + 4 : offset + 8], data[offset + 8 : offset + 8 + length]))
        offset += 12 + length
    kinds = [kind for kind, _ in chunks]
    if not chunks or kinds[0] != b"IHDR":
        return [*errors, "hero capture has no header"]
    if int.from_bytes(chunks[0][1][:4], "big") > 960:
        errors.append("hero capture is wider than 960 pixels")
    control = dict(chunks).get(b"acTL")
    if control is None:
        errors.append("hero capture is not animated")
    elif int.from_bytes(control[4:8], "big") != 0:
        errors.append("hero capture does not loop")
    for kind, body in chunks:
        if kind == b"fcTL":
            num = int.from_bytes(body[20:22], "big")
            den = int.from_bytes(body[22:24], "big") or 100
            if num * 12 < den:
                errors.append("hero capture exceeds 12 frames per second")
                break
    if not (root / "docs" / "media" / "hero-poster.png").is_file():
        errors.append("hero capture has no poster frame")
    if not (root / "docs" / "media" / "hero-timing.json").is_file():
        errors.append("hero capture has no timing file")
    return errors


def check_clean_clone(root: Path) -> list[str]:
    """Run the clean-clone test when *root* is a Git work tree with a quickstart."""
    if not (root / ".git").exists() or not (root / "docs" / "guide" / "quickstart.md").is_file():
        return []
    from tools.docs.cleanclone import run_clean_clone

    _elapsed, errors = run_clean_clone(root)
    return errors


def check_complete(root: Path, readme_text: str) -> list[str]:
    """Run every rule added to the docs gate by P31-T09."""
    errors: list[str] = []
    errors.extend(check_section_order(readme_text))
    errors.extend(check_readme_lines(readme_text))
    errors.extend(check_indented_code(readme_text))
    errors.extend(check_document_tree(root))
    errors.extend(check_generated_documents(root))
    errors.extend(check_claim_evidence(root))
    errors.extend(check_media(root))
    return errors


def main() -> int:
    """Entry point for the docs gate."""
    readme = Path.cwd() / "README.md"
    root = _repo_root()
    phases = _gate_dir() / "phases.toml"
    state = root / "docs" / "state" / "STATE.json"
    errors = check_docs(readme, phases, state)
    if readme.is_file():
        errors.extend(check_complete(root, readme.read_text(encoding="utf-8")))
    if not errors:
        errors.extend(check_clean_clone(root))
    if errors:
        for error in errors:
            print(f"docs: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
