"""Typed ports for the screening, credential and movement stages."""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime

from kernel.decision import FactEntry
from kernel.hashing import domain_hash
from kernel.types.decision import DecisionValue

COMPLIANCE_IDS = ("K01", "K02", "K13")


@dataclass(frozen=True, slots=True)
class CanonicalValue:
    key: str
    value: str | tuple[str, ...]
    status: str
    label: str
    references: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class CaseCompliance:
    tenant_id: str
    case_id: str
    revision: str
    origin: str
    inputs: Mapping[str, Mapping[str, object]]
    canonical: tuple[CanonicalValue, ...] = ()
    open: bool = True

    def with_intake(self, rows: Sequence[FactEntry], origin: str) -> CaseCompliance:
        values = []
        for row in rows:
            raw = json.loads(row.value)
            if isinstance(raw, str):
                values.append(CanonicalValue(row.key, raw, row.status, row.label))
            elif isinstance(raw, list) and all(isinstance(item, str) for item in raw):
                values.append(CanonicalValue(row.key, tuple(raw), row.status, row.label))
            else:
                raise ValueError("unexpected canonical intake value")
        return replace(self, canonical=tuple(values), origin=origin)

    def version(self, capability: str, configuration: str) -> str:
        canonical = [
            (row.key, row.value, row.status, row.label, row.references)
            for row in sorted(self.canonical, key=lambda value: value.key)
        ]
        upstream = self.inputs.get("K02") if capability == "K13" else None
        return domain_hash(
            "ctc/payload/v1",
            [
                self.revision,
                self.origin,
                self.open,
                canonical,
                self.inputs.get(capability),
                upstream,
                configuration,
            ],
        )


@dataclass(frozen=True, slots=True)
class ComplianceResult:
    outcome: DecisionValue
    reasons: tuple[str, ...]
    report: Mapping[str, object]
    evidence: Mapping[str, object]
    view: str
    authorizations: tuple[tuple[str, str], ...] = ()


type ComplianceSource = Callable[[str, str], CaseCompliance | None]
type ComplianceStep = Callable[
    [CaseCompliance, datetime, tuple[tuple[str, str], ...]], ComplianceResult
]


def run_compliance(
    case: CaseCompliance, steps: Mapping[str, ComplianceStep], at: datetime
) -> dict[str, ComplianceResult]:
    """Evaluate every required capability in dependency order."""
    results = {}
    authorizations: tuple[tuple[str, str], ...] = ()
    for capability in COMPLIANCE_IDS:
        result = steps[capability](case, at, authorizations)
        results[capability] = result
        if capability == "K02" and result.outcome == DecisionValue.ALLOW:
            authorizations = result.authorizations
    return results
