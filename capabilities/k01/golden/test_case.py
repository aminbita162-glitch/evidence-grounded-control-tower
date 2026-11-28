"""Run the recorded screening scenarios through the registered evaluator."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import cast

import pytest

from capabilities.k01.matching import ListPack
from capabilities.k01.registration import INPUT, ScreeningCatalog, register, synthetic_catalog
from capabilities.k01.rescreen import CaseScreening, rescreen
from capabilities.k01.screening import ScreeningEvaluation

ROOT = Path(__file__).resolve().parents[3]
_PACKS = ROOT / "capabilities/k01/packs"
_SCENARIOS = ROOT / "data/scenarios/k01"
CATALOG = synthetic_catalog(lambda name: (_PACKS / name).read_text(encoding="utf-8"))


def scenario(number: int) -> tuple[dict[str, object], ScreeningEvaluation]:
    record = json.loads((_SCENARIOS / f"K01-S{number:02}.json").read_text(encoding="utf-8"))
    inputs = dict(record["inputs"])
    at = datetime.fromisoformat(inputs.pop("evaluation_time"))
    facts = INPUT.validate_python(inputs)
    profile = CATALOG.profile
    packs = dict(CATALOG.packs)
    for pack_id, values in record.get("list_overrides", {}).items():
        packs[pack_id] = ListPack.model_validate(values)
    if record.get("require_ownership"):
        profile = profile.model_copy(update={"require_ownership": True})
    if script := record.get("drop_script_measurement"):
        profile = profile.model_copy(
            update={
                "measurements": tuple(row for row in profile.measurements if row.script != script)
            }
        )
    active = ScreeningCatalog.build(profile, packs)
    result, _ = register(facts, at, active)
    if data := record.get("activate_list"):
        changed = ListPack.model_validate(data)
        case = CaseScreening("synthetic-tenant", "synthetic-case", True, facts, result)
        batch = rescreen(
            case.tenant_id, (case,), profile, {**packs, changed.pack_id: changed}, changed, at
        )
        if not batch.updated[0].board_new_hit:
            pytest.fail("updated match missing on Board")
        result = batch.updated[0].current
    return cast(dict[str, object], record), result


def check_scenario(number: int) -> None:
    record, result = scenario(number)
    if result.report.decision.name != record["outcome"]:
        pytest.fail(f"unexpected decision for {record['id']}")
    if not set(cast(list[str], record["reason_codes"])) <= set(result.report.reasons):
        pytest.fail(f"missing reason for {record['id']}")


@pytest.mark.fast
@pytest.mark.parametrize("number", range(1, 23), ids=[f"K01-S{i:02}" for i in range(1, 23)])
def test_recorded_screening_scenario(number: int) -> None:
    check_scenario(number)
