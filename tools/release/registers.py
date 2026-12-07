"""Register facts for the release record and the owner decision packet (P32-T06).

* Decision and verification registers in machine form
  (``risk-management/registers/decisions.json`` and ``verifications.json``),
  generated from the tables of the directive's register appendix; the
  directive stays the source and the files must regenerate identically while
  the full directive is present.
* Risks at or above the register threshold, with their acceptance status.
* The scenario review status of every DEC capability.
* The labels, sources and capabilities each verification item affects.

Usage: ``python -m tools.release.registers`` regenerates the two JSON files.
"""

from __future__ import annotations

import importlib
import json
import re
import sys
from pathlib import Path
from types import ModuleType

import yaml

__all__ = [
    "DECISIONS",
    "VERIFICATIONS",
    "dec_capabilities",
    "load_decisions",
    "load_verifications",
    "main",
    "parse_registers",
    "risks_above_threshold",
    "scenario_statuses",
    "verification_impact",
]

DECISIONS = Path("risk-management") / "registers" / "decisions.json"
VERIFICATIONS = Path("risk-management") / "registers" / "verifications.json"
_START = "<<<P8-REGISTERS>>>"
_END = "<<<END-P8-REGISTERS>>>"
_STATUSES = ("APPROVED", "OPEN", "PROPOSED", "UNVERIFIED", "VERIFIED")
_RANGE_RE = re.compile(r"^D-(\d+) to D-(\d+)$")
_REVIEWS = Path("docs") / "decisions" / "scenario-reviews.md"


def _row(item_id: str, title: str, status: str, closed_before: str | None) -> dict[str, object]:
    return {
        "id": item_id,
        "title": title,
        "status": status,
        "closed_before": closed_before,
        "source_id": None,
        "closure_file": None,
    }


def _status(fields: list[str]) -> tuple[int, str]:
    for index, value in enumerate(fields):
        word = value.split(",")[0].split()[0] if value.split() else ""
        if word in _STATUSES:
            return index, word
    raise ValueError(f"register row without status: {'; '.join(fields)}")


