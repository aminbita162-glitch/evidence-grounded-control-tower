"""Register K10 change notices, evidence and review views."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import date, datetime
from html import escape
from typing import cast

from capabilities.k10 import (
    CaseEvaluation,
    ChangeNotice,
    PackVersion,
    RuleEntry,
    evaluate,
)
from kernel.hashing import domain_hash

CAPABILITY_ID = "K10"
_DOMAIN = "ctc/payload/v1"


def _serialize_notice(notice: ChangeNotice) -> dict[str, object]:
    """Serialize a ChangeNotice to a JSON-serializable dict."""
    changes = [
        {
            "rule_id": c.rule_id,
            "kind": c.kind.value,
            "severity": c.severity.value,
            "effective_date": c.effective_date.isoformat(),
        }
        for c in notice.changes
    ]
    timeline = [
        {
            "rule_id": f.rule_id,
            "finding": f.finding.value,
            "date_range": [f.date_range[0].isoformat(), f.date_range[1].isoformat()]
            if f.date_range
            else None,
        }
        for f in notice.timeline_findings
    ]
    impacted = [
        {
            "case_id": c.case_id,
            "classification": c.classification.value,
            "relevant_date": c.relevant_date.isoformat() if c.relevant_date else None,
            "changes": [
                {
                    "rule_id": ch.rule_id,
                    "kind": ch.kind.value,
                    "severity": ch.severity.value,
                    "effective_date": ch.effective_date.isoformat(),
                }
                for ch in c.changes
            ],
            "proposals": [{"capability": p.capability, "reason": p.reason} for p in c.proposals],
        }
        for c in notice.impacted_cases
    ]
    return cast(
        dict[str, object],
        {
            "notice_id": notice.notice_id,
            "pack_id": notice.pack_id,
            "versions": notice.versions,
            "changes": changes,
            "timeline_findings": timeline,
            "impacted_cases": impacted,
            "reason": notice.reason.value,
            "diff_hash": notice.diff_hash,
            "impacted_hash": notice.impacted_hash,
        },
    )


def synthetic_pack(read: Callable[[str], str]) -> list[PackVersion]:
    """Load synthetic pack versions from JSON."""
    raw = json.loads(read("versions.json"))
    versions: list[PackVersion] = []
    for entry in raw:
        rules: dict[str, RuleEntry] = {}
        for r in entry.get("rules", []):
            rules[r["rule_id"]] = RuleEntry(
                rule_id=r["rule_id"],
                rule_hash=r["rule_hash"],
                valid_from=date.fromisoformat(r["valid_from"]),
                valid_to=date.fromisoformat(r["valid_to"]),
                source_id=r.get("source_id", "SYN-SRC-001"),
                label=r.get("label", "DERIVED"),
            )
        versions.append(
            PackVersion(
                pack_id=entry["pack_id"],
                version=entry["version"],
                rules=rules,
                valid_from=date.fromisoformat(entry["valid_from"]),
                valid_to=date.fromisoformat(entry["valid_to"]),
                source_id=entry.get("source_id", "SYN-SRC-001"),
                label=entry.get("label", "DERIVED"),
                maintainer_note=entry.get("maintainer_note", ""),
            )
        )
    return versions


def register(
    pack_id: str,
    versions: list[PackVersion],
    cases: list[CaseEvaluation],
    at: datetime,
) -> tuple[ChangeNotice, dict[str, object]]:
    """Evaluate and return the notice plus evidence record."""
    notice = evaluate(pack_id, versions, cases, at)
    notice_value = _serialize_notice(notice)
    return notice, {
        "capability_id": CAPABILITY_ID,
        "evaluation_time": at.isoformat(),
        "configuration_hash": domain_hash(_DOMAIN, [(v.pack_id, v.version) for v in versions]),
        "input_hash": domain_hash(_DOMAIN, [c.case_id for c in cases]),
        "output_hash": domain_hash(_DOMAIN, notice_value),
        "label": "SYNTHETIC",
        "diff_hash": notice.diff_hash,
        "impacted_hash": notice.impacted_hash,
        "reason": notice.reason.value,
    }


def report_json(notice: ChangeNotice) -> dict[str, object]:
    """Serialize a change notice to a JSON-serializable dict."""
    return _serialize_notice(notice)


def render_report(notice: ChangeNotice) -> str:
    """Render the change notice as an HTML summary."""
    rows = ""
    for change in notice.changes:
        rows += (
            f"<tr><td>{escape(change.rule_id)}</td>"
            f"<td>{escape(change.kind.value)}</td>"
            f"<td>{escape(change.severity.value)}</td>"
            f"<td>{escape(change.effective_date.isoformat())}</td></tr>"
        )
    return (
        f"<section aria-label='K10'>"
        f"<h2>Regulation Change Radar</h2>"
        f"<p>Pack: {escape(notice.pack_id)}, reason: {escape(notice.reason.value)}</p>"
        f"<table><tbody>{rows}</tbody></table>"
        f"</section>"
    )
