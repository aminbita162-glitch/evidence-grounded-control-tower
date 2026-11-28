"""Typed ports for the regulation change and simulation stages (P18-T06)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal

from capabilities.f04 import Shock, SimulationReport
from capabilities.f04 import evaluate as run_f04
from capabilities.k10 import CaseEvaluation, ChangeNotice, PackVersion
from capabilities.k10 import evaluate as run_k10
from kernel.decision import FactEntry

SIMULATION_IDS = ("K10", "F04")


@dataclass(frozen=True, slots=True)
class SimulationStep:
    """A single simulation or radar step in the skeleton."""

    capability: Literal["K10", "F04"]
    label: str = "SYNTHETIC"


@dataclass(frozen=True, slots=True)
class CaseSimulation:
    """Case inputs for the simulation steps."""

    tenant_id: str
    case_id: str
    pack_id: str = "SYN-K10-PACK"
    versions: list[PackVersion] = field(default_factory=list)
    cases: list[CaseEvaluation] = field(default_factory=list)
    facts: list[FactEntry] = field(default_factory=list)
    shock: Shock | None = None
    evaluation_time: str = "2026-06-15T00:00:00Z"


@dataclass(frozen=True, slots=True)
class SimulationResult:
    """Result of a simulation step."""

    capability: str
    outcome: str
    reason_codes: list[str]
    evidence: dict[str, object]


def run_simulation(
    case: CaseSimulation,
    steps: Mapping[str, SimulationStep],
    at: datetime,
) -> dict[str, SimulationResult]:
    """Run the simulation steps for a case and return results per capability.

    K10 changes no pack, no fact and no outcome. F04 runs the overlay on
    recorded VERIFIED facts only. Both are advisory report steps.
    """
    results: dict[str, SimulationResult] = {}
    for cap_id, _step in steps.items():
        if cap_id == "K10":
            notice: ChangeNotice = run_k10(case.pack_id, case.versions, case.cases, at)
            results[cap_id] = SimulationResult(
                capability=cap_id,
                outcome=notice.reason.value,
                reason_codes=[notice.reason.value],
                evidence={
                    "notice_id": notice.notice_id,
                    "diff_hash": notice.diff_hash,
                    "impacted_hash": notice.impacted_hash,
                    "impacted_count": len(notice.impacted_cases),
                },
            )
        elif cap_id == "F04" and case.shock is not None:
            report: SimulationReport = run_f04(
                case.shock,
                [{"case_id": c.case_id, "tenant_id": c.tenant_id} for c in case.cases],
                {c.case_id: case.facts for c in case.cases},
                case.evaluation_time,
            )
            results[cap_id] = SimulationResult(
                capability=cap_id,
                outcome=report.reason.value,
                reason_codes=[report.reason.value],
                evidence={
                    "shock_hash": report.shock_hash,
                    "result_hash": report.result_hash,
                    "cases_affected": report.cases_affected,
                },
            )
    return results
