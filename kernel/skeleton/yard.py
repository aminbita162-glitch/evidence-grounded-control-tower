"""Typed ports for the yard and priority operations stages (K08, L08, K12)."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime

from kernel.hashing import domain_hash

YARD_IDS = ("K08", "L08", "K12")


@dataclass(frozen=True, slots=True)
class CaseYard:
    """Yard operations case context.

    Attributes:
        tenant_id: Tenant identifier.
        case_id: Case identifier.
        revision: Case revision hash.
        inputs: Capability-to-input mapping.
        data_origin: Data origin label (SYNTHETIC or TENANT).
    """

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
class YardResult:
    """Result of a yard capability evaluation.

    Attributes:
        status: The capability status string.
        report: The capability report dict.
        evidence: The evidence dict.
        view: The view string.
        reasons: The reason codes.
    """

    status: str
    report: dict[str, object]
    evidence: dict[str, object]
    view: str
    reasons: tuple[str, ...] = ()


type YardStep = Callable[[Mapping[str, object], datetime], YardResult]
type YardSource = Callable[[str, str], CaseYard | None]


def run_yard(
    case: CaseYard,
    steps: Mapping[str, YardStep],
    at: datetime,
) -> dict[str, YardResult]:
    """Walk the yard steps in dependency order.

    Args:
        case: The yard case context.
        steps: Capability-to-step mapping.
        at: The evaluation instant.

    Returns:
        A dict of capability-to-result for every capability that has an input.
    """
    results: dict[str, YardResult] = {}
    for capability in YARD_IDS:
        payload = case.input_for(capability)
        if payload is not None:
            results[capability] = steps[capability](payload, at)
    return results
