"""Registration for K08 — Truck and Slot Coordinator."""

from __future__ import annotations

from collections.abc import Callable

from pydantic import TypeAdapter

from capabilities.k08 import AssignmentReport, CaseFacts, evaluate_from_facts

CAPABILITY_ID = "K08"
INPUT = TypeAdapter(CaseFacts)
OUTPUT = TypeAdapter(AssignmentReport)
_DOMAIN = "ctc/payload/v1"


def synthetic_pack(read: Callable[[str], str]) -> dict[str, object]:
    return {"label": "SYNTHETIC"}


def register(
    facts: CaseFacts, at: object, pack: dict[str, object] | None
) -> tuple[AssignmentReport, dict[str, object]]:
    report = evaluate_from_facts(facts)
    evidence: dict[str, object] = {
        "capability_id": CAPABILITY_ID,
        "status": report.status.value,
        "synthetic": facts.synthetic,
        "label": facts.label,
    }
    return report, evidence
