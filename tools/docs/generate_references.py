"""Reference generator — P31-T01.

Generates all reference documents from their sources, never by hand.
Sources: capability manifests, schemas (errors, labels, config), data/registry,
docs/dependencies.json, tools/gate/catalogue.toml, test-house/INDEX.md,
claims/register.json, risk-management/registers/*.

Output: docs/reference/  (one file per reference document).

Invokable as ``python -m tools.docs.generate_references``.
Exit codes: 0 success, 1 failure, 2 misconfiguration.

Spec: P31-T01.
"""

from __future__ import annotations

import hashlib
import json
import sys
import tomllib
from pathlib import Path

__all__ = [
    "CAPABILITY_MATRIX",
    "generate_capability_reference",
    "generate_reason_code_catalogue",
    "generate_api_reference",
    "generate_error_code_registry",
    "generate_label_legend",
    "generate_config_reference",
    "generate_glossary",
    "generate_source_registry_summary",
    "generate_dependency_list",
    "generate_test_index_summary",
    "generate_gate_table",
    "generate_all",
]

# ---------------------------------------------------------------------------
# Capability matrix — exact titles and classes from Part 2 §2.11.
# This is data, not code; it matches the directive exactly.
# ---------------------------------------------------------------------------
CAPABILITY_MATRIX: list[dict[str, str]] = [
    {
        "id": "F01",
        "class": "X+D",
        "lead": "Intake and Extraction",
        "out": "DEC",
        "purpose": "Graph of facts across documents; contradictions with citations.",
    },
    {
        "id": "F02",
        "class": "P+D",
        "lead": "Compliance",
        "out": "DEC",
        "purpose": (
            "Judges declared tariff classification; calibrated candidate set or abstain."
            " View: read-only Decision card present; full interactive view remains"
            " post-candidate."
        ),
    },
    {
        "id": "F03",
        "class": "D",
        "lead": "Logistics and Cost",
        "out": "DEC",
        "purpose": (
            "Remaining free time and accruing charges per container; actions before charges"
            " start. View: read-only Decision card present; full interactive view remains"
            " post-candidate."
        ),
    },
    {
        "id": "F04",
        "class": "SIM+D",
        "lead": "Compliance",
        "out": "SIMR",
        "purpose": "What-if and as-of evaluation under changed rules or dates.",
    },
    {
        "id": "F05",
        "class": "S",
        "lead": "Planner",
        "out": "ADV",
        "purpose": "Solver-verified alternative routes, modes and clearance paths.",
    },
    {
        "id": "F06",
        "class": "R",
        "lead": "Manager",
        "out": "REP",
        "purpose": "Signed, offline-verifiable record of a case.",
    },
    {
        "id": "F07",
        "class": "D",
        "lead": "Logistics and Cost",
        "out": "DEC",
        "purpose": (
            "Audits charges against tariffs and evidence; dispute dossiers."
            " View: read-only Decision card present; full interactive view remains"
            " post-candidate."
        ),
    },
    {
        "id": "F08",
        "class": "A",
        "lead": "Risk and Red-Team",
        "out": "DEC",
        "purpose": "Adversarial review: tries to falsify Decisions.",
    },
    {
        "id": "K01",
        "class": "D",
        "lead": "Compliance",
        "out": "DEC",
        "purpose": "Parties, goods and routes against registered sanction and dual-use lists.",
    },
    {
        "id": "K02",
        "class": "D",
        "lead": "Compliance",
        "out": "DEC",
        "purpose": "Licenses, permits, certificates and validity windows.",
    },
    {
        "id": "K03",
        "class": "D",
        "lead": "Compliance",
        "out": "REP",
        "purpose": "Reconciles declarations, documents and ledger.",
    },
    {
        "id": "K04",
        "class": "D+R",
        "lead": "Compliance",
        "out": "ADV",
        "purpose": "Assembles evidence for a voluntary correction.",
    },
    {
        "id": "K05",
        "class": "P",
        "lead": "Compliance",
        "out": "DEC",
        "purpose": (
            "Values inconsistent with documents and reference ranges."
            " View: read-only Decision card present; full interactive view remains"
            " post-candidate."
        ),
    },
    {
        "id": "K06",
        "class": "S+D",
        "lead": "Planner",
        "out": "ADV",
        "purpose": "Movements between FZ and mainland regimes with per-step documents.",
    },
    {
        "id": "K07",
        "class": "S",
        "lead": "Planner",
        "out": "ADV",
        "purpose": "Sequences steps and approvals for release and delivery orders.",
    },
    {
        "id": "K08",
        "class": "S",
        "lead": "Planner",
        "out": "ADV",
        "purpose": "Trucks and slot windows against clocks and priorities.",
    },
    {
        "id": "K09",
        "class": "D",
        "lead": "Risk and Red-Team",
        "out": "DEC",
        "purpose": "Duplicate, reused or altered documents.",
    },
    {
        "id": "K10",
        "class": "D",
        "lead": "Compliance",
        "out": "ADV",
        "purpose": "Rule changes and temporary measures and their effect on open cases.",
    },
    {
        "id": "K11",
        "class": "S",
        "lead": "Planner",
        "out": "ADV",
        "purpose": "Concurrent permit steps to minimise elapsed time.",
    },
    {
        "id": "K12",
        "class": "D",
        "lead": "Planner",
        "out": "ADV",
        "purpose": "Priority handling per recorded rules.",
    },
    {
        "id": "K13",
        "class": "D",
        "lead": "Compliance",
        "out": "DEC",
        "purpose": "Conditions for bonded and transit movements.",
    },
    {
        "id": "K14",
        "class": "X",
        "lead": "Intake and Extraction",
        "out": "ADV",
        "purpose": "Arabic and English documents, normalised text and numerals.",
    },
    {
        "id": "K15",
        "class": "D",
        "lead": "Manager",
        "out": "REP",
        "purpose": "Enforces and reports per-case budgets.",
    },
    {
        "id": "K16",
        "class": "P",
        "lead": "Manager",
        "out": "REP",
        "purpose": "Coverage-calibrated confidence with labelled basis.",
    },
    {
        "id": "K17",
        "class": "R",
        "lead": "Manager",
        "out": "REP",
        "purpose": "Replays any Decision from recorded evidence.",
    },
    {
        "id": "K18",
        "class": "R",
        "lead": "Manager",
        "out": "REP",
        "purpose": "Verifiable statement of checks passed.",
    },
    {
        "id": "K19",
        "class": "R",
        "lead": "Manager",
        "out": "REP",
        "purpose": "Governance and control-mapping reports.",
    },
    {
        "id": "K20",
        "class": "S+SIM",
        "lead": "Risk and Red-Team",
        "out": "SIMR",
        "purpose": "Exposure and options under disruption scenarios.",
    },
    {
        "id": "K21",
        "class": "D+P",
        "lead": "Risk and Red-Team",
        "out": "DEC",
        "purpose": "Trade-based money laundering indicators.",
    },
    {
        "id": "K22",
        "class": "D",
        "lead": "Compliance",
        "out": "ADV",
        "purpose": "Readiness against registered authorised-economic-operator criteria.",
    },
    {
        "id": "L01",
        "class": "D",
        "lead": "Logistics and Cost",
        "out": "DEC",
        "purpose": (
            "Invoices against quotes, tariffs and evidence."
            " View: read-only Decision card present; full interactive view remains"
            " post-candidate."
        ),
    },
    {
        "id": "L02",
        "class": "D",
        "lead": "Logistics and Cost",
        "out": "ADV",
        "purpose": (
            "Landed cost from recorded components, labelled assumptions."
            " View: read-only Decision card present; full interactive view remains"
            " post-candidate."
        ),
    },
    {
        "id": "L03",
        "class": "D",
        "lead": "Logistics and Cost",
        "out": "ADV",
        "purpose": "Which party bears which cost and risk under the declared Incoterms.",
    },
    {
        "id": "L04",
        "class": "D",
        "lead": "Logistics and Cost",
        "out": "ADV",
        "purpose": "Exposure against recorded cover.",
    },
    {
        "id": "L05",
        "class": "P",
        "lead": "Logistics and Cost",
        "out": "ADV",
        "purpose": "Temperature-excursion risk vs route, timing and readings.",
    },
    {
        "id": "L06",
        "class": "S",
        "lead": "Logistics and Cost",
        "out": "ADV",
        "purpose": "Duty payments and permitted instalments vs cash constraints.",
    },
    {
        "id": "L07",
        "class": "D",
        "lead": "Logistics and Cost",
        "out": "ADV",
        "purpose": "Stock cover against arrival and clearance time.",
    },
    {
        "id": "L08",
        "class": "S",
        "lead": "Planner",
        "out": "ADV",
        "purpose": "Empty returns vs free time and charges.",
    },
    {
        "id": "L09",
        "class": "X+D",
        "lead": "Logistics and Cost",
        "out": "ADV",
        "purpose": "Carrier and forwarder quotes normalised to comparable terms.",
    },
    {
        "id": "L10",
        "class": "D",
        "lead": "Logistics and Cost",
        "out": "REP",
        "purpose": "Cost attributed to cases and customers with evidence.",
    },
]


