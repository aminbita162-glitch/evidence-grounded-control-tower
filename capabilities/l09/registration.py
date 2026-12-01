"""Registration for L09 — Quote Normalizer."""

from __future__ import annotations

from collections.abc import Callable

from pydantic import TypeAdapter

from capabilities.l09 import CaseFacts, QuoteComparison, evaluate_from_facts

CAPABILITY_ID = "L09"
INPUT = TypeAdapter(CaseFacts)
OUTPUT = TypeAdapter(QuoteComparison)
_DOMAIN = "ctc/payload/v1"


def synthetic_pack(read: Callable[[str], str]) -> dict[str, object]:
    return {"label": "SYNTHETIC"}


def register(
    facts: CaseFacts, at: object, pack: dict[str, object] | None
) -> tuple[QuoteComparison, dict[str, object]]:
    report = evaluate_from_facts(facts)
    evidence: dict[str, object] = {
        "capability_id": CAPABILITY_ID,
        "status": report.status.value,
        "synthetic": facts.synthetic,
        "label": facts.label,
    }
    return report, evidence
