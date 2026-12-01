"""Run recorded K11 permit scenarios through the registered evaluator."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import cast

import pytest

from capabilities.k11 import PermitSchedule
from capabilities.k11.registration import INPUT, register, synthetic_pack

ROOT = Path(__file__).resolve().parents[3]
PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k11" / "packs" / name).read_text(encoding="utf-8")
)
CYCLE_PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k11" / "packs" / "process_cycle.json").read_text()
)
SECONDARY_PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k11" / "packs" / "process_secondary.json").read_text()
)


def scenario(number: int) -> tuple[dict[str, object], PermitSchedule, dict[str, object]]:
    """Load and evaluate one K11 scenario."""
    record = json.loads(
        (ROOT / f"data/scenarios/k11/K11-S{number:02}.json").read_text(encoding="utf-8")
    )
    inputs = dict(record["inputs"])
    at = datetime.fromisoformat(inputs.pop("evaluation_time"))
    facts = INPUT.validate_python(inputs)
    pack = PACK
    if number == 9:
        pack = CYCLE_PACK
    elif number == 11:
        pack = SECONDARY_PACK
    report, evidence = register(facts, at, pack)
    return cast(dict[str, object], record), report, evidence


def check_scenario(number: int) -> None:
    """Assert the scenario outcome matches the recorded expectation."""
    record, report, _ = scenario(number)
    expected_reasons = set(cast(list[str], record["reason_codes"]))
    if report.status.value not in expected_reasons:
        pytest.fail(
            f"unexpected status for {record['id']}:"
            f" got {report.status.value}, expected one of {expected_reasons}"
        )


@pytest.mark.fast
@pytest.mark.parametrize("number", range(1, 13), ids=[f"K11-S{i:02}" for i in range(1, 13)])
def test_recorded_permit_scenario(number: int) -> None:
    """Run each K11 scenario through the evaluator."""
    check_scenario(number)