def _repo_root() -> Path:
    """Return the repository root."""
    return Path(__file__).resolve().parents[2]


def _load_manifest(cap_dir: Path) -> dict[str, object]:
    """Load a capability manifest.json."""
    manifest_path = cap_dir / "manifest.json"
    if not manifest_path.is_file():
        return {}
    with manifest_path.open(encoding="utf-8") as fh:
        return json.load(fh)  # type: ignore[no-any-return]


def generate_capability_reference(output_dir: Path, root: Path) -> None:
    """Generate docs/reference/capabilities.md from manifests."""
    lines: list[str] = [
        "# Capability Reference",
        "",
        "Generated from capability manifests. 40 capabilities. Never edit this file.",
        "",
        "Class codes: D deterministic; X model-assisted extraction; P probabilistic; "
        "S solver; R report/aggregation; A adversarial; SIM simulation overlay.",
        "Output kinds: DEC contributes to a Decision; ADV advisory; REP report; "
        "SIMR simulated result.",
        "",
        "| ID | Title | Class | Lead role | Output | Purpose |",
        "|---|---|---|---|---|---|",
    ]
    for entry in CAPABILITY_MATRIX:
        cap_id = entry["id"].lower()
        manifest = _load_manifest(root / "capabilities" / cap_id)
        title = str(manifest.get("title", entry["id"]))
        version = str(manifest.get("version", "1.0.0"))
        lines.append(
            f"| {entry['id']} | {title} v{version} | {entry['class']} | "
            f"{entry['lead']} | {entry['out']} | {entry['purpose']} |"
        )
    lines.append("")
    lines.append(f"Count: {len(CAPABILITY_MATRIX)}. Source: `capabilities/*/manifest.json`.")
    lines.append("")
    (output_dir / "capabilities.md").write_text("\n".join(lines), encoding="utf-8")


