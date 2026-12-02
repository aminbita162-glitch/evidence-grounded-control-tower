"""Register K16 against the probabilistic outputs of a case."""

from __future__ import annotations

from collections.abc import Sequence

from capabilities.k16 import ConfidenceReport, MonitoringRecord, ProbabilisticOutput, evaluate
from kernel.hashing import domain_hash

CAPABILITY_ID = "K16"


def register(
    outputs: Sequence[ProbabilisticOutput] | None,
    *,
    monitoring: Sequence[MonitoringRecord] | None = None,
    data_origin: str = "SYNTHETIC",
) -> tuple[ConfidenceReport, dict[str, object]]:
    report = evaluate(outputs, monitoring=monitoring, data_origin=data_origin)
    record = {
        "capability_id": CAPABILITY_ID,
        "output_hash": domain_hash("ctc/payload/v1", report.view("reviewer")),
        "output_count": len(outputs) if outputs else 0,
    }
    return report, record
