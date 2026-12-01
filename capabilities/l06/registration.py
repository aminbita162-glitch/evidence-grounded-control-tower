"""Registration for l06 — Duty Cash-Flow & Instalment Planner."""

from __future__ import annotations

from collections.abc import Callable

from pydantic import TypeAdapter

from capabilities.l06 import CaseFacts, CashFlowPlan, evaluate_from_facts

CAPABILITY_ID = "L06"
INPUT = TypeAdapter(CaseFacts)
OUTPUT = TypeAdapter(CashFlowPlan)


def synthetic_pack(read: Callable[[str], str]) -> dict[str, object]:
    return {"label": "SYNTHETIC"}


def register(
    facts: CaseFacts, at: object, pack: dict[str, object] | None
) -> tuple[CashFlowPlan, dict[str, object]]:
    report = evaluate_from_facts(facts)
    evidence: dict[str, object] = {
        "capability_id": CAPABILITY_ID,
        "status": report.status.value,
        "synthetic": facts.synthetic,
        "label": facts.label,
    }
    return report, evidence
