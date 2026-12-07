"""Final audit pass on the release candidate (P32-T04).

* Binding: the production tree hash of the candidate equals the stamp of the
  P29 security audit (register and report) and of the P30 architecture
  conformance report; any difference means the candidate differs from the
  audited code.
* Comparison: the P29 and P30 audit tools are rerun on the candidate; their
  reports are regenerated and must equal the committed reports, so no finding
  is new and none is reopened.
* Freshness: the age of every Source Registry entry is computed against the
  release month named in the run parameters; an entry past its
  ``max_age_months`` is listed. Its content is kept, but for ALLOW it counts as
  a weaker label (SECONDARY), so the ALLOW evaluation of the kernel abstains.

Usage: ``python -m tools.release.audit_pass``; writes
``docs/release/audit-pass.json`` and exits 1 on any binding, comparison or
freshness-input failure. Stale data alone does not fail the run: it is listed
for the release record.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

from kernel.decision import EligibilityResult, FactEntry, evaluate_allow
from kernel.types.label import weakest_of
from tools.audit import compute_tree_hash, generate_report, load_register
from tools.audit.architecture import (
    ALL_ITEMS,
    check_items,
    generate_conformance_report,
    load_conformance_results,
)
from tools.release import release_month

__all__ = [
    "OUTPUT",
    "REGISTER",
    "STALE_LABEL",
    "STAMPED_FILES",
    "allow_with_freshness",
    "audit_pass",
    "binding_errors",
    "comparison_errors",
    "effective_label",
    "main",
    "months_between",
    "stale_sources",
    "stamps",
]

OUTPUT = Path("docs") / "release" / "audit-pass.json"
REGISTER = Path("docs") / "audits" / "security-audit-register.json"
SECURITY_REPORT = Path("docs") / "audits" / "security-audit.md"
CONFORMANCE_REPORT = Path("docs") / "audits" / "architecture-conformance.md"
CONFORMANCE_RESULTS = Path("docs") / "audits" / "architecture-conformance-results.json"
SOURCES = Path("data") / "registry" / "sources.yaml"
STAMPED_FILES = (REGISTER, SECURITY_REPORT, CONFORMANCE_REPORT)
STALE_LABEL = "SECONDARY"
_STAMP_RE = re.compile(r"\*\*Production tree hash:\*\* `([0-9a-f]{64})`")
_MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)


def stamps(root: Path) -> dict[str, str | None]:
    """Return the tree-hash stamp of each stamped audit file (None if absent)."""
    found: dict[str, str | None] = {}
    for rel in STAMPED_FILES:
        path = root / rel
        value: str | None = None
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            if rel.suffix == ".json":
                raw = json.loads(text).get("tree_hash")
                value = raw if isinstance(raw, str) else None
            else:
                match = _STAMP_RE.search(text)
                value = match.group(1) if match else None
        found[str(rel)] = value
    return found


def binding_errors(root: Path) -> list[str]:
    """Return one line per audit stamp that differs from the candidate tree hash."""
    current = compute_tree_hash(root)
    return [
        f"binding: {rel} stamp {stamp} differs from candidate {current}"
        for rel, stamp in stamps(root).items()
        if stamp != current
    ]


def comparison_errors(root: Path) -> list[str]:
    """Rerun the P29 and P30 audit tools and compare with the committed reports."""
    tree_hash = compute_tree_hash(root)
    errors: list[str] = []
    findings = load_register(root / REGISTER)
    regenerated = generate_report(findings, tree_hash, REGISTER)
    if regenerated != (root / SECURITY_REPORT).read_text(encoding="utf-8"):
        errors.append(f"comparison: {SECURITY_REPORT} differs from the rerun of the audit tool")
    for finding in findings:
        if finding.status == "OPEN":
            errors.append(f"comparison: finding {finding.id} is OPEN")
    results = load_conformance_results(root / CONFORMANCE_RESULTS)
    ok, messages = check_items(results)
    if not ok:
        errors.extend(f"comparison: {m}" for m in messages)
    report = generate_conformance_report(ALL_ITEMS, results, tree_hash)
    if report != (root / CONFORMANCE_REPORT).read_text(encoding="utf-8"):
        errors.append(f"comparison: {CONFORMANCE_REPORT} differs from the rerun of the audit tool")
    return errors


def _month_index(value: str) -> int:
    """Return a month count for ``YYYY-MM`` or ``Month YYYY``."""
    match = re.fullmatch(r"(\d{4})-(\d{2})", value)
    if match:
        year, month = int(match.group(1)), int(match.group(2))
    else:
        name, _, year_text = value.partition(" ")
        if name not in _MONTHS or not year_text.isdigit():
            raise ValueError(f"not a month: {value!r}")
        year, month = int(year_text), _MONTHS.index(name) + 1
    if not 1 <= month <= 12:
        raise ValueError(f"not a month: {value!r}")
    return year * 12 + month - 1


def months_between(earlier: str, later: str) -> int:
    """Return the number of whole months from *earlier* to *later*."""
    return _month_index(later) - _month_index(earlier)


def stale_sources(sources: list[dict[str, object]], month: str) -> list[dict[str, object]]:
    """Return every source whose age at *month* exceeds its ``max_age_months``."""
    stale: list[dict[str, object]] = []
    for source in sources:
        retrieved = str(source.get("retrieved_month", ""))
        limit = source.get("max_age_months")
        if not isinstance(limit, int):
            raise ValueError(f"{source.get('source_id')}: max_age_months missing")
        age = months_between(retrieved, month)
        if age > limit:
            stale.append(
                {
                    "source_id": source.get("source_id"),
                    "label": source.get("label"),
                    "retrieved_month": retrieved,
                    "max_age_months": limit,
                    "age_months": age,
                }
            )
    return stale


def effective_label(label: str, stale: bool) -> str:
    """Return the label a datum counts as for ALLOW: stale data is SECONDARY at best."""
    return weakest_of(label, STALE_LABEL) if stale else label


def allow_with_freshness(
    key: str, label: str, retrieved_month: str, max_age_months: int, month: str
) -> EligibilityResult:
    """Evaluate ALLOW for one verified datum, with its freshness at *month* applied."""
    stale = months_between(retrieved_month, month) > max_age_months
    fact = FactEntry(key=key, value="v", status="VERIFIED", label=effective_label(label, stale))
    return evaluate_allow([fact], [key], [], "SYNTHETIC", None)


def _load_sources(root: Path) -> list[dict[str, object]]:
    data = yaml.safe_load((root / SOURCES).read_text(encoding="utf-8"))
    sources = data.get("sources") if isinstance(data, dict) else None
    if not isinstance(sources, list):
        raise ValueError(f"{SOURCES} has no source list")
    return [s for s in sources if isinstance(s, dict)]


def audit_pass(root: Path) -> dict[str, object]:
    """Run binding, comparison and freshness and return the result record."""
    month = release_month(root)
    sources = _load_sources(root)
    findings = load_register(root / REGISTER)
    binding = binding_errors(root)
    comparison = comparison_errors(root)
    return {
        "release_month": month,
        "tree_hash": compute_tree_hash(root),
        "stamps": stamps(root),
        "binding_ok": not binding,
        "binding_errors": binding,
        "comparison_ok": not comparison,
        "comparison_errors": comparison,
        "security_findings": len(findings),
        "conformance_items": len(load_conformance_results(root / CONFORMANCE_RESULTS)),
        "sources_checked": len(sources),
        "stale_data": stale_sources(sources, month),
    }


def main() -> int:
    """Write the audit pass record; exit 1 on a binding or comparison failure."""
    root = Path.cwd()
    try:
        record = audit_pass(root)
    except (OSError, ValueError) as exc:
        print(f"audit-pass: {exc}", file=sys.stderr)
        return 1
    target = root / OUTPUT
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    errors: list[str] = []
    for key in ("binding_errors", "comparison_errors"):
        value = record[key]
        if isinstance(value, list):
            errors.extend(str(item) for item in value)
    for error in errors:
        print(f"audit-pass: {error}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