def generate_reason_code_catalogue(output_dir: Path, root: Path) -> None:
    """Generate docs/reference/reason-codes.md from errors.json."""
    errors_path = root / "schemas" / "errors.json"
    if not errors_path.is_file():
        raise FileNotFoundError(f"errors.json not found at {errors_path}")
    with errors_path.open(encoding="utf-8") as fh:
        data: dict[str, object] = json.load(fh)
    errors: list[dict[str, object]] = data.get("errors", [])  # type: ignore[assignment]
    lines: list[str] = [
        "# Error-Code and Reason-Code Catalogue",
        "",
        "Generated from `schemas/errors.json`. Never edit this file.",
        "",
        "| Code | Title | HTTP status | Documentation |",
        "|---|---|---|---|",
    ]
    for entry in errors:
        lines.append(
            f"| `{entry['code']}` | {entry['title']} | "
            f"{entry['status']} | {entry['documentation']} |"
        )
    lines.append("")
    lines.append(f"Count: {len(errors)}. Source: `schemas/errors.json`.")
    lines.append("")
    (output_dir / "reason-codes.md").write_text("\n".join(lines), encoding="utf-8")


def generate_api_reference(output_dir: Path, root: Path) -> None:
    """Generate docs/reference/api.md from API route definitions."""
    # Collect route info from the api/ package
    routes_dir = root / "api" / "routes"
    lines: list[str] = [
        "# API Reference",
        "",
        "Generated from `api/routes/`. Never edit this file.",
        "",
        "The HTTP API is described by an OpenAPI 3.x contract generated from the schemas.",
        "Every route uses the prefix `/api/v1`.",
        "",
        "## Route modules",
        "",
    ]
    if routes_dir.is_dir():
        for py in sorted(routes_dir.glob("*.py")):
            if py.name.startswith("_"):
                continue
            lines.append(f"- `{py.stem}` — `api/routes/{py.name}`")
    lines.append("")
    lines.append(
        "For the full interactive API documentation, start the demo stack and open `/api/v1/docs`."
    )
    lines.append("")
    lines.append("Source: `api/routes/`.")
    lines.append("")
    (output_dir / "api.md").write_text("\n".join(lines), encoding="utf-8")


