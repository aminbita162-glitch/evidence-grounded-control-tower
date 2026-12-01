"""Registration for K12 — Essential-Goods Priority Advisor."""

from __future__ import annotations

from collections.abc import Callable

from pydantic import TypeAdapter

from capabilities.k12 import CaseFacts, PriorityAdvice, evaluate_from_facts

CAPABILITY_ID = "K12"
INPUT = TypeAdapter(CaseFacts)
OUTPUT = TypeAdapter(PriorityAdvice)
_DOMAIN = "ctc/payload/v1"


def synthetic_pack(read: Callable[[str], str]) -> dict[str, object]:
    return {"label": "SYNTHETIC"}


def register(
    facts: CaseFacts, at: object, pack: dict[str, object] | None
) -> tuple[PriorityAdvice, dict[str, object]]:
    report = evaluate_from_facts(facts, pack)
    evidence: dict[str, object] = {
        "capability_id": CAPABILITY_ID,
        "status": report.status.value,
        "synthetic": facts.synthetic,
        "label": facts.label,
    }
    return report, evidence
