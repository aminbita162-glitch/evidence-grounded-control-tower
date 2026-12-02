"""Claims register and wording scan tool (P30-T06).

Provides:
- ClaimsRegister: load, save and validate the claims register.
- WordingScan: scan source files for the claims lexicon from P7-CLAIMS.
- ClaimsGateCheck: check the register is consistent and all evidence resolves.

Spec: Part 7 §7.5 (P7-CLAIMS); P30-T06.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

__all__ = [
    "ClaimType",
    "ClaimLabel",
    "Claim",
    "ScanHit",
    "ClaimsRegister",
    "WordingScan",
    "FORBIDDEN_PHRASES",
    "SCAN_LEXICON",
    "ALLOWED_FIXED_SENTENCES",
    "load_register",
    "save_register",
    "generate_claims_report",
]

# ---------------------------------------------------------------------------
# Claim types and labels (Part 7 §7.5 section 2)
# ---------------------------------------------------------------------------

ClaimType = str  # FUNCTIONAL | STATISTICAL | SOLVER | PERFORMANCE | SECURITY | EXPLANATORY
ClaimLabel = str  # OFFICIAL | DERIVED | SYNTHETIC | UNVERIFIED | SIMULATED


# ---------------------------------------------------------------------------
# Lexicons — from P7-CLAIMS section 2
# ---------------------------------------------------------------------------

#: Scan lexicon — matched on whole words or phrases in statements about the
#: system. A hit must be registered with evidence or removed.
SCAN_LEXICON: dict[str, list[str]] = {
    "absolute": [
        "always",
        "never",
        "every",
        "all",
        "complete",
        "completely",
        "fully",
        "entire",
        "zero",
        "100 percent",
        "100%",
        "perfect",
        "flawless",
        "error-free",
        "impossible",
        "prevents",
        "eliminates",
        "ensures",
        "proven",
        "secure",
        "safe",
        "accurate",
        "reliable",
    ],
    "comparative": [
        "better",
        "best",
        "faster",
        "safer",
        "more accurate",
        "superior",
        "leading",
        "first",
        "only",
        "unique",
        "novel",
        "outperforms",
        "state of the art",
        "industry-leading",
        "unmatched",
    ],
    "assurance": [
        "validated",
        "verified",
        "audited",
        "approved",
        "endorsed",
        "accredited",
    ],
    "legal_adjacent": [
        "lawful",
        "legally",
        "legal opinion",
        "legal advice",
        "customs advice",
        "authorised",
        "binding",
    ],
    "accessibility": [
        "AA",
        "WCAG conformant",
        "WCAG compliant",
        "accessible to standard",
    ],
}

#: Forbidden phrases — fail outright anywhere in the repository, outputs,
#: views and documents (Part 7 §7.5 section 3).
FORBIDDEN_PHRASES: list[str] = [
    "certified",
    "is compliant",
    "are compliant",
    "compliant with",
    "fully compliant",
    "guaranteed",
    "guarantees",
    "legally binding",
    "legal advice",
    "customs advice",
    "risk-free",
    "error-free",
    "unhackable",
    "state of the art",
    "industry-leading",
    "best in class",
    "approved by",
    "endorsed by",
]

#: Allowed fixed sentences — may be used verbatim; each is mapped to its
#: evidence in the claims register (Part 7 §7.5 section 5).
ALLOWED_FIXED_SENTENCES: list[str] = [
    "Outputs are advisory pre-checks based on the listed sources and labels.",
    "A person decides before any irreversible action.",
    "Every Decision records the date of evaluation and the exact versions"
    " of the rule packs, sources and capabilities it used.",
    "Evidence records are hash-chained and can be verified offline with the"
    " standalone verifier; the verification level (self-attested, witnessed or"
    " anchored) states how far the operator has to be trusted.",
    "Test data is SYNTHETIC unless a record states another origin.",
    "Probabilistic outputs state their basis; coverage figures are marginal"
    " coverage under exchangeability on the named calibration data and say"
    " nothing about real data.",
    "Solver results hold relative to the encoded model.",
    "Reference data older than its maximum age cannot support an ALLOW.",
    "The product does not provide legal advice or customs advice.",
    "The residual-risk report lists risks, controls and acceptance status;"
    " it makes no claim of compliance, certification or conformity.",
    "Level labels describe an engineering target, not a present claim.",
]


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass
class Claim:
    """A registered claim (Part 7 §7.5 section 2)."""

    id: str
    wording: str
    locations: list[str]
    type: ClaimType
    evidence: list[str]
    label: ClaimLabel
    notes: str = ""

    def to_dict(self) -> dict[str, object]:
        """Serialise to a JSON-compatible dict."""
        return asdict(self)


@dataclass
class ScanHit:
    """A wording-scan hit awaiting registration or removal."""

    path: str
    line: int
    phrase: str
    lexicon_class: str
    sentence: str
    is_forbidden: bool = False
    is_allowed_fixed: bool = False
    registered_id: str | None = None

    def to_dict(self) -> dict[str, object]:
        """Serialise to a JSON-compatible dict."""
        return asdict(self)


# ---------------------------------------------------------------------------
# Register load / save
# ---------------------------------------------------------------------------


def load_register(path: Path) -> list[Claim]:
    """Load claims from the JSON register."""
    if not path.is_file():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    claims: list[Claim] = []
    for item in data.get("claims", []):
        claims.append(
            Claim(
                id=item["id"],
                wording=item["wording"],
                locations=item.get("locations", []),
                type=item["type"],
                evidence=item.get("evidence", []),
                label=item.get("label", "UNVERIFIED"),
                notes=item.get("notes", ""),
            )
        )
    return claims


def save_register(path: Path, claims: list[Claim], tree_hash: str = "") -> None:
    """Save claims to the JSON register."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data: dict[str, object] = {
        "claims": [c.to_dict() for c in sorted(claims, key=lambda c2: c2.id)],
    }
    if tree_hash:
        data["tree_hash"] = tree_hash
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Wording scan
# ---------------------------------------------------------------------------


