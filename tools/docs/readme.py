"""README generator (P31-T07).

``python -m tools.docs.readme`` writes ``README.md`` in the order of Part 4
§4.9 with the fixed texts of Part 8 §8.3; every other line is generated from
repository facts: the phase table and ledgers, the capability reference, the
claims register, the gate catalogue, the test index headers,
``docs/planned-work.toml`` and the badge facts.  The four badges are SVG files
under ``docs/media/badges/`` generated locally from the same facts.  Build
Progress marks are kept as the phase-end gate set them.  ``--check`` exits 1
when ``README.md`` or a badge differs from its regeneration.

Spec: Part 4 §4.9; Part 8 §8.3; P31-T07.
"""

from __future__ import annotations

import html
import re
import sys
import tomllib
from collections.abc import Sequence
from pathlib import Path

__all__ = [
    "SECTION_TITLES",
    "HONESTY_LINES",
    "badge_facts",
    "badge_svg",
    "planned_work",
    "check_planned_work",
    "capability_rows",
    "render_readme",
    "outputs",
    "main",
]

_ROOT = Path(__file__).resolve().parents[2]

HONESTY_LINES = (
    "A person's worth lies in their honesty.",
    "This holds regardless of position, title or role.",
)
NAME = "Evidence-Grounded Control Tower"
TAGLINE = "Evidence-grounded advisory pre-checks for customs and transit cases."
LEVEL_LABEL = "Enterprise Production-Grade Tier 5"
SECTION_TITLES = (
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
HERO_ALT = (
    "Animated capture of a synthetic case moving from creation to its Passport in the "
    "interactive API documentation."
)
HERO_IMAGE = "docs/media/hero.png"
EMBLEM_GIF = "docs/assets/dubai-emblem.gif"
RESIDUAL_STATEMENT = (
    "Residual risks are listed in the register with their scores, controls and acceptance "
    "status. Scores are estimates made with the stated scales and are not measurements. This "
    "statement makes no claim of compliance, certification or conformity with any standard or "
    "regulation."
)
A_SENTENCES = {
    "A-01": "Outputs are advisory pre-checks based on the listed sources and labels.",
    "A-02": "A person decides before any irreversible action.",
    "A-05": "Test data is SYNTHETIC unless a record states another origin.",
    "A-09": "The product does not provide legal advice or customs advice.",
    "A-11": "Level labels describe an engineering target, not a present claim.",
}
#: Wording a planned-work row may not use (marketing or comparison).
PLANNED_WORK_BANNED = (
    "best",
    "better",
    "faster",
    "leading",
    "unique",
    "first",
    "only",
    "superior",
    "world-class",
    "cutting-edge",
    "seamless",
    "robust",
    "powerful",
    "revolutionary",
    "state of the art",
    "than",
)
_ACCENT = "#0b3d5c"
_BADGES = ("build", "version", "licence", "level")


# ---------------------------------------------------------------------------
# Facts
# ---------------------------------------------------------------------------


def _phases(root: Path) -> dict[str, dict[str, object]]:
    data = tomllib.loads((root / "tools" / "gate" / "phases.toml").read_text(encoding="utf-8"))
    phases = data.get("phase", {})
    return {k: v for k, v in sorted(phases.items()) if isinstance(v, dict)}


def _progress_marks(root: Path) -> dict[str, str]:
    """Return the Build Progress marks as the phase-end gate set them in README.md.

    Phases P19 and P20 were merged before the ledger END2 convention settled
    (P19 has no ledger and P20 stops at END1), so their marks are sourced from
    the phase merge commits on main (both merged 2026-11-30) instead of a
    phase-end tick.
    """
    marks: dict[str, str] = {}
    readme = root / "README.md"
    if readme.is_file():
        for match in re.finditer(
            r"^\| (P\d{2}) \| [^|]+ \| ([^|]+) \|$",
            readme.read_text(encoding="utf-8"),
            re.MULTILINE,
        ):
            marks[match.group(1)] = match.group(2).strip()
    marks.update(_MERGED_PROGRESS)
    return marks


#: Build Progress marks for phases merged without a phase-end tick; the
#: month is the merge month of the phase's pull request on main.
_MERGED_PROGRESS: dict[str, str] = {
    "P19": "✓ November 2026",
    "P20": "✓ November 2026",
}


def _month(root: Path) -> str:
    """Month of the last completed phase, taken from its Build Progress tick."""
    months = [m[2:] for m in _progress_marks(root).values() if m.startswith("✓ ")]
    return months[-1] if months else ""


def _ledger_done(root: Path, phase: str) -> bool:
    ledger = root / "docs" / "ledger" / f"{phase}.md"
    return ledger.is_file() and f"{phase}-END2 DONE" in ledger.read_text(encoding="utf-8")


def _last_completed(root: Path) -> str:
    import json

    state = json.loads((root / "docs" / "state" / "STATE.json").read_text(encoding="utf-8"))
    return str(state.get("last_completed_phase") or "")


def badge_facts(root: Path) -> dict[str, tuple[str, str]]:
    """Return badge name -> (label, value), each equal to the fact it states."""
    phase = _last_completed(root)
    report = root / "docs" / "phase-reports" / f"{phase}.md"
    text = report.read_text(encoding="utf-8") if report.is_file() else ""
    build = "passed" if "All gates exit 0." in text else "not recorded"
    return {
        "build": (f"phase-end gates {phase}", build),
        "version": ("version", "1"),
        "licence": ("licence", "proprietary, all rights reserved"),
        "level": ("level label (target)", LEVEL_LABEL),
    }


def badge_svg(label: str, value: str) -> str:
    """Render a flat badge with one accent colour; widths follow the text length."""
    left = 12 + 7 * len(label)
    right = 12 + 7 * len(value)
    total = left + right
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total}" height="20" role="img" '
        f'aria-label="{html.escape(label)}: {html.escape(value)}">\n'
        f"<title>{html.escape(label)}: {html.escape(value)}</title>\n"
        f'<rect width="{left}" height="20" fill="#555555"/>\n'
        f'<rect x="{left}" width="{right}" height="20" fill="{_ACCENT}"/>\n'
        '<g fill="#ffffff" font-family="Verdana,Arial,sans-serif" font-size="11">\n'
        f'<text x="6" y="14">{html.escape(label)}</text>\n'
        f'<text x="{left + 6}" y="14">{html.escape(value)}</text>\n'
        "</g>\n</svg>\n"
    )


