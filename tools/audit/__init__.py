"""Security audit harness (P29-T01).

Provides the finding register, report generator, and production tree-hash
binder used by the ``audit`` gate.

Spec: Part 7 §7.3; P29-T01.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path

__all__ = [
    "Finding",
    "FindingStatus",
    "Severity",
    "compute_tree_hash",
    "load_register",
    "save_register",
    "generate_report",
    "AUDITOR_POSTURE",
    "severity_rank",
]

AUDITOR_POSTURE: str = (
    "Assume defects exist; verify; never infer. Every finding has evidence and a status."
)

# --------------------------------------------------------------------------- #
# Severity and status enums
# --------------------------------------------------------------------------- #

Severity = str  # "CRITICAL" | "HIGH" | "MEDIUM" | "LOW" | "INFO"
FindingStatus = str  # "OPEN" | "FIXED" | "ACCEPTED"

_SEVERITY_ORDER: dict[str, int] = {
    "CRITICAL": 4,
    "HIGH": 3,
    "MEDIUM": 2,
    "LOW": 1,
    "INFO": 0,
}


def severity_rank(s: str) -> int:
    """Return numeric rank for a severity label (0=INFO … 4=CRITICAL)."""
    return _SEVERITY_ORDER.get(s.upper(), -1)


# --------------------------------------------------------------------------- #
# Production directories for tree-hash binding
# --------------------------------------------------------------------------- #

PRODUCTION_DIRS: tuple[str, ...] = (
    "kernel/",
    "capabilities/",
    "api/",
    "views/",
    "adapters/",
    "broker/",
    "agents/",
    "policies/",
    "packs/",
    "schemas/",
    "deploy/",
)

PRODUCTION_FILES: tuple[str, ...] = (
    "Dockerfile",
    "uv.lock",
)


# --------------------------------------------------------------------------- #
# Finding dataclass
# --------------------------------------------------------------------------- #


@dataclass
class Finding:
    """A single audit finding."""

    id: str
    area: str
    severity: Severity
    evidence: str
    status: FindingStatus = "OPEN"
    owner_decision: str | None = None
    fix_commit: str | None = None
    regression_test: str | None = None
    description: str = ""

    def to_dict(self) -> dict[str, object]:
        d: dict[str, object] = asdict(self)
        return d


# --------------------------------------------------------------------------- #
# Register load / save
# --------------------------------------------------------------------------- #


def load_register(path: Path) -> list[Finding]:
    """Load the audit register from a JSON file."""
    if not path.is_file():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    findings: list[Finding] = []
    for item in data.get("findings", []):
        findings.append(
            Finding(
                id=item["id"],
                area=item["area"],
                severity=item["severity"],
                evidence=item["evidence"],
                status=item.get("status", "OPEN"),
                owner_decision=item.get("owner_decision"),
                fix_commit=item.get("fix_commit"),
                regression_test=item.get("regression_test"),
                description=item.get("description", ""),
            )
        )
    return findings


def save_register(path: Path, findings: list[Finding]) -> None:
    """Save the audit register as JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "findings": [f.to_dict() for f in sorted(findings, key=lambda f2: f2.id)],
    }
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- #
# Production tree hash
# --------------------------------------------------------------------------- #


def _uv_lock_normalized(content: bytes) -> bytes:
    """Remove the root package's own version entry from uv.lock before hashing.

    The release version bump of P32 changes the version field, so we strip it
    to keep the tree hash stable across version bumps.
    """
    text = content.decode("utf-8", errors="replace")
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    skip = False
    for line in lines:
        if line.strip().startswith("name = ") and "evidence-grounded-control-tower" in line:
            skip = True
            continue
        if skip and (line.strip() == "]" or line.strip().startswith("version =")):
            skip = False
            continue
        out.append(line)
    return "".join(out).encode("utf-8")


def compute_tree_hash(repo_root: Path) -> str:
    """Compute the SHA-256 over the sorted list of path + content hash of every
    file under the production directories and the production files."""
    entries: list[tuple[str, str]] = []

    for d in PRODUCTION_DIRS:
        dir_path = repo_root / d
        if not dir_path.is_dir():
            continue
        for p in sorted(dir_path.rglob("*")):
            if not p.is_file():
                continue
            if "__pycache__" in p.parts:
                continue
            rel = str(p.relative_to(repo_root))
            content = p.read_bytes()
            if rel == "uv.lock":
                content = _uv_lock_normalized(content)
            entries.append((rel, hashlib.sha256(content).hexdigest()))

    for fname in PRODUCTION_FILES:
        fpath = repo_root / fname
        if fpath.is_file():
            content = fpath.read_bytes()
            if fname == "uv.lock":
                content = _uv_lock_normalized(content)
            entries.append((fname, hashlib.sha256(content).hexdigest()))

    entries.sort(key=lambda e: e[0])
    combined = "\n".join(f"{p} {h}" for p, h in entries)
    return hashlib.sha256(combined.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------- #
# Report generator
# --------------------------------------------------------------------------- #


def generate_report(
    findings: list[Finding],
    tree_hash: str,
    register_path: Path | None = None,
) -> str:
    """Generate the human-readable security audit report (markdown)."""
    lines: list[str] = []
    lines.append("# Security Audit Report")
    lines.append("")
    lines.append(f"**Auditor posture:** {AUDITOR_POSTURE}")
    lines.append("")
    lines.append(f"**Production tree hash:** `{tree_hash}`")
    lines.append("")
    lines.append("## Findings")
    lines.append("")
    if not findings:
        lines.append("No findings.")
        lines.append("")
    else:
        lines.append("| ID | Area | Severity | Status | Evidence | Owner Decision |")
        lines.append("|---|---|---|---|---|---|")
        for f in sorted(findings, key=lambda f2: f2.id):
            od = f.owner_decision or ""
            lines.append(f"| {f.id} | {f.area} | {f.severity} | {f.status} | {f.evidence} | {od} |")
        lines.append("")

    lines.append("## Process references (edition record)")
    lines.append("")
    lines.append(
        "Application security verification requirements and the web top-ten "
        "list of a recognised application-security body; the API security "
        "top-ten list; the top-ten list for applications built on large "
        "language models; the common weakness enumeration top list; a secure "
        "software development framework and a supply-chain levels framework; "
        "a container hardening benchmark; an adversarial-machine-learning "
        "threat knowledge base. They are reading aids for the audit, not "
        "conformance targets, and no output claims conformance with them."
    )
    lines.append("")
    lines.append(
        "Every edition is UNVERIFIED until V-30. This report does not claim "
        "conformance, certification, or conformity with any standard or "
        "regulation."
    )
    lines.append("")

    if register_path:
        lines.append(f"**Register file:** `{register_path}`")
        lines.append("")

    return "\n".join(lines)
