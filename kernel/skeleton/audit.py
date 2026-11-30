"""Typed ports for the audit-readiness report steps (P20-T07).

Provides the typed port layer for K03, K04 and K22 report steps in the
walking skeleton.  The skeleton uses kernel contracts only; the pair tests
wire the actual capability implementations into these ports.

Spec: Part 6 §6.11; P20-T07.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

__all__ = ["AuditReport", "AuditStep", "AuditResult", "run_audit"]

AUDIT_CAPABILITY_IDS = ("K03", "K04", "K22")


@dataclass(frozen=True, slots=True)
class AuditReport:
    """A single audit-readiness report from K03, K04 or K22."""

    capability: str
    status: str
    summary: str


@dataclass(frozen=True, slots=True)
class AuditResult:
    """The result of running the audit-readiness report steps."""

    reports: dict[str, AuditReport] = field(default_factory=dict)
    output_hash: str = ""


type AuditStep = Callable[[dict[str, object]], AuditReport]


def run_audit(
    inputs: dict[str, object],
    steps: Mapping[str, AuditStep],
) -> AuditResult:
    """Run the three audit-readiness report steps in build order.

    Args:
        inputs: Shared inputs for the audit steps (scope, cases, criteria).
        steps: A mapping from capability ID to its audit step.

    Returns:
        An :class:`AuditResult` with one :class:`AuditReport` per capability.
    """
    reports: dict[str, AuditReport] = {}
    for cap_id in AUDIT_CAPABILITY_IDS:
        if cap_id in steps:
            reports[cap_id] = steps[cap_id](inputs)
    return AuditResult(reports=reports)
