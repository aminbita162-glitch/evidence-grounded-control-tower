"""Run recorded credential scenarios through the registered evaluator."""

import json
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import cast

import pytest

from capabilities.k02 import CredentialReport, PlannedUse
from capabilities.k02.golden.test_credential_properties import PERMIT
from capabilities.k02.registration import INPUT, register, synthetic_pack
from capabilities.k02.watch import Register, evaluate_watch

ROOT = Path(__file__).resolve().parents[3]
PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities/k02/packs" / name).read_text(encoding="utf-8")
)


def scenario(number: int) -> tuple[dict[str, object], CredentialReport, dict[str, object]]:
    record = json.loads(
        (ROOT / f"data/scenarios/k02/K02-S{number:02}.json").read_text(encoding="utf-8")
    )
    inputs = dict(record["inputs"])
    at = datetime.fromisoformat(inputs.pop("evaluation_time"))
    facts = INPUT.validate_python(inputs)
    report, evidence = register(facts, at, PACK)
    if size := record.get("register_size"):
        credentials = tuple(
            PERMIT.model_copy(
                update={
                    "fact_id": f"permit-{i:03}",
                    "number": f"SYN-{i:03}",
                    "expires": at.date() + timedelta(days=i),
                }
            )
            for i in reversed(range(int(size)))
        )
        dependency = PlannedUse(
            tenant_id=facts.tenant_id,
            case_id=facts.case_id,
            credential_fact_id="permit-000",
            amount=Decimal(0),
            unit="each",
            open=True,
        )
        watch = evaluate_watch(Register(facts.tenant_id, credentials, (dependency,), True), at)
        if len(watch.items) != size or watch.items[0].case_ids != (facts.case_id,):
            pytest.fail("credential watchlist does not cover the recorded register")
        if list(watch.items) != sorted(watch.items, key=lambda item: item.expires):
            pytest.fail("watchlist is not in expiry order")
    return cast(dict[str, object], record), report, evidence


def check_scenario(number: int) -> None:
    record, report, _ = scenario(number)
    if report.decision.name != record["outcome"]:
        pytest.fail(f"unexpected decision for {record['id']}")
    if not set(cast(list[str], record["reason_codes"])) <= set(report.reasons):
        pytest.fail(f"unexpected reasons for {record['id']}")


@pytest.mark.fast
@pytest.mark.parametrize("number", range(1, 16), ids=[f"K02-S{i:02}" for i in range(1, 16)])
def test_recorded_credential_scenario(number: int) -> None:
    check_scenario(number)