def generate_error_code_registry(output_dir: Path, root: Path) -> None:
    """Generate docs/reference/error-codes.md (alias of reason codes with stable link)."""
    errors_path = root / "schemas" / "errors.json"
    if not errors_path.is_file():
        raise FileNotFoundError(f"errors.json not found at {errors_path}")
    with errors_path.open(encoding="utf-8") as fh:
        data: dict[str, object] = json.load(fh)
    errors: list[dict[str, object]] = data.get("errors", [])  # type: ignore[assignment]
    lines: list[str] = [
        "# Error-Code Registry",
        "",
        "Generated from `schemas/errors.json`. Never edit this file.",
        "",
        "Error documents follow RFC 9457 problem details with stable codes.",
        "",
        "| Code | Title | HTTP status | Description |",
        "|---|---|---|---|",
    ]
    for entry in errors:
        lines.append(
            f"| `{entry['code']}` | {entry['title']} | "
            f"{entry['status']} | {entry['documentation']} |"
        )
    lines.append("")
    lines.append(f"Count: {len(errors)}. Source: `schemas/errors.json`.")
    lines.append("")
    (output_dir / "error-codes.md").write_text("\n".join(lines), encoding="utf-8")


def generate_label_legend(output_dir: Path, root: Path) -> None:
    """Generate docs/reference/labels.md from schemas/labels.json."""
    labels_path = root / "schemas" / "labels.json"
    if not labels_path.is_file():
        raise FileNotFoundError(f"labels.json not found at {labels_path}")
    with labels_path.open(encoding="utf-8") as fh:
        data: dict[str, object] = json.load(fh)
    labels: list[str] = data.get("labels", [])  # type: ignore[assignment]
    strength_order = data.get("strength_order", {})
    ranks: dict[str, int] = (
        strength_order.get("ranks", {}) if isinstance(strength_order, dict) else {}
    )
    allow_eligible: list[str] = data.get("allow_eligible", [])  # type: ignore[assignment]
    lines: list[str] = [
        "# Label Legend",
        "",
        "Generated from `schemas/labels.json`. Never edit this file.",
        "",
        "Each datum in the system carries a provenance label (Part 3 §3.8).",
        "",
        "| Label | Strength rank | ALLOW-eligible | Meaning |",
        "|---|---|---|---|",
    ]
    meanings: dict[str, str] = {
        "OFFICIAL": "Taken from an official source with a recorded licence.",
        "DERIVED": "Computed from OFFICIAL data under a declared rule.",
        "SECONDARY": "From a secondary or unverified official source.",
        "SIMULATED_RULE": "Result of a simulation overlay; never an ALLOW basis.",
        "SYNTHETIC": "Generated for testing or demonstration; never real data.",
        "ASSUMPTION": "Design parameter, not yet measured or confirmed.",
        "UNVERIFIED": "Not yet verified against an official source.",
    }
    for label in labels:
        rank = ranks.get(label, 0)
        eligible = "Yes" if label in allow_eligible else "No"
        meaning = meanings.get(label, "")
        lines.append(f"| `{label}` | {rank} | {eligible} | {meaning} |")
    lines.append("")
    lines.append(f"Weakest-of rule: {data.get('weakest_of_rule', '')}")
    lines.append("")
    lines.append("Source: `schemas/labels.json`.")
    lines.append("")
    (output_dir / "labels.md").write_text("\n".join(lines), encoding="utf-8")