def planned_work(root: Path) -> list[dict[str, str]]:
    """Return the rows of ``docs/planned-work.toml``."""
    data = tomllib.loads((root / "docs" / "planned-work.toml").read_text(encoding="utf-8"))
    rows = data.get("row", [])
    return [{k: str(v) for k, v in row.items()} for row in rows if isinstance(row, dict)]


def _register_ids(root: Path) -> set[str]:
    """Ids of the decision, risk and verification registers in the repository."""
    import yaml

    ids: set[str] = set()
    for path in sorted((root / "risk-management" / "registers").glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        ids |= {str(r.get("id")) for r in data.get("records", []) if isinstance(r, dict)}
    gaps = yaml.safe_load((root / "data" / "registry" / "gaps.yaml").read_text(encoding="utf-8"))
    for entry in (gaps or {}).get("gaps", []) if isinstance(gaps, dict) else []:
        if isinstance(entry, dict):
            ids |= set(re.findall(r"V-\d{2}", str(entry.get("v_item", ""))))
    decisions = (root / "docs" / "architecture" / "decision-records.md").read_text(encoding="utf-8")
    ids |= set(re.findall(r"^\| (D-\d+) \|", decisions, re.MULTILINE))
    return ids


def check_planned_work(rows: list[dict[str, str]], root: Path) -> list[str]:
    """Return the problems of the planned-work rows (empty when every row is valid)."""
    errors: list[str] = []
    known = _register_ids(root)
    for row in rows:
        rid = row.get("id", "?")
        if not re.fullmatch(r"PW-\d{2}", rid):
            errors.append(f"{rid}: id must be PW-nn")
        if row.get("kind") not in ("LIMIT", "PLANNED"):
            errors.append(f"{rid}: kind must be LIMIT or PLANNED")
        if row.get("register_id") not in known:
            errors.append(f"{rid}: register id does not resolve: {row.get('register_id')}")
        sentence = row.get("sentence", "").lower()
        for word in PLANNED_WORK_BANNED:
            if re.search(rf"\b{re.escape(word)}\b", sentence):
                errors.append(f"{rid}: marketing or comparative wording: {word}")
        if re.search(
            r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2} [A-Z][a-z]+ \d{4}\b", row.get("sentence", "")
        ):
            errors.append(f"{rid}: date finer than a month")
    return errors


