"""Release record and owner decision packet (P32-T06).

``python -m tools.release.record --collect`` copies the artifact facts of the
last ``gate release-build`` (manifest and checksums under ``dist/release/``)
to ``docs/release/artifacts.json``. ``python -m tools.release.record`` renders
``docs/release/RELEASE-1.0.0.md`` and ``docs/release/owner-decisions.md`` from
committed facts only: the project version, the run parameters, the generated
files under ``docs/release/``, the registers and the planned-work table.
``--check`` compares both documents with a fresh rendering. No exact date is
written; months only.
"""

from __future__ import annotations

import json
import re
import sys
import tomllib
from collections.abc import Sequence
from pathlib import Path

from tools.release import project_version, release_month, run_parameter, tag_authorized
from tools.release.registers import (
    load_decisions,
    load_verifications,
    risks_above_threshold,
    scenario_statuses,
    verification_impact,
)

__all__ = [
    "ARTIFACTS",
    "PACKET",
    "check",
    "collect_artifacts",
    "main",
    "packet_entries",
    "record_path",
    "render_packet",
    "render_record",
]

RELEASE_DIR = Path("docs") / "release"
ARTIFACTS = RELEASE_DIR / "artifacts.json"
PACKET = RELEASE_DIR / "owner-decisions.md"
_DIST = Path("dist") / "release"
_EXACT_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
_FORBIDDEN = ("recommend", "should ship", "compliant", "certified", "conformity with")


def record_path(root: Path) -> Path:
    """Return the path of the release record for the project version."""
    return RELEASE_DIR / f"RELEASE-{project_version(root)}.md"


