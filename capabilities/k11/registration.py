"""Registration for K11 — Parallel Permit Scheduler."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from pydantic import TypeAdapter

from capabilities.k11 import CaseFacts, PermitProcessPack, PermitSchedule, evaluate
from kernel.hashing import domain_hash

CAPABILITY_ID = "K11"
INPUT = TypeAdapter(CaseFacts)
OUTPUT = TypeAdapter(PermitSchedule)
_DOMAIN = "ctc/payload/v1"


def synthetic_pack(read: Callable[[str], str]) -> PermitProcessPack:
    """Load the synthetic Permit Process Pack."""
    return PermitProcessPack.model_validate_json(read("process.json"))


def register(
    facts: CaseFacts, at: datetime, pack: PermitProcessPack | None
) -> tuple[PermitSchedule, dict[str, object]]:
    """Evaluate and return the schedule with evidence."""
    report = evaluate(facts, pack, at)
    evidence: dict[str, object] = {
        "capability_id": CAPABILITY_ID,
        "evaluation_time": at.isoformat(),
        "configuration_hash": domain_hash(_DOMAIN, pack.model_dump(mode="json") if pack else None),
        "input_hash": domain_hash(_DOMAIN, facts.model_dump(mode="json")),
        "output_hash": domain_hash(_DOMAIN, report.model_dump(mode="json")),
        "label": "SYNTHETIC" if facts.synthetic else "DERIVED",
        "pack_version": pack.version if pack else None,
        "pack_id": pack.pack_id if pack else None,
        "pack_label": pack.label if pack else None,
        "status": report.status.value,
    }
    return report, evidence