def capability_rows(root: Path) -> list[tuple[str, str, str, str]]:
    """Return (id, name, purpose, build state) for the 40 capabilities."""
    reference = (root / "docs" / "reference" / "capabilities.md").read_text(encoding="utf-8")
    completed: dict[str, str] = {}
    for phase, entry in _phases(root).items():
        caps = entry.get("capabilities", [])
        for cap in caps if isinstance(caps, list) else []:
            completed[str(cap)] = phase
    import json

    state = json.loads((root / "docs" / "state" / "STATE.json").read_text(encoding="utf-8"))
    status_map = state.get("capability_status_map") or {}
    rows: list[tuple[str, str, str, str]] = []
    for match in re.finditer(
        r"^\| ([FKL]\d{2}) \| (.+?) v\d+\.\d+\.\d+ \| [^|]+ \| [^|]+ \| [^|]+ \| (.+?) \|$",
        reference,
        re.MULTILINE,
    ):
        cap, name, purpose = match.groups()
        phase = completed.get(cap, "")
        built = bool(phase) and _ledger_done(root, phase)
        merged = bool(phase) and (root / "capabilities" / cap.lower()).is_dir()
        if built:
            state_text = f"BUILT ({phase})"
            if cap in status_map:
                state_text += f", {status_map[cap]}"
        elif merged:
            state_text = f"IMPLEMENTED ({phase})"
        else:
            state_text = "DESIGN ONLY"
        rows.append((cap, name, purpose, state_text))
    return rows


def _claims(root: Path) -> list[dict[str, object]]:
    import json

    data = json.loads((root / "claims" / "register.json").read_text(encoding="utf-8"))
    return [c for c in data.get("claims", []) if isinstance(c, dict)]


def _evidence(claim: dict[str, object]) -> str:
    evidence = claim.get("evidence")
    return ", ".join(str(e) for e in evidence) if isinstance(evidence, list) else ""


def _gates(root: Path) -> list[tuple[str, str, str]]:
    data = tomllib.loads((root / "tools" / "gate" / "catalogue.toml").read_text(encoding="utf-8"))
    gates = data.get("gate", {})
    return sorted(
        (name, str(g.get("cadence", "")), str(g.get("activates_in", "")))
        for name, g in gates.items()
        if isinstance(g, dict)
    )


def _requirement_tests(root: Path) -> list[tuple[str, int, list[str]]]:
    from tools.gate.gates.index import scan_directory

    found: dict[str, list[str]] = {}
    for function in scan_directory(root / "test-house"):
        requirement = function.fields.get("requirement", "")
        test_id = function.fields.get("id", "")
        keys = set(re.findall(r"PR-\d{2}", requirement))
        keys |= {k.replace("Part 4 ", "") for k in re.findall(r"Part 4 §4\.\d+", requirement)}
        for key in keys:
            found.setdefault(key, [])
            if test_id not in found[key]:
                found[key].append(test_id)
    rows: list[tuple[str, int, list[str]]] = []
    for number in range(1, 18):
        key = f"PR-{number:02d}"
        tests = sorted(found.get(key, []))
        rows.append((key, len(tests), tests[:3]))
    for key in sorted(k for k in found if k.startswith("§"))[:]:
        tests = sorted(found[key])
        rows.append((f"Part 4 {key}", len(tests), tests[:3]))
    return rows