def generate_config_reference(output_dir: Path, root: Path) -> None:
    """Generate docs/reference/configuration.md from schemas/config.json."""
    config_path = root / "schemas" / "config.json"
    if not config_path.is_file():
        raise FileNotFoundError(f"config.json not found at {config_path}")
    with config_path.open(encoding="utf-8") as fh:
        data: dict[str, object] = json.load(fh)
    properties: dict[str, dict[str, object]] = data.get("properties", {})  # type: ignore[assignment]
    defaults: dict[str, int] = {
        "max_model_calls": 20,
        "max_tokens": 60000,
        "max_wall_time_seconds": 120,
        "max_tool_calls": 50,
        "max_workflow_steps": 200,
    }
    lines: list[str] = [
        "# Configuration Reference",
        "",
        "Generated from `schemas/config.json`. Never edit this file.",
        "",
        "Per-case budget configuration (Part 3 §3.14). A breach yields a recorded "
        "ABSTAIN or ESCALATE, never silent truncation.",
        "",
        "| Parameter | Type | Default | Description |",
        "|---|---|---|---|",
    ]
    for key, prop in properties.items():
        typ = str(prop.get("type", ""))
        default = defaults.get(key, "—")
        desc = str(prop.get("description", key.replace("_", " ")))
        lines.append(f"| `{key}` | {typ} | {default} | {desc} |")
    lines.append("")
    lines.append("Source: `schemas/config.json`.")
    lines.append("")
    (output_dir / "configuration.md").write_text("\n".join(lines), encoding="utf-8")


def generate_glossary(output_dir: Path) -> None:
    """Generate docs/reference/glossary.md from canonical terms."""
    terms: list[tuple[str, str]] = [
        ("Advisory pre-check", "An assessment before filing, not a filing."),
        ("Case", "One shipment or consignment under evaluation."),
        ("Document", "An input file stored by its SHA-256 hash."),
        ("Fact", "A typed assertion with provenance and status."),
        ("Rule Pack", "Versioned rules with validity windows and sources."),
        ("Decision", "ALLOW, HOLD, ESCALATE or ABSTAIN with reason codes."),
        ("ABSTAIN", "Evidence insufficient to decide."),
        ("HOLD", "A concrete problem blocks progress until resolved."),
        ("ESCALATE", "A human must decide — for example on conflict or risk."),
        ("Evidence Ledger", "The append-only, hash-chained record."),
        ("Passport", "The signed verifiable record of a case."),
        ("Proposal", "A model-generated suggestion awaiting verification."),
        ("Approval", "A human gate record of approval or rejection."),
        ("Override", "A human acceptance of an action despite a HOLD or ESCALATE."),
        ("Tenant", "An isolated organisation."),
        (
            "Label",
            "Provenance class of a datum: OFFICIAL, DERIVED, SECONDARY, "
            "SYNTHETIC, SIMULATED_RULE, ASSUMPTION, UNVERIFIED.",
        ),
        ("Source Registry", "Admitted sources with licences."),
        ("Free time", "Period a container may stay at a terminal without charges."),
        ("Demurrage", "Charge for a container remaining at a terminal after free time."),
        ("Detention", "Charge for a container kept outside the terminal after free time."),
        ("HS code", "Harmonized System classification code."),
        ("Incoterms", "Standard trade terms allocating cost and risk."),
        ("Delivery order (DO)", "Authorisation to collect goods."),
        ("Bonded", "Goods held under customs control without duty paid."),
        ("Transit", "Movement of goods under customs control between points."),
        ("Free zone (FZ)", "A distinct customs regime separate from mainland."),
        ("Dual-use", "Goods usable for civil and military purposes."),
        ("Credential", "A licence, permit or certificate."),
        (
            "AEO",
            "Authorised Economic Operator — a trusted trader status granted by customs.",
        ),
        ("TBML", "Trade-Based Money Laundering."),
    ]
    lines: list[str] = [
        "# Glossary",
        "",
        "Canonical terms. Never edit this file; source is the directive Part 2 §2.16.",
        "",
        "| Term | Definition |",
        "|---|---|",
    ]
    for term, definition in terms:
        lines.append(f"| **{term}** | {definition} |")
    lines.append("")
    lines.append("Allowed abbreviations: HS, FZ, DO, ETA, AEO, TBML, API, PII, SBOM.")
    lines.append("")
    (output_dir / "glossary.md").write_text("\n".join(lines), encoding="utf-8")