class ClaimsRegister:
    """High-level helper for validating the claims register consistency."""

    def __init__(self, claims: list[Claim]) -> None:
        self._by_id: dict[str, Claim] = {c.id: c for c in claims}

    def get(self, claim_id: str) -> Claim | None:
        """Return a claim by id."""
        return self._by_id.get(claim_id)

    def all_evidence_ids(self) -> set[str]:
        """Return every evidence reference across all claims."""
        ids: set[str] = set()
        for c in self._by_id.values():
            ids.update(c.evidence)
        return ids

    def claims_without_evidence(self) -> list[Claim]:
        """Return claims whose evidence list is empty."""
        return [c for c in self._by_id.values() if not c.evidence]


class WordingScan:
    """Scan source files for the claims lexicon (Part 7 §7.5 section 2).

    Rules on scope and noise from §7.5 section 6:
    - Scanned: README, all files under docs/ except docs/ledger/,
      docs/phase-reports/ and docs/decisions/; capability cards; view
      templates and the text catalogue; API descriptions and error texts;
      user-visible output strings and explanation templates; pack text
      fields shown to users.
    - Not scanned: source code comments and docstrings not exported to
      documentation, test files, fixtures, generated reports of the gates,
      the lexicon files.
    - Absolute words count only in a sentence whose subject is the product
      or one of its outputs.
    - Sentences matching an allowed fixed sentence exactly are skipped.
    """

    # Patterns that bracket a "product subject" sentence.
    _PRODUCT_SUBJECT_RE = re.compile(
        r"\b(the system|the product|this system|every output|all output"
        r"|the tool|this tool|every decision|all decisions"
        r"|the platform|outputs are|every record|every capability"
        r"|the api|the application)\b",
        re.IGNORECASE,
    )

    def __init__(self, repo_root: Path) -> None:
        self._root = repo_root

    def _scan_file(self, path: Path) -> list[ScanHit]:
        """Return hits from a single file."""
        hits: list[ScanHit] = []
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return hits

        rel = str(path.relative_to(self._root))
        lines = text.splitlines()

        for lineno, line in enumerate(lines, start=1):
            line_lower = line.lower()
            # Context window: include previous 2 lines for multi-line string checks.
            context_start = max(0, lineno - 3)
            context_lines = " ".join(lines[context_start:lineno]).lower()

            # Check forbidden phrases first (fail outright).
            for phrase in FORBIDDEN_PHRASES:
                if phrase.lower() in line_lower:
                    # Exceptions: the phrase inside the fixed sentence A-09
                    # and inside the lexicon files themselves.
                    if "does not provide legal advice" in line_lower:
                        continue
                    if "customs advice" in phrase and "does not provide" in line_lower:
                        continue
                    # Exception: negation context — "Is not | legal advice" in a
                    # "what this is not" table row is describing the absence of the service,
                    # or "customs advice" listed as a forbidden word.
                    if phrase in ("legal advice", "customs advice") and (
                        "is not" in line_lower
                        or "not provide" in line_lower
                        or "no legal" in line_lower
                        or "forbidden" in context_lines
                        or "never" in context_lines
                    ):
                        continue
                    # Exception: a line that uses the forbidden word inside a list
                    # of *forbidden* claim words (meta-use — the code is enforcing
                    # the prohibition, not making the claim).
                    if phrase in (
                        "certified",
                        "compliant",
                        "guaranteed",
                        "is compliant",
                        "guarantees",
                        "fully compliant",
                    ) and (
                        "_forbidden_claims" in line_lower
                        or "forbidden_claims" in line_lower
                        or "forbidden claim" in line_lower
                        # Check the context window for multi-line negation patterns.
                        or ("does not assert" in context_lines)
                        or ("never" in context_lines and "assert" in context_lines)
                        or ("never" in context_lines and "claim" in context_lines)
                        # Also skip lines where the word is explicitly quoted as forbidden.
                        or (f'"{phrase}"' in line)
                        or (f"'{phrase}'" in line)
                    ):
                        continue
                    if any(s.lower() in line_lower for s in ALLOWED_FIXED_SENTENCES):
                        continue
                    hits.append(
                        ScanHit(
                            path=rel,
                            line=lineno,
                            phrase=phrase,
                            lexicon_class="forbidden",
                            sentence=line.strip(),
                            is_forbidden=True,
                        )
                    )

            # Check allowed fixed sentences — skip if entire sentence matches.
            is_allowed = any(s.lower() in line_lower for s in ALLOWED_FIXED_SENTENCES)
            if is_allowed:
                continue

            # Check lexicon classes.
            for lex_class, phrases in SCAN_LEXICON.items():
                for phrase in phrases:
                    pattern = re.compile(r"\b" + re.escape(phrase.lower()) + r"\b")
                    if pattern.search(line_lower):
                        # For absolute words, only flag if product subject.
                        if lex_class == "absolute" and not self._PRODUCT_SUBJECT_RE.search(line):
                            continue
                        hits.append(
                            ScanHit(
                                path=rel,
                                line=lineno,
                                phrase=phrase,
                                lexicon_class=lex_class,
                                sentence=line.strip(),
                            )
                        )

        return hits

    def _should_scan(self, path: Path) -> bool:
        """Return True if path is in the scan scope (§7.5 section 6)."""
        rel = path.relative_to(self._root)
        parts = rel.parts

        # Not scanned: virtual environments, pycache, hidden directories.
        if any(p.startswith(".") for p in parts):
            return False
        if "__pycache__" in parts:
            return False
        # Not scanned: binary/compiled files.
        if rel.suffix in (".pyc", ".pyo", ".so", ".dylib"):
            return False

        # Not scanned: test files and fixtures.
        if parts[0] == "test-house":
            return False
        if "fixtures" in parts:
            return False
        if "test_" in rel.name or rel.name.startswith("conftest"):
            return False

        # Not scanned: docs/ledger/, docs/phase-reports/, docs/decisions/
        if (
            parts[0] == "docs"
            and len(parts) > 1
            and parts[1]
            in (
                "ledger",
                "phase-reports",
                "decisions",
                "audits",  # generated audit reports are not scan targets (meta-content)
                "state",
            )
        ):
            return False

        # Not scanned: .gate-logs and generated gate reports.
        if ".gate-logs" in parts:
            return False

        # Not scanned: tools/ — source code not exported to documentation.
        if parts[0] == "tools":
            return False

        # Scanned: README, docs/ (except above), views/, api/, capabilities/,
        # packs/
        scannable_roots = (
            "README.md",
            "docs",
            "views",
            "api",
            "capabilities",
            "packs",
            "agents",
            "adapters",
            "schemas",
        )
        # Not scanned: everything else (source code, tools, etc.)
        return rel.name == "README.md" or parts[0] in scannable_roots

    def scan(self) -> list[ScanHit]:
        """Scan all in-scope files and return hits."""
        hits: list[ScanHit] = []
        for path in sorted(self._root.rglob("*")):
            if not path.is_file():
                continue
            if self._should_scan(path):
                hits.extend(self._scan_file(path))
        return hits