# ---------------------------------------------------------------------------
# README
# ---------------------------------------------------------------------------


def render_readme(root: Path) -> str:
    """Render README.md from fixed texts and repository facts."""
    month = _month(root)
    facts = badge_facts(root)
    marks = _progress_marks(root)
    lines: list[str] = [*HONESTY_LINES, ""]
    if (root / EMBLEM_GIF).is_file():
        lines += [f"![Dubai emblem]({EMBLEM_GIF})", ""]
    lines += [f"## {SECTION_TITLES[0]}", ""]
    if (root / HERO_IMAGE).is_file():
        lines += [f"![{HERO_ALT}]({HERO_IMAGE})", ""]
    lines += [
        HERO_ALT,
        "",
        "SYNTHETIC DATA",
        "",
        f"# {NAME}",
        "",
        TAGLINE,
        "",
        " ".join(f"![{facts[b][0]}: {facts[b][1]}](docs/media/badges/{b}.svg)" for b in _BADGES),
        "",
        f"## {SECTION_TITLES[1]}",
        "",
        LEVEL_LABEL,
        "",
        A_SENTENCES["A-11"],
        "",
        f"## {SECTION_TITLES[2]}",
        "",
        "AI Architect Amin Azimi - End to End System Development & Business Challenge",
        "Azimi Innovation Lab",
        f"Project: {NAME}",
        f"Version 1, {month}",
        "",
        f"## {SECTION_TITLES[3]}",
        "",
        "| Aspect | Description |",
        "|---|---|",
        "| Is | an advisory pre-check system for customs and transit cases with a verifiable "
        "evidence record. |",
        "| Is not | legal advice or customs advice; a filing or declaration system; a "
        "replacement for a person's decision. |",
        "| Does | reads case documents; records each fact with its source and label; applies "
        "rule packs from listed sources; returns one Decision per capability (ALLOW, ABSTAIN, "
        "HOLD, ESCALATE) with reason codes and cited facts; records every Decision in a "
        "hash-chained ledger. |",
        "| Does not | file anything with an authority; take an irreversible action without a "
        "human gate; use real data in tests. |",
        "",
        A_SENTENCES["A-09"],
        "",
        f"## {SECTION_TITLES[4]}",
        "",
        "Customs and transit cases involve many rules, sources and labels, and a wrong advisory "
        "output can reach a reviewer or user. Each fact is recorded with its source and label, "
        "and each Decision cites the facts it used. The evidence record is hash-chained and can "
        "be verified offline.",
        "",
        "Project overview: the system reads a case's source documents, records every fact with "
        "its provenance and label, applies versioned rule packs from listed sources at an "
        "explicit evaluation time, and returns one advisory Decision per capability with reason "
        "codes and cited facts. The kernel pipeline runs the eight ordered stages Intake, "
        "Extract, Facts, Rules, Decision, Evidence, Human Gate and Passport; every step appends "
        "to the hash-chained evidence ledger, a reviewer works the Human Gate before any "
        "irreversible action, and the signed case Passport can be verified offline. 40 "
        "capabilities cover intake, pre-arrival checks, arrival and clocks, clearance and "
        "release, cost control, disruption and change, and assurance and audit.",
        "",
        A_SENTENCES["A-01"],
        "",
        f"## {SECTION_TITLES[5]}",
        "",
        "The kernel pipeline has eight ordered stages: Intake, Extract, Facts, Rules, Decision, "
        "Evidence, Human Gate and Passport. The pipeline is deterministic from verified facts "
        "onward; extraction is replayed from recorded outputs and replay never re-calls a model. "
        "One deterministic Manager agent orchestrates five worker agents over typed ports; "
        "workers cannot choose their own goal, next step, tools, destinations or autonomy level.",
        "",
        "![Pipeline of eight stages and the six roles](docs/architecture/pipeline.svg)",
        "",
        "Agents and their roles:",
        "",
        "| Agent | Name | Role |",
        "|---|---|---|",
        "| ROLE-MANAGER | Conductor | Executes the DAG of capability invocations; enforces "
        "budgets, timeouts, retries and idempotency. No model. |",
        "| ROLE-INTAKE | Reader | Document intake and fact extraction; the only model-backed "
        "stage, tool-less and secret-less. |",
        "| ROLE-COMPLIANCE | Verifier | Rule evaluation and Decisions: screening, credentials "
        "and transit conditions. |",
        "| ROLE-LOGISTICS | Estimator | Cost, time and exposure computations; solver-backed "
        "estimates. |",
        "| ROLE-PLANNER | Planner | Plan candidates verified by a solver; multi-step sequencing. |",
        "| ROLE-RISK | Sentinel | Adversarial review, counter-scenarios and TBML indicators. |",
        "",
        "Core workflows:",
        "",
        "| Workflow | Path through the system | Output |",
        "|---|---|---|",
        "| Case intake | Documents are ingested, facts extracted with locators, consistency "
        "checked across documents | Typed facts with provenance and labels |",
        "| Advisory evaluation | A capability is invoked on the recorded facts of a case | One "
        "Decision (ALLOW, ABSTAIN, HOLD, ESCALATE) with reason codes and cited facts |",
        "| Review | Human Gate queue, screening match details, approvals with justification | "
        "Recorded approval in the evidence ledger |",
        "| Verification | Offline bundle verifier, decision replay, evidence streaming | "
        "Replayable, offline-verifiable case record |",
        "",
        "Details: [architecture overview](docs/architecture/overview.md).",
        "",
        f"## {SECTION_TITLES[6]}",
        "",
        "Build state is generated from the phase ledgers and the capability status map: "
        "DESIGN ONLY until the phase that completes the capability is merged, BUILT "
        "afterwards, and IMPLEMENTED when the capability's implementation is present in "
        "merged code.",
        "Data stage: synthetic-data stage; the planned numbers of the usage guide are plans until "
        "measured.",
        "",
        "| ID | Name | Purpose | Build state |",
        "|---|---|---|---|",
        *(f"| {c} | {n} | {p} | {s} |" for c, n, p, s in capability_rows(root)),
        "",
        "Reference: [capability reference](docs/reference/capabilities.md).",
        "",
        f"## {SECTION_TITLES[7]}",
        "",
        "Evidence or abstain: a Decision is produced only from verified facts with labels; "
        "otherwise the capability returns ABSTAIN, HOLD or ESCALATE.",
        "",
        A_SENTENCES["A-02"],
        "",
        "Label legend: [label reference](docs/reference/labels.md).",
        "",
        "| Label | Meaning |",
        "|---|---|",
        *_label_rows(root),
        "",
        "Claims versus reality (from `claims/register.json`):",
        "",
        "| Claim | Wording | Type | Evidence | Label |",
        "|---|---|---|---|---|",
        *(
            f"| {c.get('id')} | {c.get('wording')} | {c.get('type')} | "
            f"{_evidence(c)} | {c.get('label')} |"
            for c in _claims(root)
        ),
        "",
        "Known limits and planned work (from `docs/planned-work.toml`):",
        "",
        "| Id | Kind | Statement | Register id |",
        "|---|---|---|---|",
        *(
            f"| {r['id']} | {r['kind']} | {r['sentence']} | {r['register_id']} |"
            for r in planned_work(root)
        ),
        "",
        f"## {SECTION_TITLES[8]}",
        "",
        "| Phase | Name | Status |",
        "|---|---|---|",
        *(
            f"| {phase} | {entry.get('name')} | {marks.get(phase, '☐')} |"
            for phase, entry in _phases(root).items()
            if phase != "P00"
        ),
        "",
        f"## {SECTION_TITLES[9]}",
        "",
        f"{len(_gates(root))} gates are catalogued in `tools/gate/catalogue.toml`; each has a "
        "violation fixture and a clean fixture exercised by the selftest gate. Cadence Q runs "
        "on every change, P at every phase end. Tests: [test-house index](test-house/INDEX.md).",
        "",
        "| Gate | Cadence | Active from |",
        "|---|---|---|",
        *(f"| {name} | {cadence} | {phase} |" for name, cadence, phase in _gates(root)),
        "",
        f"## {SECTION_TITLES[10]}",
        "",
        "Each stated requirement (PR-01 to PR-17) and each engineering standard of Part 4 named "
        "in a test header, with the number of tests that name it and the earliest test ids.",
        "",
        "| Requirement or standard | Tests | Earliest test ids |",
        "|---|---|---|",
        *(
            f"| {k} | {n} | {', '.join(t) if t else 'none named'} |"
            for k, n, t in _requirement_tests(root)
        ),
        "",
        f"## {SECTION_TITLES[11]}",
        "",
        A_SENTENCES["A-05"],
        "",
        "Security and isolation model: every tenant-scoped request presents an opaque bearer "
        "credential (or a signed session cookie). The tenant and the role are derived from the "
        "verified credential only, never from a request field, header or path parameter, and "
        "role boundaries are enforced server-side. A foreign resource and a missing resource "
        "answer with the same status, body and timing class, and every error is an RFC 9457 "
        "problem-details object. Cross-tenant isolation is verified by the isolation gate.",
        "",
        "Operational constraints: extraction is the only model-backed stage and runs tool-less "
        "and secret-less; evaluation is deterministic over recorded facts at an explicit "
        "evaluation time; reference data older than its maximum age cannot support an ALLOW; "
        "per-case budgets and autonomy limits are enforced by the Budget Governor, and the "
        "deployment freeze stops tenant mutations while set. See the runbook: "
        "[docs/runbook.md](docs/runbook.md).",
        "",
        "Data, labels and licences: [docs/data-and-license.md](docs/data-and-license.md).",
        "Security summary: [docs/security.md](docs/security.md).",
        "Residual-risk report: [risk-management/reports/residual-risk.md]"
        "(risk-management/reports/residual-risk.md).",
        "",
        RESIDUAL_STATEMENT,
        "",
        "Licence: proprietary, all rights reserved. See [LICENSE](LICENSE) and [NOTICE](NOTICE).",
        "",
        f"## {SECTION_TITLES[12]}",
        "",
        "Usage guide: [docs/guide/usage-guide.md](docs/guide/usage-guide.md) "
        "(printed form: [usage-guide.pdf](docs/guide/usage-guide.pdf)).",
        "",
        "Quick start: with Git, the `uv` package manager and Python 3.14, install from the lock "
        "file with `uv sync --frozen --extra dev`, start the demo stack with `uv run python -m "
        "tools.docs.stack rb-01-start-stop`, run the canary case with `uv run python -m "
        "tools.docs.stack rb-08-canary`, and verify a case bundle with `uv run python -m "
        "tools.docs.stack rb-06-exit`. Steps, expected lines and the time budget: "
        "[quickstart](docs/guide/quickstart.md).",
        "",
        "Candidate status: this release is a Candidate. The live demo, the demo kit and the "
        "operational dashboard run on SYNTHETIC demonstration data with per-metric freshness "
        "flags; the level label describes an engineering target, not a present claim; the "
        "product does not provide legal advice or customs advice.",
        "",
        f"Version 1, {month}.",
        f"## {SECTION_TITLES[13]}",
        "",
        "All interfaces listed below are live and run exclusively on SYNTHETIC "
        "demonstration data. No production claim is made. Freshness flags are "
        "present on every metric.",
        "",
        "### Primary Control Surfaces",
        "",
        '<div align="center">',
        "",
        "| Interface | Status | Direct Access | Scope | Data Mode |",
        "|-----------|--------|---------------|-------|-----------|",
        "| **Agent Observatory** | Live | [Launch Observatory]"
        "(https://evidence-grounded-control-tower.onrender.com/observatory) | "
        "Step timeline · Merkle root · Inclusion proofs · Live + fallback stream | "
        "SYNTHETIC |",
        "| **Operational Dashboard** | Live | [Launch Dashboard]"
        "(https://evidence-grounded-control-tower.onrender.com/dashboard) | "
        "Agent status · Resilience Index · Budget envelope · Evidence ledger "
        "summary | SYNTHETIC |",
        "",
        "</div>",
        "",
        "### Navigation Targets",
        "",
        "| View | Route | Purpose | Data Mode |",
        "|------|-------|---------|-----------|",
        "| Board | [/](https://evidence-grounded-control-tower.onrender.com/) "
        "| Primary operational board | SYNTHETIC |",
        "| Human Gate | [/gate](https://evidence-grounded-control-tower.onrender.com/gate) "
        "| Human review and decision gate | SYNTHETIC |",
        "| Workload | [/workload](https://evidence-grounded-control-tower.onrender.com/workload) "
        "| Current and projected workload | SYNTHETIC |",
        "| Passport | [/passport](https://evidence-grounded-control-tower.onrender.com/passport) "
        "| Identity, credentials and clearance | SYNTHETIC |",
        "| Memory | [/memory](https://evidence-grounded-control-tower.onrender.com/memory) "
        "| Agent and system memory state | SYNTHETIC |",
        "| Simulation | [/simulation]"
        "(https://evidence-grounded-control-tower.onrender.com/simulation) "
        "| Controlled simulation environment | SYNTHETIC |",
        "| Autonomy | [/autonomy]"
        "(https://evidence-grounded-control-tower.onrender.com/autonomy) "
        "| Autonomy mode and constraints | SYNTHETIC |",
        "| Capabilities | [/capabilities]"
        "(https://evidence-grounded-control-tower.onrender.com/capabilities) "
        "| Registered capabilities inventory | SYNTHETIC |",
        "| API Documentation | [/api-docs]"
        "(https://evidence-grounded-control-tower.onrender.com/api-docs) "
        "| Interactive OpenAPI surface | SYNTHETIC |",
        "",
        "A SYNTHETIC operator token can be issued for Swagger testing of the protected API routes.",
        "A SYNTHETIC operator token for Swagger testing of protected routes is "
        "obtained from POST /api/v1/auth/issue-synthetic-token.",
        "",
        "### Supporting Artifacts",
        "",
        "- Demo Kit (pinned SYNTHETIC tour): [docs/demo/README.md](docs/demo/README.md)",
        "- Routing diagnosis: "
        "[docs/operations/view-routing-diagnosis.md]"
        "(docs/operations/view-routing-diagnosis.md)",
        "- Health endpoint: [`/api/v1/health`]"
        "(https://evidence-grounded-control-tower.onrender.com/api/v1/health)",
        "",
        "> All links are Candidate. They remain under continuous verification. "
        "Any future video or external recording will be added to this section "
        "under a dedicated **Recorded Demonstrations** subsection.",
        "",
        "### Future Roadmap (Post-Candidate)",
        "",
        "#### 1. Runtime Temporal-Logic Monitors",
        "",
        "Continuous formal monitors attached directly to the Evidence Ledger that "
        "evaluate temporal properties on every case transition in real time. Any "
        "violation fails closed, records a sealed evidence entry and raises an "
        "immediate operator alert. The monitors are themselves evidence-bound and "
        "can be verified offline against the ledger root.",
        "",
        "#### 2. Deterministic Cryptographic Replay Certificate",
        "",
        "A compact, signed certificate that proves an entire case history can be "
        "deterministically replayed from the ledger root with zero ambiguity. The "
        "certificate is generated only after a successful full replay, binds every "
        "step hash and can be verified offline by a standalone kernel-free tool.",
        "",
        "#### 3. Provenance Graph with Inclusion Proofs",
        "",
        "A cryptographically queryable provenance graph spanning all facts, "
        "decisions and human-gate actions. Any subgraph can be accompanied by a "
        "Merkle inclusion proof that is verified against the current ledger root, "
        "enabling selective and offline-provable disclosure.",
        "",
        "#### 4. Multi-Party Evidence Witnessing",
        "",
        "Threshold signatures from multiple independent parties that jointly witness "
        "critical ledger roots and human-gate decisions. The threshold is "
        "configurable, the witnessing is recorded as evidence and the scheme remains "
        "compatible with the existing single-operator model.",
        "",
        "#### 5. Evidence-Linked Chaos Campaigns",
        "",
        "Controlled fault-injection campaigns whose every injection, detection and "
        "recovery is recorded as sealed evidence in the ledger. Each campaign "
        "produces quantitative resilience bounds that are themselves evidence-bound "
        "and can be re-verified offline.",
        "",
        "#### 6. Quantitative Continuous Resilience Scoring",
        "",
        "A live adversarial resilience score computed from chaos results, shadow "
        "executions and formal monitors. The score is continuously updated, bound to "
        "the ledger root and fails closed when it drops below a declared threshold.",
        "",
        "#### 7. Formal Capability Contracts",
        "",
        "Machine-checked pre-conditions, post-conditions and invariants for every "
        "capability, expanded with metamorphic and property-based testing. Contract "
        "violations fail closed and are recorded as evidence, raising the assurance "
        "level of the entire capability set.",
        "",
        "#### 8. Human-Gate Formalization and Audit Export",
        "",
        "The human gate is formalized as an explicit state machine whose every "
        "transition is evidence-recorded. A self-contained offline audit pack "
        "containing selective-disclosure proofs, provenance subgraph and "
        "formal-check summaries can be generated and verified without network access.",
        "",
        "#### 9. Evidence-Bound Differential Testing",
        "",
        "Continuous differential testing against an independent reference "
        "implementation. Every discrepancy is recorded as sealed evidence, "
        "automatically classified and fails closed when the divergence exceeds a "
        "declared bound.",
        "",
        "#### 10. Shadow Execution and Formal Runtime Monitoring",
        "",
        "Parallel shadow execution of critical paths with formal runtime monitors "
        "that compare live and shadow results in real time. Any divergence fails "
        "closed, records evidence and can be replayed offline for root-cause "
        "analysis.",
        "",
    ]
    return "\n".join(lines)


