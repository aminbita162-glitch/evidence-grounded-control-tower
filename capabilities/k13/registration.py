"""Register movement reports, evidence and review views."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from html import escape
from typing import cast

from pydantic import TypeAdapter

from capabilities.k13 import CaseFacts, Milestone, Movement, MovementPack, MovementReport, evaluate
from kernel.hashing import domain_hash

CAPABILITY_ID = "K13"
INPUT = TypeAdapter(CaseFacts)
OUTPUT = TypeAdapter(MovementReport)
_DOMAIN = "ctc/payload/v1"


def synthetic_pack(read: Callable[[str], str]) -> MovementPack:
    return MovementPack.model_validate_json(read("movements.json"))


def register(
    facts: CaseFacts, at: datetime, pack: MovementPack | None
) -> tuple[MovementReport, dict[str, object]]:
    report = evaluate(facts, pack, at)
    report_value = report_json(report)
    used_pack = pack if report.rule_version is not None else None
    return report, {
        "capability_id": CAPABILITY_ID,
        "evaluation_time": at.isoformat(),
        "configuration_hash": domain_hash(
            _DOMAIN, used_pack.model_dump(mode="json") if used_pack else None
        ),
        "input_hash": domain_hash(_DOMAIN, facts.model_dump(mode="json")),
        "output_hash": domain_hash(_DOMAIN, report_value),
        "label": "SYNTHETIC" if facts.synthetic else "DERIVED",
        "pack_version": report.rule_version,
        "rule_ids": sorted({row.rule_id for row in report.checks if row.rule_id}),
        "checks": report_value["checks"],
        "guarantee": report_value["guarantee"],
    }


def report_json(report: MovementReport) -> dict[str, object]:
    return cast(dict[str, object], OUTPUT.dump_python(report, mode="json"))


def _milestone(label: str, milestone: Milestone | None) -> str:
    if milestone is None:
        return ""
    value = milestone.instant.isoformat() if milestone.instant else milestone.day.isoformat()
    return f"<li>{label}: <time datetime='{escape(value)}'>{escape(value)}</time></li>"


def render_report(report: MovementReport) -> str:
    rows = []
    for check in report.checks:
        outcome = check.reason.decision.name
        marker = "✓" if outcome == "ALLOW" else "!"
        fact_ids = ", ".join(check.fact_ids)
        rows.append(
            f"<tr><th>{escape(check.check)}</th>"
            f"<td><span aria-hidden='true'>{marker}</span> {outcome}</td>"
            f"<td>{escape(check.reason.value)}</td><td>{escape(fact_ids)}</td></tr>"
        )

    timeline = _milestone("Departure", report.departure) + _milestone("Arrival", report.arrival)
    calculation = ""
    if report.guarantee is not None:
        result = report.guarantee
        steps = []
        for step in result.steps:
            product = (
                str(step.operand) if step.factor is None else f"{step.operand} × {step.factor}"
            )
            steps.append(
                f"<li>{escape(step.reference)}: {product} = {step.contribution}; "
                f"subtotal {step.subtotal} {escape(result.currency)}</li>"
            )
        timeline += (
            f"<li>Guarantee validity: {result.valid_from} to {result.valid_until}</li>"
            f"<li>Required coverage through {result.required_through}</li>"
        )
        calculation = (
            f"<h3>Guarantee calculation</h3><ol>{''.join(steps)}</ol>"
            f"<p>Required {result.required} {escape(result.currency)}. "
            f"Recorded {result.supplied} {escape(result.currency)}.</p>"
        )
    days = f"<h3>Timeline</h3><ol>{timeline}</ol>" if timeline else ""
    movement = "Unknown" if report.movement is None else report.movement.value
    if report.movement == Movement.NONE:
        movement = "Ordinary clearance"
    return (
        '<section id="k13" aria-labelledby="movement-title">'
        '<h2 id="movement-title">Bonded and transit checks</h2>'
        f"<p>{escape(movement)} · {report.decision.name}"
        f"{' · SYNTHETIC' if report.synthetic else ''}</p>"
        "<table><caption>Movement checklist</caption><thead><tr><th>Check</th>"
        "<th>Result</th><th>Reason</th><th>Recorded facts</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table>{days}{calculation}</section>"
    )
