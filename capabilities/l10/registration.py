"""Registration for l10 — Cost-to-Serve Ledger."""

from __future__ import annotations

from collections.abc import Callable

from pydantic import TypeAdapter

from capabilities.l10 import CaseFacts, CostToServeReport, evaluate_from_facts

CAPABILITY_ID = "L10"
INPUT = TypeAdapter(CaseFacts)
OUTPUT = TypeAdapter(CostToServeReport)


def synthetic_pack(read: Callable[[str], str]) -> dict[str, object]:
    return {"label": "SYNTHETIC"}


def register(
    facts: CaseFacts, at: object, pack: dict[str, object] | None
) -> tuple[CostToServeReport, dict[str, object]]:
    report = evaluate_from_facts(facts)
    evidence: dict[str, object] = {
        "capability_id": CAPABILITY_ID,
        "status": report.status.value,
        "synthetic": facts.synthetic,
        "label": facts.label,
    }
    return report, evidence