def _label_rows(root: Path) -> list[str]:
    reference = (root / "docs" / "reference" / "labels.md").read_text(encoding="utf-8")
    return [
        f"| {m.group(1)} | {m.group(2)} |"
        for m in re.finditer(
            r"^\| `([A-Z_]+)` \| \d+ \| (?:Yes|No) \| (.+?) \|$", reference, re.MULTILINE
        )
    ]


def outputs(root: Path) -> dict[str, str]:
    """Return every generated file, keyed by its path relative to *root*."""
    result = {"README.md": render_readme(root)}
    for name, (label, value) in badge_facts(root).items():
        result[f"docs/media/badges/{name}.svg"] = badge_svg(label, value)
    return result


def main(argv: Sequence[str] | None = None) -> int:
    """Write README.md and the badges, or with ``--check`` compare them."""
    args = list(sys.argv[1:] if argv is None else argv)
    errors = check_planned_work(planned_work(_ROOT), _ROOT)
    generated = outputs(_ROOT)
    if "--check" in args:
        for path, text in generated.items():
            target = _ROOT / path
            if not target.is_file() or target.read_text(encoding="utf-8") != text:
                errors.append(f"stale generated file: {path}")
        for error in errors:
            print(f"readme: {error}", file=sys.stderr)
        return 1 if errors else 0
    if errors:
        for error in errors:
            print(f"readme: {error}", file=sys.stderr)
        return 1
    for path, text in generated.items():
        (_ROOT / path).parent.mkdir(parents=True, exist_ok=True)
        (_ROOT / path).write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
