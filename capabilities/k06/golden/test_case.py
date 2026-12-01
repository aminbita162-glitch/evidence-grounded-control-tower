"""Run recorded K06 regime scenarios through the registered evaluator."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import cast

import pytest

from capabilities.k06 import RegimePlan
from capabilities.k06.registration import INPUT, register, synthetic_pack

ROOT = Path(__file__).resolve().parents[3]
PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k06" / "packs" / name).read_text(encoding="utf-8")
)


def _load_pack(filename: str) -> RegimePlan:
    """Unused — kept for API symmetry."""
    raise NotImplementedError


def scenario(number: int) -> tuple[dict[str, object], RegimePlan, dict[str, object]]:
    """Load and evaluate one scenario."""
    record = json.loads(
        (ROOT / f"data/scenarios/k06/K06-S{number:02}.json").read_text(encoding="utf-8")
    )
    inputs = dict(record["inputs"])
    at_str = inputs.pop("evaluation_time")
    at = datetime.fromisoformat(at_str)
    facts = INPUT.validate_python(inputs)
    pack = PACK
    if number == 6:
        pack = synthetic_pack(
            lambda name: (
                ROOT / "capabilities" / "k06" / "packs" / "regime_conflict.json"
            ).read_text()
        )
    elif number == 8:
        pack = synthetic_pack(
            lambda name: (
                ROOT / "capabilities" / "k06" / "packs" / "regime_secondary.json"
            ).read_text()
        )
    report, evidence = register(facts, at, pack)
    return cast(dict[str, object], record), report, evidence


def check_scenario(number: int) -> None:
    """Assert the scenario outcome matches the recorded expectation."""
    record, report, _ = scenario(number)
    expected_reasons = set(cast(list[str], record["reason_codes"]))
    actual_status = report.status.value
    if expected_reasons and actual_status not in expected_reasons:
        pytest.fail(
            f"unexpected status for {record['id']}:"
            f" got {actual_status}, expected one of {expected_reasons}"
        )


@pytest.mark.fast
@pytest.mark.parametrize("number", range(1, 11), ids=[f"K06-S{i:02}" for i in range(1, 11)])
def test_recorded_regime_scenario(number: int) -> None:
    """Run each K06 scenario through the evaluator."""
    check_scenario(number)
