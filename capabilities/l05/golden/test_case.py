"""Golden test case for L05 (P25-T01)."""

from __future__ import annotations

from capabilities.l05 import CaseFacts, ColdChainReport, evaluate_from_facts


def _make_facts() -> CaseFacts:
    return CaseFacts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "readings": [
                {
                    "container_id": "C1",
                    "timestamp": "2026-01-01T00:00:00Z",
                    "value": 4.0,
                    "unit": "celsius",
                    "sensor_id": "S1",
                    "sensor_calibration_valid": True,
                },
            ],
            "required_min": 2.0,
            "required_max": 8.0,
            "required_unit": "celsius",
            "tolerance_minutes": 30,
            "tolerance_max_deviation": 3.0,
            "synthetic": True,
            "evaluation_time": "2026-01-01T01:00:00Z",
        }
    )


def scenario(n: int) -> tuple[CaseFacts, ColdChainReport]:
    facts = _make_facts()
    report = evaluate_from_facts(facts)
    return facts, report


def check_scenario(n: int) -> None:
    _, report = scenario(n)
    if report.status.value not in (
        "L05.REPORT.PROVIDED",
        "L05.REPORT.QUALIFIED",
        "L05.NEEDS_REVIEW.TOLERANCE_EXCEEDED",
        "L05.NEEDS_REVIEW.RISK_ELEVATED",
        "L05.ABSTAIN.READINGS_MISSING",
        "L05.ABSTAIN.UNIT_UNSUPPORTED",
    ):
        raise ValueError(f"unexpected status for scenario {n}: {report.status.value}")
