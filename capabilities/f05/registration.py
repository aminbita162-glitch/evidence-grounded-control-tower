"""Registration for F05 — Disruption Replan."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import datetime

from capabilities.f05 import (
    Constraints,
    DisruptionEvent,
    NetworkPack,
    ReplanReport,
    evaluate,
    load_network_pack_from_dict,
)
from kernel.hashing import domain_hash

CAPABILITY_ID = "F05"
_DOMAIN = "ctc/payload/v1"


def synthetic_pack(read: Callable[[str], str]) -> NetworkPack:
    """Load the synthetic Network Pack from a file reader callable."""
    raw: object = json.loads(read("network_pack.json"))
    if not isinstance(raw, dict):
        raise ValueError("network pack must be a JSON object")
    return load_network_pack_from_dict(raw)


def register(
    event: DisruptionEvent,
    pack: NetworkPack,
    origin: str,
    destination: str,
    constraints: Constraints,
    at: datetime,
    *,
    start_day: int = 0,
    f03_free_expiry_day: int = 9999,
    f03_clock_available: bool = True,
) -> tuple[ReplanReport, dict[str, object]]:
    """Evaluate and return the report plus evidence record."""
    report = evaluate(
        event,
        pack,
        origin,
        destination,
        constraints,
        start_day=start_day,
        f03_free_expiry_day=f03_free_expiry_day,
        f03_clock_available=f03_clock_available,
    )
    evidence: dict[str, object] = {
        "capability_id": CAPABILITY_ID,
        "evaluation_time": at.isoformat(),
        "output_hash": domain_hash(_DOMAIN, report.result_hash),
        "label": report.label,
        "status": report.status.value,
        "event_kind": report.event.kind.value,
        "pack_id": pack.pack_id,
        "pack_version": pack.version,
        "num_plans": len(report.plans),
    }
    return report, evidence
