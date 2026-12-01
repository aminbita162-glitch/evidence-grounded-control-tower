"""Typed ports for the trade terms, insurance, stock and quotations stage (L03, L04, L07, L09).

Spec: Part 5 <<P5-L03>>, <<P5-L04>>, <<P5-L07>>, <<P5-L09>>; P24-T10.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime

from kernel.hashing import domain_hash

TRADE_IDS = ("L03", "L04", "L07", "L09")


@dataclass(frozen=True, slots=True)
class CaseTrade:
    """Trade terms case context.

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
class TradeResult:
    """Result of a trade terms capability evaluation.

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


type TradeStep = Callable[[Mapping[str, object], datetime], TradeResult]
type TradeSource = Callable[[str, str], CaseTrade | None]


def run_trade(
    case: CaseTrade,
    steps: Mapping[str, TradeStep],
    at: datetime,
) -> dict[str, TradeResult]:
    """Walk the trade terms steps in dependency order.

    Args:
        case: The trade terms case context.
        steps: Capability-to-step mapping.
        at: The evaluation instant.

    Returns:
        A dict of capability-to-result for every capability that has an input.
    """
    results: dict[str, TradeResult] = {}
    for capability in TRADE_IDS:
        payload = case.input_for(capability)
        if payload is not None:
            results[capability] = steps[capability](payload, at)
    return results
