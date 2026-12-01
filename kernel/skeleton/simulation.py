"""Typed ports for the regulation change and simulation stages (P18-T06, P22-T06)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal

from capabilities.f04 import Shock, SimulationReport
from capabilities.f04 import evaluate as run_f04
from capabilities.f05 import Constraints as F05Constraints
from capabilities.f05 import DisruptionEvent as F05Event
from capabilities.f05 import NetworkPack as F05NetworkPack
from capabilities.f05 import ReplanReport as F05Report
from capabilities.f05 import evaluate as run_f05
from capabilities.k10 import CaseEvaluation, ChangeNotice, PackVersion
from capabilities.k10 import evaluate as run_k10
from capabilities.k20 import ResilienceReport as K20Report
from capabilities.k20 import ScenarioLibrary as K20Library
from capabilities.k20 import evaluate as run_k20
from kernel.decision import FactEntry

SIMULATION_IDS = ("K10", "F04", "F05", "K20")


@dataclass(frozen=True, slots=True)
class SimulationStep:
    """A single simulation or radar step in the skeleton."""

    capability: Literal["K10", "F04", "F05", "K20"]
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
    f05_event: F05Event | None = None
    f05_pack: F05NetworkPack | None = None
    f05_constraints: F05Constraints | None = None
    f05_origin: str = "PORT-A"
    f05_destination: str = "DEPOT-1"
    k20_library: K20Library | None = None
    k20_cases: list[dict[str, object]] = field(default_factory=list)
    k20_pack_node_ids: list[str] = field(default_factory=list)
    k20_pack_leg_ids: list[str] = field(default_factory=list)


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
    recorded VERIFIED facts only. F05 proposes verified alternative plans.
    K20 shows how much of a tenant's open business is exposed. All are
    advisory report steps that never become a Decision.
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
        elif cap_id == "F05" and case.f05_event is not None and case.f05_pack is not None:
            constraints = case.f05_constraints or F05Constraints()
            f05_report: F05Report = run_f05(
                case.f05_event,
                case.f05_pack,
                case.f05_origin,
                case.f05_destination,
                constraints,
            )
            results[cap_id] = SimulationResult(
                capability=cap_id,
                outcome=f05_report.status.value,
                reason_codes=[f05_report.status.value],
                evidence={
                    "result_hash": f05_report.result_hash,
                    "num_plans": len(f05_report.plans),
                    "status": f05_report.status.value,
                },
            )
        elif cap_id == "K20" and case.k20_library is not None:
            k20_report: K20Report = run_k20(
                case.k20_library,
                case.k20_cases,
                pack_node_ids=case.k20_pack_node_ids or None,
                pack_leg_ids=case.k20_pack_leg_ids or None,
            )
            results[cap_id] = SimulationResult(
                capability=cap_id,
                outcome=k20_report.status.value,
                reason_codes=[k20_report.status.value],
                evidence={
                    "result_hash": k20_report.result_hash,
                    "num_exposures": len(k20_report.exposures),
                    "status": k20_report.status.value,
                },
            )
    return results
