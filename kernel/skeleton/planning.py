"""Typed ports for the release-planning stages (K06, K11, K07)."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime

from kernel.hashing import domain_hash

PLANNING_IDS = ("K06", "K11", "K07")


@dataclass(frozen=True, slots=True)
class CasePlan:
    tenant_id: str
    case_id: str
    revision: str
    inputs: Mapping[str, Mapping[str, object]]
    data_origin: str

    def input_for(self, capability: str) -> dict[str, object] | None:
        """Resolve consumed inputs within the same case and version."""
        values = self.inputs.get(capability)
        if values is None:
            return None
        payload = dict(values)
        payload["synthetic"] = self.data_origin == "SYNTHETIC"
        return payload

    def version(self, capability: str) -> str:
        """Bind staleness to the case revision and consumed inputs."""
        return domain_hash(
            "ctc/payload/v1",
            [self.revision, self.input_for(capability)],
        )


@dataclass(frozen=True, slots=True)
class PlanningResult:
    status: str
    report: dict[str, object]
    evidence: dict[str, object]
    view: str
    reasons: tuple[str, ...] = ()


type PlanningStep = Callable[[Mapping[str, object], datetime], PlanningResult]
type PlanningSource = Callable[[str, str], CasePlan | None]


def run_planning(
    case: CasePlan,
    steps: Mapping[str, PlanningStep],
    at: datetime,
) -> dict[str, PlanningResult]:
    """Walk the planning steps in dependency order."""
    results: dict[str, PlanningResult] = {}
    for capability in PLANNING_IDS:
        payload = case.input_for(capability)
        if payload is not None:
            results[capability] = steps[capability](payload, at)
    return results
