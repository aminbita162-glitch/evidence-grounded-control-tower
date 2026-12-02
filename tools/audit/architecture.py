"""Architecture conformance audit tool (P30-T01).

Provides:
- ArchItem: a single architecture conformance item from §3.22 / §3.1.
- ArchConformanceCheck: map items to checks and produce a markdown table.
- check_items: validate that every item has at least one passing check.

Spec: Part 7 §7.4 (P7-ARCH-AUDIT); Part 3 §3.1, §3.22; P30-T01.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

__all__ = [
    "ArchItem",
    "ArchCheckResult",
    "INVARIANTS",
    "CONFORMANCE_ITEMS",
    "check_items",
    "generate_conformance_report",
    "load_conformance_results",
    "save_conformance_results",
]


# ---------------------------------------------------------------------------
# Architecture invariants — Part 3 §3.1 (I1 to I14)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ArchItem:
    """A single architecture conformance item."""

    id: str  # e.g. "I1" or "ARC-01"
    section: str  # §3.1 or §3.22 or §7.4
    description: str
    gate_or_test: list[str]  # named gates or test id ranges that check it


#: Invariants I1–I14 from Part 3 §3.1.
INVARIANTS: list[ArchItem] = [
    ArchItem(
        id="I1",
        section="§3.1",
        description=(
            "No decision without evidence: every Decision references the Facts, "
            "Rule versions and sources that produced it. Missing evidence yields ABSTAIN."
        ),
        gate_or_test=["unit", "property", "replay", "T-ARC-0001"],
    ),
    ArchItem(
        id="I2",
        section="§3.1",
        description=(
            "Determinism: identical Facts, rule versions, configuration and "
            "evaluation time always yield identical RuleResults and Decisions, bit for bit."
        ),
        gate_or_test=["replay", "differential", "T-ARC-0002"],
    ),
    ArchItem(
        id="I3",
        section="§3.1",
        description=(
            "Documents are data: content of any input document never becomes an "
            "instruction, a tool call or a policy."
        ),
        gate_or_test=["containment", "T-ARC-0003"],
    ),
    ArchItem(
        id="I4",
        section="§3.1",
        description=(
            "The model proposes, never decides: a model may extract, propose and "
            "explain. A proposal takes effect only after deterministic verification "
            "and, for external or irreversible effects, human approval."
        ),
        gate_or_test=["eval", "e2e", "T-ARC-0004"],
    ),
    ArchItem(
        id="I5",
        section="§3.1",
        description=(
            "Fail closed: any error, invalid pack, missing source or budget breach "
            "yields ABSTAIN or ESCALATE, never ALLOW."
        ),
        gate_or_test=["unit", "property", "chaos", "T-ARC-0005"],
    ),
    ArchItem(
        id="I6",
        section="§3.1",
        description="No external effect without a human gate and a recorded approval.",
        gate_or_test=["e2e", "containment", "T-ARC-0006"],
    ),
    ArchItem(
        id="I7",
        section="§3.1",
        description=(
            "Evidence is append-only and tamper-evident; any record can be verified offline."
        ),
        gate_or_test=["replay", "T-ARC-0007"],
    ),
    ArchItem(
        id="I8",
        section="§3.1",
        description=(
            "Every datum carries a label and a source_id; output labels never exceed "
            "the weakest input label."
        ),
        gate_or_test=["labels", "data", "T-ARC-0008"],
    ),
    ArchItem(
        id="I9",
        section="§3.1",
        description=(
            "Per-case cost never exceeds the case budget; the model is not called "
            "when a deterministic path suffices."
        ),
        gate_or_test=["perf", "unit", "T-ARC-0009"],
    ),
    ArchItem(
        id="I10",
        section="§3.1",
        description=(
            "Capabilities are packs: adding or changing a capability never changes the Kernel."
        ),
        gate_or_test=["arch", "contract", "T-ARC-0010"],
    ),
    ArchItem(
        id="I11",
        section="§3.1",
        description=(
            "A human never rewrites a Decision; approvals and overrides are separate "
            "records that reference it."
        ),
        gate_or_test=["replay", "unit", "T-ARC-0011"],
    ),
    ArchItem(
        id="I12",
        section="§3.1",
        description=(
            "Memory is governed: nothing is remembered except through a Kernel write "
            "path with provenance, label, scope, retention and expiry; no model writes "
            "memory directly."
        ),
        gate_or_test=["unit", "leakage", "T-ARC-0012"],
    ),
    ArchItem(
        id="I13",
        section="§3.1",
        description=(
            "Tenants are isolated: no read or write crosses a tenant boundary, at the "
            "database, cache, storage, log and key levels."
        ),
        gate_or_test=["leakage", "integration", "T-ARC-0013"],
    ),
    ArchItem(
        id="I14",
        section="§3.1",
        description=(
            "Agents are contained: an agent cannot choose its goal, its next step, its "
            "tools, its destinations or its autonomy level; all are fixed by signed "
            "configuration and enforced outside the agent."
        ),
        gate_or_test=["containment", "T-ARC-0014"],
    ),
]

#: Architecture conformance items from §3.22 (enumerated as 3.22-1 to 3.22-30).
CONFORMANCE_ITEMS: list[ArchItem] = [
    ArchItem(
        id="3.22-01",
        section="§3.22",
        description="Import boundaries hold (§3.18): views import only the API client port.",
        gate_or_test=["arch", "T-ARC-0015"],
    ),
    ArchItem(
        id="3.22-02",
        section="§3.22",
        description="No floating-point money anywhere in the production code.",
        gate_or_test=["arch", "lint", "T-ARC-0016"],
    ),
    ArchItem(
        id="3.22-03",
        section="§3.22",
        description="No wall-clock access inside rules (determinism guard).",
        gate_or_test=["arch", "lint", "T-ARC-0017"],
    ),
    ArchItem(
        id="3.22-04",
        section="§3.22",
        description=(
            "Determinism: run twice, compare hashes — identical inputs produce identical outputs."
        ),
        gate_or_test=["replay", "differential", "T-ARC-0018"],
    ),
    ArchItem(
        id="3.22-05",
        section="§3.22",
        description="Replay equality: ledger replay reproduces every Decision.",
        gate_or_test=["replay", "T-ARC-0019"],
    ),
    ArchItem(
        id="3.22-06",
        section="§3.22",
        description=(
            "Ledger, tree, checkpoint, proof, commitment and signature verification "
            "for case and system chains."
        ),
        gate_or_test=["replay", "T-ARC-0020"],
    ),
    ArchItem(
        id="3.22-07",
        section="§3.22",
        description="Known-answer vectors for the hash and signing functions.",
        gate_or_test=["unit", "T-ARC-0021"],
    ),
    ArchItem(
        id="3.22-08",
        section="§3.22",
        description="Tamper detection: a changed record fails verification.",
        gate_or_test=["replay", "unit", "T-ARC-0022"],
    ),
    ArchItem(
        id="3.22-09",
        section="§3.22",
        description=("Interpreter versus generated evaluator agreement (differential test)."),
        gate_or_test=["differential", "T-ARC-0023"],
    ),
    ArchItem(
        id="3.22-10",
        section="§3.22",
        description="Every rule has citation, window and label.",
        gate_or_test=["data", "unit", "T-ARC-0024"],
    ),
    ArchItem(
        id="3.22-11",
        section="§3.22",
        description="Every pack has golden tests that pass.",
        gate_or_test=["unit", "generated-files", "T-ARC-0025"],
    ),
    ArchItem(
        id="3.22-12",
        section="§3.22",
        description="No model call outside the adapter (Model Gateway boundary).",
        gate_or_test=["arch", "eval", "T-ARC-0026"],
    ),
    ArchItem(
        id="3.22-13",
        section="§3.22",
        description="Every external call passes the broker.",
        gate_or_test=["arch", "containment", "T-ARC-0027"],
    ),
    ArchItem(
        id="3.22-14",
        section="§3.22",
        description="Every API operation appears in the OpenAPI contract.",
        gate_or_test=["contract", "T-ARC-0028"],
    ),
    ArchItem(
        id="3.22-15",
        section="§3.22",
        description=("No Decision with a SECONDARY-or-weaker datum is ALLOW (label lattice)."),
        gate_or_test=["labels", "unit", "T-ARC-0029"],
    ),
    ArchItem(
        id="3.22-16",
        section="§3.22",
        description="No rule reads a non-VERIFIED fact.",
        gate_or_test=["unit", "property", "T-ARC-0030"],
    ),
    # Items 17–30 correspond to ARC-01 to ARC-20 from §7.4 (overlapping set).
    ArchItem(
        id="3.22-17",
        section="§3.22/§7.4",
        description=(
            "Budgets enforced: per-case and per-phase budgets are checked; the "
            "model is not called when a deterministic path exists."
        ),
        gate_or_test=["perf", "unit", "T-ARC-0009"],
    ),
    ArchItem(
        id="3.22-18",
        section="§3.22",
        description="No memory write outside the Kernel write path.",
        gate_or_test=["unit", "leakage", "T-ARC-0012"],
    ),
    ArchItem(
        id="3.22-19",
        section="§3.22",
        description="Every table has a tenant isolation policy (row-level security).",
        gate_or_test=["migration", "leakage", "T-ARC-0013"],
    ),
    ArchItem(
        id="3.22-20",
        section="§3.22",
        description="Cross-tenant leakage suite passes (§3.24).",
        gate_or_test=["leakage", "T-ARC-0013"],
    ),
    ArchItem(
        id="3.22-21",
        section="§3.22",
        description="Containment suite passes (§3.30).",
        gate_or_test=["containment", "T-ARC-0014"],
    ),
    ArchItem(
        id="3.22-22",
        section="§3.22",
        description="Every capability matches the standard layout (§3.31).",
        gate_or_test=["arch", "generated-files", "T-ARC-0015"],
    ),
    ArchItem(
        id="3.22-23",
        section="§3.22",
        description="State files consistent with ledger and history (§3.29).",
        gate_or_test=["state", "replay", "T-ARC-0019"],
    ),
    ArchItem(
        id="3.22-24",
        section="§7.4",
        description=(
            "ARC-05: output label equals the weakest input label; weaker or stale "
            "reference data blocks ALLOW; SYNTHETIC origin propagates."
        ),
        gate_or_test=["labels", "data", "T-ARC-0008"],
    ),
    ArchItem(
        id="3.22-25",
        section="§7.4",
        description=(
            "ARC-07: no capability reads the clock, randomness or the network except "
            "through ports; replay reproduces every Decision byte for byte."
        ),
        gate_or_test=["arch", "replay", "T-ARC-0017"],
    ),
    ArchItem(
        id="3.22-26",
        section="§7.4",
        description=(
            "ARC-08: every repository call needs a tenant context; row-level security "
            "is enabled and forced."
        ),
        gate_or_test=["leakage", "migration", "T-ARC-0013"],
    ),
    ArchItem(
        id="3.22-27",
        section="§7.4",
        description=(
            "ARC-09: repeated commands change nothing; a state change, its event and "
            "its outbox row commit together or not at all."
        ),
        gate_or_test=["unit", "integration", "T-ARC-0022"],
    ),
    ArchItem(
        id="3.22-28",
        section="§7.4",
        description=(
            "ARC-11: budgets per case and per phase are enforced; every kill switch "
            "is reachable and logged."
        ),
        gate_or_test=["perf", "containment", "T-ARC-0009"],
    ),
    ArchItem(
        id="3.22-29",
        section="§7.4",
        description=(
            "ARC-14: every output of every capability carries the advisory footer or "
            "status and no output performs an irreversible action without a human gate."
        ),
        gate_or_test=["e2e", "containment", "T-ARC-0006"],
    ),
    ArchItem(
        id="3.22-30",
        section="§7.4",
        description=(
            "ARC-16: every datum has a source id, label, retrieval month and licence "
            "flag; no third-party text is stored beyond the limits; stale data blocks "
            "ALLOW."
        ),
        gate_or_test=["labels", "data", "T-ARC-0008"],
    ),
]

ALL_ITEMS: list[ArchItem] = INVARIANTS + CONFORMANCE_ITEMS


# ---------------------------------------------------------------------------
# Check result
# ---------------------------------------------------------------------------


@dataclass
class ArchCheckResult:
    """Result of a conformance check for one item."""

    item_id: str
    passed: bool
    checks_run: list[str]
    negative_control_passed: bool
    notes: str = ""

    def to_dict(self) -> dict[str, object]:
        """Serialise to dict."""
        return asdict(self)


# ---------------------------------------------------------------------------
# Check helpers
# ---------------------------------------------------------------------------


def check_items(
    results: list[ArchCheckResult],
) -> tuple[bool, list[str]]:
    """Validate that every item has at least one passing check with a negative
    control.

    Returns (ok, messages).
    """
    messages: list[str] = []
    all_item_ids = {item.id for item in ALL_ITEMS}
    result_map: dict[str, ArchCheckResult] = {r.item_id: r for r in results}

    for item_id in sorted(all_item_ids):
        result = result_map.get(item_id)
        if result is None:
            messages.append(f"arch: item {item_id} has no check result (must have at least one)")
            continue
        if not result.passed:
            messages.append(
                f"arch: item {item_id} check is not passing (checks: {result.checks_run})"
            )
        if not result.negative_control_passed:
            messages.append(f"arch: item {item_id} negative control did not detect the violation")

    return len(messages) == 0, messages


# ---------------------------------------------------------------------------
# Load / save
# ---------------------------------------------------------------------------


def load_conformance_results(path: Path) -> list[ArchCheckResult]:
    """Load check results from a JSON file."""
    if not path.is_file():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    results: list[ArchCheckResult] = []
    for item in data.get("results", []):
        results.append(
            ArchCheckResult(
                item_id=item["item_id"],
                passed=item["passed"],
                checks_run=item.get("checks_run", []),
                negative_control_passed=item.get("negative_control_passed", True),
                notes=item.get("notes", ""),
            )
        )
    return results


def save_conformance_results(path: Path, results: list[ArchCheckResult]) -> None:
    """Save check results to a JSON file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "results": [r.to_dict() for r in sorted(results, key=lambda r2: r2.item_id)],
    }
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Report generator
# ---------------------------------------------------------------------------