def parse_registers(directive: str) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Return (decisions, verifications) parsed from the register appendix."""
    if _START not in directive or _END not in directive:
        raise ValueError("directive has no register appendix")
    block = directive.split(_START, 1)[1].split(_END, 1)[0]
    decisions: list[dict[str, object]] = []
    verifications: list[dict[str, object]] = []
    for raw in block.splitlines():
        line = raw.strip()
        if not re.match(r"^[DV]-\d+", line):
            continue
        fields = [f.strip() for f in line.rstrip(".").split("; ")]
        index, status = _status(fields[1:])
        title = "; ".join(fields[1 : index + 1])
        if line.startswith("D-"):
            match = _RANGE_RE.match(fields[0])
            ids = (
                [f"D-{n:02d}" for n in range(int(match.group(1)), int(match.group(2)) + 1)]
                if match
                else [fields[0]]
            )
            decisions.extend(_row(i, title, status, None) for i in ids)
        else:
            rest = fields[index + 2 :]
            verifications.append(_row(fields[0], title, status, "; ".join(rest) or None))
    return decisions, verifications


def _load(path: Path) -> list[dict[str, object]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data.get("records") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise ValueError(f"{path}: no records")
    return [r for r in rows if isinstance(r, dict)]


def load_decisions(root: Path) -> list[dict[str, object]]:
    """Return the decision register rows."""
    return _load(root / DECISIONS)


def load_verifications(root: Path) -> list[dict[str, object]]:
    """Return the verification register rows."""
    return _load(root / VERIFICATIONS)


def _dump(rows: list[dict[str, object]]) -> str:
    return json.dumps({"records": rows}, indent=2, sort_keys=True) + "\n"


def render_registers(directive: str) -> dict[Path, str]:
    """Return the text of both register files generated from *directive*."""
    decisions, verifications = parse_registers(directive)
    return {DECISIONS: _dump(decisions), VERIFICATIONS: _dump(verifications)}


def _risk_loader(root: Path) -> ModuleType:
    tools_dir = str(root / "risk-management" / "tools")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    return importlib.import_module("loader")


def risks_above_threshold(root: Path) -> list[dict[str, object]]:
    """Return every risk at or above the register threshold with its acceptance."""
    risk_dir = root / "risk-management"
    scales = yaml.safe_load((risk_dir / "methodology" / "SCALES.yaml").read_text("utf-8"))
    threshold = scales["register_threshold"]
    min_score = int(threshold["min_residual_score"])
    max_severity = int(threshold["max_residual_severity_requiring_acceptance"])
    loader = _risk_loader(root)
    accepted: set[str] = set(loader.load_acceptance_risk_ids(risk_dir))
    rows: list[dict[str, object]] = []
    for name in ("product-risks", "project-risks", "ai-model-risks", "data-legal-risks"):
        path = risk_dir / "registers" / f"{name}.yaml"
        if not path.is_file():
            continue
        for record in loader.load_register(path):
            likelihood = int(record["residual_likelihood"])
            severity = int(record["residual_severity"])
            if likelihood * severity >= min_score or severity >= max_severity:
                rows.append(
                    {
                        "id": record["id"],
                        "title": record["title"],
                        "score": likelihood * severity,
                        "accepted": record["id"] in accepted,
                    }
                )
    return sorted(rows, key=lambda r: str(r["id"]))


def dec_capabilities() -> list[str]:
    """Return the ids of every capability whose output class is DEC."""
    from tools.docs.generate_references import CAPABILITY_MATRIX

    return sorted(row["id"] for row in CAPABILITY_MATRIX if row["out"] == "DEC")


def _review_lines(root: Path) -> list[object]:
    from tools.review import ReviewLine

    path = root / _REVIEWS
    if not path.is_file():
        return []
    lines: list[object] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        parts = [p.strip() for p in raw.strip().strip("|").split("|")] if "|" in raw else []
        if len(parts) >= 4 and re.fullmatch(r"[A-Z]\d{2}", parts[0]):
            lines.append(ReviewLine(parts[0], parts[1], parts[2], parts[3]))
    return lines


def scenario_statuses(root: Path) -> dict[str, str]:
    """Return the scenario review status of every DEC capability."""
    from tools.review import compute_status, generate_packet, packet_hash

    lines = _review_lines(root)
    statuses: dict[str, str] = {}
    for capability in dec_capabilities():
        directory = root / "data" / "scenarios" / capability.lower()
        if not directory.is_dir():
            statuses[capability] = "NO_SCENARIOS"
            continue
        if not any(getattr(line, "capability_id", None) == capability for line in lines):
            statuses[capability] = "UNREVIEWED"
            continue
        packet = generate_packet(capability, directory)
        status = compute_status(packet_hash(packet), lines, capability)  # type: ignore[arg-type]
        statuses[capability] = status.status
    return statuses


def verification_impact(root: Path) -> dict[str, dict[str, list[str]]]:
    """Return, per V-item, the sources citing it, their labels and capabilities."""
    data = yaml.safe_load((root / "data" / "registry" / "sources.yaml").read_text("utf-8"))
    impact: dict[str, dict[str, set[str]]] = {}
    for source in data.get("sources", []):
        items = re.findall(r"V-\d+", str(source.get("v_item", "")))
        for item in items:
            entry = impact.setdefault(item, {"sources": set(), "labels": set()})
            entry["sources"].add(str(source["source_id"]))
            entry["labels"].add(str(source["label"]))
    cited: dict[str, set[str]] = {}
    for directory in sorted((root / "capabilities").iterdir()):
        if not directory.is_dir() or not re.fullmatch(r"[fkl]\d{2}", directory.name):
            continue
        text = "\n".join(
            p.read_text(encoding="utf-8", errors="replace")
            for p in sorted(directory.rglob("*"))
            if p.is_file() and p.suffix in {".py", ".json"} and "__pycache__" not in p.parts
        )
        for source_id in re.findall(r"SRC-[A-Z0-9-]+", text):
            cited.setdefault(source_id, set()).add(directory.name.upper())
    result: dict[str, dict[str, list[str]]] = {}
    for item, entry in impact.items():
        capabilities: set[str] = set()
        for source_id in entry["sources"]:
            capabilities |= cited.get(source_id, set())
        result[item] = {
            "sources": sorted(entry["sources"]),
            "labels": sorted(entry["labels"]),
            "capabilities": sorted(capabilities),
        }
    return result


def main() -> int:
    """Regenerate the register files from the directive appendix."""
    root = Path.cwd()
    try:
        outputs = render_registers((root / "directive.txt").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"registers: {exc}", file=sys.stderr)
        return 1
    for path, text in outputs.items():
        (root / path).write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