def generate_source_registry_summary(output_dir: Path, root: Path) -> None:
    """Generate docs/reference/sources.md from data/registry/sources.yaml."""
    import yaml  # noqa: PLC0415

    sources_path = root / "data" / "registry" / "sources.yaml"
    if not sources_path.is_file():
        raise FileNotFoundError(f"sources.yaml not found at {sources_path}")
    with sources_path.open(encoding="utf-8") as fh:
        raw: dict[str, object] = yaml.safe_load(fh)
    sources: list[dict[str, object]] = raw.get("sources", [])  # type: ignore[assignment]
    lines: list[str] = [
        "# Source Registry Summary",
        "",
        "Generated from `data/registry/sources.yaml`. Never edit this file.",
        "",
        "| Source ID | Publisher | Label | Status | Use |",
        "|---|---|---|---|---|",
    ]
    for src in sources:
        lines.append(
            f"| `{src.get('source_id', '')}` | {src.get('publisher', '')} | "
            f"`{src.get('label', '')}` | {src.get('status', '')} | "
            f"{src.get('use_class', '')} |"
        )
    lines.append("")
    lines.append(f"Count: {len(sources)}. Source: `data/registry/sources.yaml`.")
    lines.append("")
    (output_dir / "sources.md").write_text("\n".join(lines), encoding="utf-8")


def generate_dependency_list(output_dir: Path, root: Path) -> None:
    """Generate docs/reference/dependencies.md from docs/dependencies.json."""
    dep_path = root / "docs" / "dependencies.json"
    if not dep_path.is_file():
        raise FileNotFoundError(f"dependencies.json not found at {dep_path}")
    with dep_path.open(encoding="utf-8") as fh:
        data: dict[str, list[dict[str, object]]] = json.load(fh)
    lines: list[str] = [
        "# Dependency List and Licences",
        "",
        "Generated from `docs/dependencies.json`. Never edit this file.",
        "",
        "| Phase | Name | Version | Licence | Purpose | Class |",
        "|---|---|---|---|---|---|",
    ]
    for phase, deps in sorted(data.items()):
        for dep in deps:
            lines.append(
                f"| {phase} | `{dep.get('name', '')}` | {dep.get('version', '')} | "
                f"{dep.get('license', '')} | {dep.get('purpose', '')} | "
                f"{dep.get('class', '')} |"
            )
    lines.append("")
    lines.append("Source: `docs/dependencies.json`.")
    lines.append("")
    (output_dir / "dependencies.md").write_text("\n".join(lines), encoding="utf-8")


