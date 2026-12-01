"""Run recorded K07 release scenarios through the registered evaluator."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import cast

import pytest

from capabilities.k07 import ReleaseSchedule, ReleaseTemplate
from capabilities.k07.registration import INPUT, register, synthetic_pack

ROOT = Path(__file__).resolve().parents[3]
PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k07" / "packs" / name).read_text(encoding="utf-8")
)
TIGHT_PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k07" / "packs" / "workflow_tight.json").read_text()
)
SECONDARY_PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k07" / "packs" / "workflow_secondary.json").read_text()
)


def scenario(number: int) -> tuple[dict[str, object], ReleaseSchedule, dict[str, object]]:
    """Load and evaluate one K07 scenario."""
    record = json.loads(
        (ROOT / f"data/scenarios/k07/K07-S{number:02}.json").read_text(encoding="utf-8")
    )
    inputs = dict(record["inputs"])
    inputs.pop("evaluation_time", None)
    facts = INPUT.validate_python(inputs)
    pack: ReleaseTemplate | None = PACK
    if number == 5:
        pack = TIGHT_PACK
    elif number == 8:
        pack = None
    elif number == 11:
        pack = SECONDARY_PACK if False else PACK  # S11 uses standard pack
    report, evidence = register(
        facts,
        datetime(2000, 1, 7, tzinfo=__import__("datetime").timezone.utc),
        pack if pack is not None else None,
    )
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
@pytest.mark.parametrize("number", range(1, 12), ids=[f"K07-S{i:02}" for i in range(1, 12)])
def test_recorded_release_scenario(number: int) -> None:
    """Run each K07 scenario through the evaluator."""
    check_scenario(number)
