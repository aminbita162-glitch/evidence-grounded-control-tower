"""Typed ports for the cold-chain, cash-flow and cost-ledger stages (P25-T08).

Exposes lightweight adapters for L05, L06 and L10 so the walking skeleton can
include them as report steps without importing capability internals.

Spec: Part 6 §6.11, §6.19; P25-T08.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from kernel.hashing import domain_hash

COLDCHAIN_IDS = ("L05", "L06", "L10")


@dataclass(frozen=True, slots=True)
class CaseColdChain:
    """Cold-chain case context.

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


@dataclass(frozen=True, slots=True)
class ColdChainResult:
    """One skeleton step result for L05, L06 or L10."""

    capability_id: str
    status: str
    label: str
    evidence: dict[str, object]


def run_coldchain(
    case: CaseColdChain,
    *,
    l05: Callable[[CaseColdChain], ColdChainResult] | None = None,
    l06: Callable[[CaseColdChain], ColdChainResult] | None = None,
    l10: Callable[[CaseColdChain], ColdChainResult] | None = None,
) -> tuple[ColdChainResult, ...]:
    """Run the cold-chain skeleton steps in build order."""
    steps: list[ColdChainResult] = []
    for _cap, runner in (("L05", l05), ("L06", l06), ("L10", l10)):
        if runner is not None:
            steps.append(runner(case))
    return tuple(steps)


def coldchain_evidence(
    case: CaseColdChain,
    results: tuple[ColdChainResult, ...],
) -> dict[str, object]:
    """Compute the hash-chain evidence for the skeleton steps."""
    payload: dict[str, object] = {
        "tenant_id": case.tenant_id,
        "case_id": case.case_id,
        "revision": case.revision,
        "steps": [
            {
                "capability_id": r.capability_id,
                "status": r.status,
                "label": r.label,
            }
            for r in results
        ],
    }
    return {
        "domain": "ctc/payload/v1",
        "hash": domain_hash("ctc/payload/v1", payload),
        "results": payload,
    }