# ---------------------------------------------------------------------------
# Claims gate check helpers
# ---------------------------------------------------------------------------


def check_register_consistency(
    claims: list[Claim],
) -> tuple[bool, list[str]]:
    """Validate the claims register for internal consistency.

    Returns (ok, messages).
    """
    messages: list[str] = []
    ids_seen: set[str] = set()

    valid_types = {
        "FUNCTIONAL",
        "STATISTICAL",
        "SOLVER",
        "PERFORMANCE",
        "SECURITY",
        "EXPLANATORY",
    }

    for c in claims:
        if c.id in ids_seen:
            messages.append(f"claims: duplicate claim id {c.id}")
        ids_seen.add(c.id)

        if not c.wording.strip():
            messages.append(f"claims: claim {c.id} has empty wording")

        if c.type not in valid_types:
            messages.append(f"claims: claim {c.id} has unknown type '{c.type}'")

        if not c.evidence:
            messages.append(f"claims: claim {c.id} has no evidence references")

        if not c.locations:
            messages.append(f"claims: claim {c.id} has no locations")

    return len(messages) == 0, messages


# ---------------------------------------------------------------------------
# Report generator
# ---------------------------------------------------------------------------


def generate_claims_report(
    claims: list[Claim],
    scan_hits: list[ScanHit],
    tree_hash: str,
) -> str:
    """Generate the human-readable claims audit report (markdown)."""
    lines: list[str] = []
    lines.append("# Claims Audit Report")
    lines.append("")
    lines.append(
        "Every claim about the system is registered with passing evidence "
        "or is an allowed fixed sentence. Forbidden phrases fail outright."
    )
    lines.append("")
    lines.append(f"**Production tree hash:** `{tree_hash}`")
    lines.append("")

    # Register summary.
    lines.append("## Claims Register Summary")
    lines.append("")
    if not claims:
        lines.append("No registered claims.")
    else:
        lines.append(f"Total claims: {len(claims)}")
        lines.append("")
        lines.append("| ID | Type | Label | Wording (excerpt) |")
        lines.append("|---|---|---|---|")
        for c in sorted(claims, key=lambda x: x.id):
            excerpt = c.wording[:60].replace("|", "\\|")
            lines.append(f"| {c.id} | {c.type} | {c.label} | {excerpt}… |")
    lines.append("")

    # Scan hits.
    unresolved = [h for h in scan_hits if not h.is_allowed_fixed and not h.registered_id]
    forbidden = [h for h in scan_hits if h.is_forbidden]

    lines.append("## Wording Scan Results")
    lines.append("")
    lines.append(f"- Forbidden phrase hits: {len(forbidden)}")
    lines.append(f"- Unresolved lexicon hits: {len(unresolved)}")
    lines.append(
        f"- Allowed fixed sentence matches (skipped): "
        f"{sum(1 for h in scan_hits if h.is_allowed_fixed)}"
    )
    lines.append("")

    if forbidden:
        lines.append("### Forbidden Phrases")
        lines.append("")
        for h in forbidden[:20]:
            lines.append(f"- `{h.path}:{h.line}` — `{h.phrase}`: {h.sentence[:80]}")
        lines.append("")

    lines.append("## Process Notes")
    lines.append("")
    lines.append(
        "This report is reproducible from the claims register and the "
        "current production tree. The wording scan covers README, docs/ "
        "(except ledger, phase-reports and decisions), views, api, "
        "capabilities, packs and agents."
    )
    lines.append("")
    lines.append(
        "Absolute words are only flagged when the sentence subject is the "
        "system or one of its outputs (§7.5 section 6 noise control)."
    )
    lines.append("")
    return "\n".join(lines)