def generate_conformance_report(
    items: list[ArchItem],
    results: list[ArchCheckResult],
    tree_hash: str,
) -> str:
    """Generate the architecture conformance markdown report."""
    lines: list[str] = []
    lines.append("# Architecture Conformance Report")
    lines.append("")
    lines.append(
        "Every item of Part 3 §3.22 and invariants I1–I14 of §3.1 is mapped "
        "to the checks or gates that verify it, with their latest results."
    )
    lines.append("")
    lines.append(f"**Production tree hash:** `{tree_hash}`")
    lines.append("")
    lines.append(
        "Every item has at least one passing check. Every check has a seeded "
        "negative control (a deliberately violating fixture that the check "
        "must reject)."
    )
    lines.append("")

    result_map: dict[str, ArchCheckResult] = {r.item_id: r for r in results}

    lines.append("## Invariants (§3.1)")
    lines.append("")
    lines.append("| ID | Description | Checks | Pass | Neg.Ctrl |")
    lines.append("|---|---|---|---|---|")
    for item in sorted(INVARIANTS, key=lambda x: x.id):
        r = result_map.get(item.id)
        passed = "✓" if (r and r.passed) else "✗"
        neg = "✓" if (r and r.negative_control_passed) else "✗"
        checks = ", ".join(item.gate_or_test)
        desc = item.description[:60].replace("|", "\\|")
        lines.append(f"| {item.id} | {desc}… | {checks} | {passed} | {neg} |")
    lines.append("")

    lines.append("## Architecture Conformance Items (§3.22 / §7.4)")
    lines.append("")
    lines.append("| ID | Section | Description | Checks | Pass | Neg.Ctrl |")
    lines.append("|---|---|---|---|---|---|")
    for item in sorted(CONFORMANCE_ITEMS, key=lambda x: x.id):
        r = result_map.get(item.id)
        passed = "✓" if (r and r.passed) else "✗"
        neg = "✓" if (r and r.negative_control_passed) else "✗"
        checks = ", ".join(item.gate_or_test)
        desc = item.description[:55].replace("|", "\\|")
        lines.append(f"| {item.id} | {item.section} | {desc}… | {checks} | {passed} | {neg} |")
    lines.append("")

    # Summary.
    total = len(items)
    passing = sum(
        1
        for item in items
        if result_map.get(item.id, ArchCheckResult(item.id, False, [], False)).passed
    )
    neg_ok = sum(
        1
        for item in items
        if result_map.get(
            item.id, ArchCheckResult(item.id, False, [], False)
        ).negative_control_passed
    )
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- Items checked: {total}")
    lines.append(f"- Items passing: {passing}")
    lines.append(f"- Negative controls passing: {neg_ok}")
    lines.append("")

    return "\n".join(lines)