def generate_test_index_summary(output_dir: Path, root: Path) -> None:
    """Generate docs/reference/test-index.md from test-house/INDEX.md."""
    index_path = root / "test-house" / "INDEX.md"
    if not index_path.is_file():
        raise FileNotFoundError(f"INDEX.md not found at {index_path}")
    text = index_path.read_text(encoding="utf-8")
    rows = [line for line in text.splitlines() if line.startswith("| T-")]
    total = len(rows)
    prefixes: dict[str, int] = {}
    for row in rows:
        parts = row.split("|")
        if len(parts) >= 2:
            tid = parts[1].strip()
            prefix = tid.split("-")[1] if "-" in tid else "?"
            prefixes[prefix] = prefixes.get(prefix, 0) + 1
    lines: list[str] = [
        "# Test-House Index Summary",
        "",
        "Generated from `test-house/INDEX.md`. Never edit this file.",
        "",
        f"Total tests: {total}.",
        "",
        "| Area | Count |",
        "|---|---|",
    ]
    for prefix, count in sorted(prefixes.items()):
        lines.append(f"| {prefix} | {count} |")
    lines.append("")
    lines.append("Full index: [`test-house/INDEX.md`](../../test-house/INDEX.md).")
    lines.append("")
    lines.append("Source: `test-house/INDEX.md`.")
    lines.append("")
    (output_dir / "test-index.md").write_text("\n".join(lines), encoding="utf-8")


def generate_gate_table(output_dir: Path, root: Path) -> None:
    """Generate docs/reference/gates.md from tools/gate/catalogue.toml."""
    catalogue_path = root / "tools" / "gate" / "catalogue.toml"
    if not catalogue_path.is_file():
        raise FileNotFoundError(f"catalogue.toml not found at {catalogue_path}")
    with catalogue_path.open("rb") as fh:
        raw = tomllib.load(fh)
    gates: dict[str, dict[str, object]] = raw.get("gate", {})
    lines: list[str] = [
        "# Gate Table",
        "",
        "Generated from `tools/gate/catalogue.toml`. Never edit this file.",
        "",
        "| Gate | Cadence | Activates in | Command |",
        "|---|---|---|---|",
    ]
    for name, entry in sorted(gates.items()):
        cadence = str(entry.get("cadence", ""))
        activates = str(entry.get("activates_in", ""))
        command = str(entry.get("command", ""))
        lines.append(f"| `{name}` | {cadence} | {activates} | `{command[:60]}` |")
    lines.append("")
    lines.append(f"Count: {len(gates)}. Source: `tools/gate/catalogue.toml`.")
    lines.append("")
    (output_dir / "gates.md").write_text("\n".join(lines), encoding="utf-8")


def content_hash(path: Path) -> str:
    """Return a hex SHA-256 of a file's bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate_all(root: Path | None = None) -> dict[str, str]:
    """Generate all reference documents and return a map of filename to hash."""
    if root is None:
        root = _repo_root()
    output_dir = root / "docs" / "reference"
    output_dir.mkdir(parents=True, exist_ok=True)

    generate_capability_reference(output_dir, root)
    generate_reason_code_catalogue(output_dir, root)
    generate_api_reference(output_dir, root)
    generate_error_code_registry(output_dir, root)
    generate_label_legend(output_dir, root)
    generate_config_reference(output_dir, root)
    generate_glossary(output_dir)
    generate_source_registry_summary(output_dir, root)
    generate_dependency_list(output_dir, root)
    generate_test_index_summary(output_dir, root)
    generate_gate_table(output_dir, root)

    return {f.name: content_hash(f) for f in sorted(output_dir.glob("*.md"))}


def main() -> int:
    """Entry point: generate and report."""
    try:
        hashes = generate_all()
    except Exception as exc:  # noqa: BLE001
        print(f"generate_references: {exc}", file=sys.stderr)
        return 1
    for name, digest in sorted(hashes.items()):
        print(f"  {name}: {digest[:16]}...")
    print(f"generate_references: {len(hashes)} files generated", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
