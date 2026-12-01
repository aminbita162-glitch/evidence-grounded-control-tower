"""Golden test case for K20 (P22-T04)."""

from __future__ import annotations

from capabilities.k20 import (
    DisruptionScenario,
    ResilienceReport,
    ScenarioKind,
    ScenarioLibrary,
    evaluate,
)


def _make_library() -> ScenarioLibrary:
    """Build a small scenario library for the golden test."""
    return ScenarioLibrary(
        library_id="SYN-K20-LIB",
        version="1.0.0",
        scenarios=(
            DisruptionScenario(
                scenario_id="K20-S01",
                kind=ScenarioKind.ROUTE_CLOSED,
                affected_node="PORT-B",
                description="Port B closed 5 days",
            ),
        ),
        label="SYNTHETIC",
    )


def scenario(n: int) -> tuple[ScenarioLibrary, list[dict[str, object]], ResilienceReport]:
    """Return a scenario tuple for testing."""
    library = _make_library()
    cases: list[dict[str, object]] = [
        {
            "case_id": f"CASE-{n}",
            "route_nodes": ["PORT-A", "PORT-B", "DEPOT-1"],
            "route_legs": ["L1", "L3"],
            "projected_value": "1000",
            "f03_charge_per_day": "50",
        }
    ]
    report = evaluate(library, cases, pack_node_ids=["PORT-A", "PORT-B", "DEPOT-1"])
    return library, cases, report


def check_scenario(n: int) -> None:
    """Check that a scenario gives the expected outcome."""
    _, _, report = scenario(n)
    if report.status.value not in (
        "K20.REPORT.PROVIDED",
        "K20.REPORT.INDICATIVE",
        "K20.REPORT.PARTIAL",
    ):
        raise ValueError(f"unexpected status for scenario {n}: {report.status.value}")
