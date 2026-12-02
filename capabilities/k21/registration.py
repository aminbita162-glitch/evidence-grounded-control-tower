"""Register K21 against the verified facts and SYNTHETIC packs of a case."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import datetime

from capabilities.k21 import (
    Calibration,
    IndicatorPack,
    JurisdictionList,
    RedFlagReport,
    evaluate,
)
from kernel.decision import FactEntry
from kernel.hashing import domain_hash

CAPABILITY_ID = "K21"


@dataclass(frozen=True, slots=True)
class RedFlagJudge:
    pack: IndicatorPack
    jurisdiction: JurisdictionList
    calibration: Calibration | None
    history: Sequence[dict[str, object]] = ()

    def run(
        self, facts: Sequence[FactEntry], at: datetime, origin: str
    ) -> tuple[RedFlagReport, dict[str, object]]:
        return register(self, facts, at, origin)


def register(
    judge: RedFlagJudge | None,
    facts: Sequence[FactEntry],
    at: datetime,
    origin: str,
) -> tuple[RedFlagReport, dict[str, object]]:
    if judge is not None:
        report = evaluate(
            facts,
            at=at,
            pack=judge.pack,
            jurisdiction=judge.jurisdiction,
            calibration=judge.calibration,
            history=judge.history,
            case_features={},
            data_origin=origin,
        )
    else:
        report = evaluate(
            facts,
            at=at,
            pack=None,
            jurisdiction=None,
            calibration=None,
            history=None,
            case_features=None,
            data_origin=origin,
        )
    record = _evidence_record(facts, at, report)
    return report, record


def _evidence_record(
    facts: Sequence[FactEntry], at: datetime, report: RedFlagReport
) -> dict[str, object]:
    return {
        "capability_id": CAPABILITY_ID,
        "evaluated_at": at.isoformat(),
        "input_hash": domain_hash(
            "ctc/payload/v1", [asdict(f) if hasattr(f, "__dict__") else str(f) for f in facts]
        ),
        "output_hash": domain_hash("ctc/payload/v1", report.view("reviewer")),
        "indicator_ids": [i.indicator_id for i in report.indicators],
        "fact_ids": [f.key for f in facts if f.status == "VERIFIED"],
    }