def _json(root: Path, rel: Path) -> dict[str, object]:
    data = json.loads((root / rel).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{rel}: not an object")
    return data


def _dict(value: object) -> dict[str, object]:
    return value if isinstance(value, dict) else {}


def _list(value: object) -> list[object]:
    return value if isinstance(value, list) else []


def collect_artifacts(root: Path) -> dict[str, object]:
    """Copy the facts of the last local release build into ``artifacts.json``."""
    manifest = _json(root, _DIST / "release-manifest.json")
    sums = (root / _DIST / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    checksums = [{"sha256": line[:64], "name": line[66:]} for line in sums if line]
    facts: dict[str, object] = {
        "version": manifest["version"],
        "commit": manifest["commit"],
        "image_id": manifest["image_id"],
        "platform": manifest["platform"],
        "base_images": manifest["base_images"],
        "sbom_equals_lock": manifest["sbom_equals_lock"],
        "runtime_packages": manifest["runtime_packages"],
        "base_image_python_packages": manifest["base_image_python_packages"],
        "provenance": manifest["provenance"],
        "signing": manifest["signing"],
        "checksums": checksums,
    }
    target = root / ARTIFACTS
    target.write_text(json.dumps(facts, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return facts


def _parked(root: Path) -> list[str]:
    value = run_parameter(root, "PARKED phases for this release") or ""
    return re.findall(r"P\d{2}", value)


def _limits(root: Path) -> list[dict[str, object]]:
    data = tomllib.loads((root / "docs" / "planned-work.toml").read_text(encoding="utf-8"))
    rows = data.get("row", [])
    return [r for r in rows if isinstance(r, dict) and r.get("kind") == "LIMIT"]


def packet_entries(root: Path) -> list[dict[str, str]]:
    """Return every entry of the owner decision packet."""
    entries: list[dict[str, str]] = []
    for row in load_decisions(root):
        if row["status"] != "APPROVED":
            entries.append(
                {
                    "id": str(row["id"]),
                    "kind": "open owner decision",
                    "subject": str(row["title"]),
                    "consequence": "The behaviour that depends on this decision stays disabled.",
                    "default": "The item stays open and the dependent cases end in ABSTAIN.",
                    "link": "risk-management/registers/decisions.json",
                }
            )
    impact = verification_impact(root)
    for row in load_verifications(root):
        if row["status"] == "VERIFIED":
            continue
        item = str(row["id"])
        affected = impact.get(item, {"labels": [], "capabilities": []})
        labels = ", ".join(affected["labels"]) or "no registered datum"
        capabilities = ", ".join(affected["capabilities"]) or "none recorded"
        entries.append(
            {
                "id": item,
                "kind": "open verification item",
                "subject": f"{row['title']} (labels: {labels}; capabilities: {capabilities})",
                "consequence": "Data that depend on it keep the label UNVERIFIED.",
                "default": "The item stays UNVERIFIED and its data cannot support an ALLOW.",
                "link": "risk-management/registers/verifications.json",
            }
        )
    for risk in risks_above_threshold(root):
        status = "accepted" if risk["accepted"] else "awaiting acceptance"
        entries.append(
            {
                "id": str(risk["id"]),
                "kind": f"risk above the register threshold ({status})",
                "subject": f"{risk['title']} (residual score {risk['score']})",
                "consequence": "The risk is carried into operation at its residual score.",
                "default": "Without an acceptance record the risk counts as unaccepted.",
                "link": "risk-management/reports/residual-risk.md",
            }
        )
    for capability, status in scenario_statuses(root).items():
        if status in ("UNREVIEWED", "CHANGED_SINCE_REVIEW"):
            entries.append(
                {
                    "id": capability,
                    "kind": f"DEC capability with scenarios {status}",
                    "subject": "Expected scenario outcomes are not independently reviewed.",
                    "consequence": "The expected outcomes rest on the build alone.",
                    "default": ("The claim of independently reviewed expected outcomes stays out."),
                    "link": f"data/scenarios/{capability.lower()}/",
                }
            )
    audit = _json(root, RELEASE_DIR / "audit-pass.json")
    if int(str(audit.get("security_findings", 0))):
        entries.append(
            {
                "id": "AUDIT",
                "kind": "audit findings",
                "subject": "Security audit findings are listed in the register.",
                "consequence": "Accepted findings remain in the product.",
                "default": "A finding without an owner decision counts as awaiting acceptance.",
                "link": "docs/audits/security-audit-register.json",
            }
        )
    tag = "authorized" if tag_authorized(root) else "not authorized"
    entries.append(
        {
            "id": "TAG",
            "kind": "owner authorization",
            "subject": f"Release tag v{project_version(root)}; the run parameters say: tag {tag}.",
            "consequence": "Without the tag the release workflow builds no release artifacts.",
            "default": "No tag exists and no release is published.",
            "link": "docs/decisions/run-parameters.md",
        }
    )
    entries.append(
        {
            "id": "DEPLOY",
            "kind": "owner authorization",
            "subject": "Deployment of the candidate to any environment.",
            "consequence": "The candidate runs in the local drill bundle.",
            "default": "Nothing is deployed.",
            "link": "docs/release/drills.json",
        }
    )
    return entries


def render_packet(root: Path) -> str:
    """Render ``owner-decisions.md``."""
    version = project_version(root)
    lines = [
        f"# Owner decision packet for release {version}",
        "",
        f"Release month: {release_month(root)}. Generated by `python -m tools.release.record`"
        " from the registers and the release facts. Do not edit by hand.",
        "",
        "Each entry names its record, the consequence of the open item and the safe default"
        " that applies if the owner does nothing. The packet makes no statement about whether"
        " to release.",
        "",
        "| id | kind | subject | consequence | safe default | record |",
        "|---|---|---|---|---|---|",
    ]
    for e in packet_entries(root):
        cells = [e["id"], e["kind"], e["subject"], e["consequence"], e["default"], e["link"]]
        lines.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
    lines += [
        "",
        "## Owner checks for the tag",
        "",
        f"- Create the annotated tag v{version} on the merge commit, without any signature or"
        " attribution line, if the tag is authorized.",
        "- Verify that the release workflow attached the image archive, the SBOM, the release"
        " manifest and SHA256SUMS to the draft release.",
        "- Verify the attached SHA256SUMS against the downloaded artifacts.",
        "",
    ]
    return "\n".join(lines)


def render_record(root: Path) -> str:
    """Render the release record."""
    version = project_version(root)
    artifacts = _json(root, ARTIFACTS)
    gates = _json(root, RELEASE_DIR / "gate-table.json")
    audit = _json(root, RELEASE_DIR / "audit-pass.json")
    drills = _json(root, RELEASE_DIR / "drills.json")
    if artifacts["version"] != version or drills["version"] != version:
        raise ValueError("release facts belong to another version")
    lines = [
        f"# Release record {version}",
        "",
        f"Version {version}, {release_month(root)}. Generated by `python -m tools.release.record`"
        " from committed facts. Do not edit by hand.",
        "",
        "## Artifacts",
        "",
        f"Image `{artifacts['image_id']}` for {artifacts['platform']}, built from commit"
        f" `{artifacts['commit']}` with the base images "
        + ", ".join(f"`{b}`" for b in _list(artifacts["base_images"]))
        + ".",
        "",
        "| artifact | SHA-256 |",
        "|---|---|",
    ]
    for item in _list(artifacts["checksums"]):
        row = _dict(item)
        lines.append(f"| {row.get('name')} | `{row.get('sha256')}` |")
    sbom = "equals" if artifacts["sbom_equals_lock"] is True else "does not equal"
    lines += [
        "",
        f"The SBOM {sbom} the lock file: {artifacts['runtime_packages']} packages in the"
        " application runtime; packages of the base image: "
        + (", ".join(str(p) for p in _list(artifacts["base_image_python_packages"])) or "none")
        + ".",
        f"Provenance: {artifacts['provenance']}. Signing: {artifacts['signing']}.",
        "",
        "## Gate table",
        "",
        f"Set `{gates['set']}`: "
        + f"{sum(1 for g in _list(gates['gates']) if _dict(g).get('exit_code') == 0)} of"
        f" {len(_list(gates['gates']))} gates exited 0.",
        "",
        "| gate | cadence | active since | exit |",
        "|---|---|---|---|",
    ]
    for item in _list(gates["gates"]):
        row = _dict(item)
        lines.append(
            f"| {row.get('gate')} | {row.get('cadence')} | {row.get('activates_in')}"
            f" | {row.get('exit_code')} |"
        )
    stale = _list(audit["stale_data"])
    lines += [
        "",
        "## Audit status",
        "",
        f"Production tree hash `{audit['tree_hash']}`; binding to the P29 and P30 audit stamps:"
        f" {'holds' if audit['binding_ok'] else 'fails'}. Rerun of the audit tools:"
        f" {'no difference in findings' if audit['comparison_ok'] else 'differences found'}"
        f" ({audit['security_findings']} security findings,"
        f" {audit['conformance_items']} conformance items).",
        "",
        f"Freshness against {audit['release_month']}: {audit['sources_checked']} sources checked,"
        f" {len(stale)} past their maximum age.",
    ]
    for item in stale:
        row = _dict(item)
        lines.append(
            f"- {row.get('source_id')}: retrieved {row.get('retrieved_month')}, maximum age"
            f" {row.get('max_age_months')} months; it cannot support an ALLOW."
        )
    lines += [
        "",
        "Residual risks: [residual-risk report](../../risk-management/reports/residual-risk.md);"
        f" {len(risks_above_threshold(root))} risks at or above the register threshold.",
        "",
        "## Drills on the candidate",
        "",
    ]
    restore, exit_ = _dict(drills["restore"]), _dict(drills["exit"])
    objectives = _dict(drills["objectives"])
    lines += [
        f"Candidate `{drills['candidate']}`, previous `{drills['previous']}`; no deployment.",
        "",
        "| drill | measurement | objective |",
        "|---|---|---|",
        f"| restore | recovery point {restore.get('recovery_point_seconds')} s"
        f" | {objectives.get('recovery_point_seconds')} s |",
        f"| restore | recovery time {restore.get('recovery_time_seconds')} s"
        f" | {objectives.get('recovery_time_seconds')} s |",
        f"| exit | elapsed {exit_.get('elapsed_seconds')} s"
        f" | {objectives.get('exit_elapsed_seconds')} s |",
    ]
    for name, item in sorted(_dict(drills["canary"]).items()):
        row = _dict(item)
        lines.append(
            f"| canary {name} | {row.get('decision')} ({row.get('reason')})"
            " | active digest as expected |"
        )
    statuses = scenario_statuses(root)
    lines += [
        "",
        "## Open verification items",
        "",
        "| id | status | labels affected |",
        "|---|---|---|",
    ]
    impact = verification_impact(root)
    for row in load_verifications(root):
        if row["status"] != "VERIFIED":
            labels = ", ".join(impact.get(str(row["id"]), {}).get("labels", [])) or "none recorded"
            lines.append(f"| {row['id']} | {row['status']} | {labels} |")
    lines += ["", "## Known limits", ""]
    for limit in _limits(root):
        lines.append(f"- {limit.get('id')}: {limit.get('sentence')} ({limit.get('register_id')})")
    lines += [
        "",
        "## Scenario review status of DEC capabilities",
        "",
        "| capability | status |",
        "|---|---|",
        *(f"| {cap} | {status} |" for cap, status in statuses.items()),
        "",
        "## Phases",
        "",
        "Made without the PARKED phases: " + (", ".join(_parked(root)) or "none") + ".",
        "",
        "Owner decisions: [owner-decisions.md](owner-decisions.md).",
        "",
    ]
    return "\n".join(lines)


def check(root: Path) -> list[str]:
    """Return the problems of the committed record and packet."""
    errors: list[str] = []
    for rel, text in ((record_path(root), render_record(root)), (PACKET, render_packet(root))):
        path = root / rel
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            errors.append(f"stale generated file: {rel}")
        if _EXACT_DATE.search(text):
            errors.append(f"exact date in {rel}")
        lowered = text.lower()
        errors += [f"forbidden wording {w!r} in {rel}" for w in _FORBIDDEN if w in lowered]
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    """Collect, render or check the release record and the owner decision packet."""
    args = list(sys.argv[1:] if argv is None else argv)
    root = Path.cwd()
    try:
        if "--collect" in args:
            collect_artifacts(root)
        if "--check" in args:
            errors = check(root)
            for error in errors:
                print(f"release-record: {error}", file=sys.stderr)
            return 1 if errors else 0
        (root / record_path(root)).write_text(render_record(root), encoding="utf-8")
        (root / PACKET).write_text(render_packet(root), encoding="utf-8")
    except (OSError, KeyError, ValueError) as exc:
        print(f"release-record: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
