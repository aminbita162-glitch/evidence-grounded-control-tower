"""Golden test case for F04 (P18-T04)."""

from __future__ import annotations

from capabilities.f04 import Shock, ShockKind, SimulationReport, evaluate
from kernel.decision import FactEntry

EVAL = "2026-06-15T00:00:00Z"


def scenario(n: int) -> tuple[Shock, list[dict[str, object]], SimulationReport]:
    """Return a scenario tuple for testing."""
    shock = Shock(kind=ShockKind.AS_OF_DATE, alternative_date=EVAL)
    cases: list[dict[str, object]] = [{"case_id": f"SYN-CASE-{n}", "tenant_id": "SYN-TEN-0001"}]
    facts: dict[str, list[FactEntry]] = {f"SYN-CASE-{n}": []}
    report = evaluate(shock, cases, facts, EVAL)
    return shock, cases, report


def check_scenario(n: int) -> None:
    """Check that a scenario gives the expected outcome."""
    _, _, report = scenario(n)
    if report.label != "SIMULATED":
        raise ValueError(f"unexpected label for scenario {n}")
