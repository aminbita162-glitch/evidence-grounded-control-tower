"""Register F04 simulation reports and views."""

from __future__ import annotations

from dataclasses import asdict
from html import escape
from typing import cast

from capabilities.f04 import Shock, SimulationReport, evaluate
from kernel.decision import FactEntry
from kernel.hashing import domain_hash

CAPABILITY_ID = "F04"
_DOMAIN = "ctc/payload/v1"


def register(
    shock: Shock,
    cases: list[dict[str, object]],
    facts: dict[str, list[FactEntry]],
    at: str,
    baseline: dict[str, str] | None = None,
) -> tuple[SimulationReport, dict[str, object]]:
    """Evaluate and return the report plus evidence record."""
    report = evaluate(shock, cases, facts, at, baseline_outcomes=baseline)
    return report, {
        "capability_id": CAPABILITY_ID,
        "evaluation_time": at,
        "output_hash": domain_hash(_DOMAIN, report.result_hash),
        "label": "SIMULATED",
        "reason": report.reason.value,
        "shock_hash": report.shock_hash,
    }


def report_json(report: SimulationReport) -> dict[str, object]:
    """Serialize a simulation report to a JSON-serializable dict."""
    return cast(dict[str, object], asdict(report))


def render_report(report: SimulationReport) -> str:
    """Render the simulation report as an HTML summary."""
    return (
        "<section aria-label='F04'>"
        "<h2>Simulation <span class='banner'>SIMULATED</span></h2>"
        f"<p>Affected: {report.cases_affected}, "
        f"reason: {escape(report.reason.value)}</p>"
        "</section>"
    )
