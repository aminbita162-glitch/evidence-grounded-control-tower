"""Registration for K07 — Release and DO Orchestrator."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from pydantic import TypeAdapter

from capabilities.k07 import CaseFacts, ReleaseSchedule, ReleaseTemplate, evaluate
from kernel.hashing import domain_hash

CAPABILITY_ID = "K07"
INPUT = TypeAdapter(CaseFacts)
OUTPUT = TypeAdapter(ReleaseSchedule)
_DOMAIN = "ctc/payload/v1"


def synthetic_pack(read: Callable[[str], str]) -> ReleaseTemplate:
    """Load the synthetic Release Workflow Template."""
    return ReleaseTemplate.model_validate_json(read("workflow.json"))


def register(
    facts: CaseFacts, at: datetime, template: ReleaseTemplate | None
) -> tuple[ReleaseSchedule, dict[str, object]]:
    """Evaluate and return the schedule with evidence."""
    report = evaluate(facts, template, at)
    evidence: dict[str, object] = {
        "capability_id": CAPABILITY_ID,
        "evaluation_time": at.isoformat(),
        "configuration_hash": domain_hash(
            _DOMAIN, template.model_dump(mode="json") if template else None
        ),
        "input_hash": domain_hash(_DOMAIN, facts.model_dump(mode="json")),
        "output_hash": domain_hash(_DOMAIN, report.model_dump(mode="json")),
        "label": "SYNTHETIC" if facts.synthetic else "DERIVED",
        "pack_version": template.version if template else None,
        "pack_id": template.template_id if template else None,
        "pack_label": template.label if template else None,
        "status": report.status.value,
    }
    return report, evidence
