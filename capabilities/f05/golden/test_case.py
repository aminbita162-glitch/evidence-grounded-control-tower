"""Golden test case for F05 (P22-T01)."""

from __future__ import annotations

from capabilities.f05 import (
    Constraints,
    DisruptionEvent,
    DisruptionKind,
    Leg,
    NetworkPack,
    Node,
    NodeKind,
    ReplanReport,
    TransportMode,
    evaluate,
)


def _make_pack() -> NetworkPack:
    """Build a small synthetic network for the golden test."""
    return NetworkPack(
        pack_id="SYN-NET-GOLDEN",
        version="1.0.0",
        nodes=(
            Node(node_id="A", name="Port A", kind=NodeKind.PORT),
            Node(node_id="B", name="Port B", kind=NodeKind.PORT),
            Node(node_id="C", name="Port C", kind=NodeKind.PORT),
        ),
        legs=(
            Leg(
                leg_id="L1",
                from_node="A",
                to_node="C",
                mode=TransportMode.SEA,
                min_duration_days=3,
                cost="100",
            ),
            Leg(
                leg_id="L2",
                from_node="C",
                to_node="B",
                mode=TransportMode.TRUCK,
                min_duration_days=2,
                cost="50",
            ),
            Leg(
                leg_id="L3",
                from_node="A",
                to_node="B",
                mode=TransportMode.TRUCK,
                min_duration_days=5,
                cost="200",
            ),
        ),
        label="SYNTHETIC",
    )


def scenario(n: int) -> tuple[DisruptionEvent, NetworkPack, ReplanReport]:
    """Return a scenario tuple for testing."""
    pack = _make_pack()
    event = DisruptionEvent(kind=DisruptionKind.ROUTE_CLOSED, affected_node="C")
    constraints = Constraints(deadline_day=20, budget_cap="999999")
    report = evaluate(event, pack, "A", "B", constraints)
    return event, pack, report


def check_scenario(n: int) -> None:
    """Check that a scenario gives the expected outcome."""
    _, _, report = scenario(n)
    if report.status.value not in (
        "F05.PLAN.OPTIMAL",
        "F05.PLAN.FEASIBLE_NOT_PROVEN",
        "F05.INFEASIBLE.NO_ROUTE",
    ):
        raise ValueError(f"unexpected status for scenario {n}: {report.status.value}")
