"""Registration for K20 — Resilience Report."""

from __future__ import annotations

from datetime import datetime

from capabilities.k20 import (
    ResilienceReport,
    ScenarioLibrary,
    evaluate,
)
from kernel.hashing import domain_hash

CAPABILITY_ID = "K20"
_DOMAIN = "ctc/payload/v1"


def register(
    library: ScenarioLibrary,
    cases: list[dict[str, object]],
    at: datetime,
    *,
    pack_node_ids: list[str] | None = None,
    pack_leg_ids: list[str] | None = None,
) -> tuple[ResilienceReport, dict[str, object]]:
    """Evaluate and return the report plus evidence record."""
    report = evaluate(library, cases, pack_node_ids=pack_node_ids, pack_leg_ids=pack_leg_ids)
    evidence: dict[str, object] = {
        "capability_id": CAPABILITY_ID,
        "evaluation_time": at.isoformat(),
        "output_hash": domain_hash(_DOMAIN, report.result_hash),
        "label": report.label,
        "status": report.status.value,
        "num_scenarios": len(report.scenarios),
        "num_exposures": len(report.exposures),
    }
    return report, evidence
