"""Run recorded movement scenarios through the registered evaluator."""

import json
from datetime import datetime
from pathlib import Path
from typing import cast

import pytest

from capabilities.k13 import MovementReport
from capabilities.k13.registration import INPUT, register, synthetic_pack

ROOT = Path(__file__).resolve().parents[3]
PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities/k13/packs" / name).read_text(encoding="utf-8")
)


def scenario(number: int) -> tuple[dict[str, object], MovementReport, dict[str, object]]:
    record = json.loads(
        (ROOT / f"data/scenarios/k13/K13-S{number:02}.json").read_text(encoding="utf-8")
    )
    inputs = dict(record["inputs"])
    at = datetime.fromisoformat(inputs.pop("evaluation_time"))
    facts = INPUT.validate_python(inputs)
    report, evidence = register(facts, at, PACK)
    return cast(dict[str, object], record), report, evidence


def check_scenario(number: int) -> None:
    record, report, _ = scenario(number)
    if report.decision.name != record["outcome"]:
        pytest.fail(f"unexpected decision for {record['id']}")
    if not set(cast(list[str], record["reason_codes"])) <= set(report.reasons):
        pytest.fail(f"unexpected reasons for {record['id']}")


@pytest.mark.fast
@pytest.mark.parametrize("number", range(1, 18), ids=[f"K13-S{i:02}" for i in range(1, 18)])
def test_recorded_movement_scenario(number: int) -> None:
    check_scenario(number)
