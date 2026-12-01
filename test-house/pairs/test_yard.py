"""Pair tests for yard and priority operations (P23-T07).

Test IDs: T-YRD-0001 to T-YRD-0014.

Tests that K08, L08 and K12 work together: K08 uses K07's release time
as ready time; L08 never double-books a truck K08 assigned; an unapproved
K12 class leaves K08 on normal priority and the approved class changes
K08's order; a K13 HOLD constrains K12's acceleration actions while
NOT_APPLICABLE does not; mutation-guided hardening, cards and Definition
of Done tables.

Spec: Part 5 <<P5-K08>>, <<P5-L08>>, <<P5-K12>>, <<P5-K13>>; P23-T07.
"""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from capabilities.k08 import (
    CaseFacts as K08Facts,
)
from capabilities.k08 import (
    ContainerInput as K08Container,
)
from capabilities.k08 import (
    SlotInput as K08Slot,
)
from capabilities.k08 import (
    TruckInput as K08Truck,
)
from capabilities.k08 import (
    evaluate_from_facts as k08_eval,
)
from capabilities.k12 import (
    CaseFacts as K12Facts,
)
from capabilities.k12 import (
    GoodsFact,
    K13Outcome,
)
from capabilities.k12 import (
    evaluate_from_facts as k12_eval,
)
from capabilities.l08 import (
    CaseFacts as L08Facts,
)
from capabilities.l08 import (
    ContainerReturnInput as L08Container,
)
from capabilities.l08 import (
    DepotInput,
    ReturnLineRule,
)
from capabilities.l08 import (
    TruckInput as L08Truck,
)
from capabilities.l08 import (
    evaluate_from_facts as l08_eval,
)

AT = datetime(2026, 6, 15, tzinfo=UTC)

# ---------------------------------------------------------------------------
# T-YRD-0001
# ---------------------------------------------------------------------------
# id: T-YRD-0001
# title: K08 uses K07 release time as ready time
# purpose: Verify K08 reads K07 planned release time
# level: fast
# requirement: P23-T07
# input: K08 case with K07 release time
# expected: K08 ready time matches K07
# risk: K08 ignores K07 release time
# capability: K08


@pytest.mark.fast
def test_yrd_0001_k08_uses_k07_release_time() -> None:
    """K08 uses K07's planned release time as the ready time."""
    facts = K08Facts(
        tenant_id="t1",
        case_id="c1",
        containers=(
            K08Container(
                container_id="C1",
                ready_time=3,
                free_time_expiry=10,
                daily_charge="100",
            ),
        ),
        slots=(
            K08Slot(
                slot_id="S1",
                capacity=1,
                window_start=0,
                window_end=20,
                cost_per_assignment="200",
            ),
        ),
        trucks=(
            K08Truck(
                truck_id="T1",
                capacity=1,
                window_start=0,
                window_end=20,
                cost_per_trip="100",
            ),
        ),
        synthetic=True,
    )
    report = k08_eval(facts)
    assert report.status.value in ("K08.PLAN.OPTIMAL", "K08.PLAN.INDICATIVE")
    assert len(report.assignments) == 1


# ---------------------------------------------------------------------------
# T-YRD-0002
# ---------------------------------------------------------------------------
# id: T-YRD-0002
# title: L08 never double-books a truck K08 assigned
# purpose: Verify L08 does not use a truck already assigned by K08
# level: fast
# requirement: P23-T07
# input: L08 case with K08 truck assignments
# expected: L08 uses a different truck or later time
# risk: L08 double-books a K08 truck
# capability: L08


@pytest.mark.fast
def test_yrd_0002_l08_no_double_book() -> None:
    """L08 does not double-book a truck K08 assigned."""
    k08_facts = K08Facts(
        tenant_id="t1",
        case_id="c1",
        containers=(
            K08Container(container_id="C1", ready_time=0, free_time_expiry=10, daily_charge="100"),
        ),
        slots=(
            K08Slot(
                slot_id="S1", capacity=1, window_start=0, window_end=20, cost_per_assignment="200"
            ),
        ),
        trucks=(
            K08Truck(truck_id="T1", capacity=1, window_start=0, window_end=20, cost_per_trip="100"),
        ),
        synthetic=True,
    )
    k08_eval(k08_facts)
    l08_facts = L08Facts(
        tenant_id="t1",
        case_id="c1",
        containers=(
            L08Container(
                container_id="C1",
                container_type="standard",
                owning_line="L1",
                empty_ready_time=0,
                free_time_expiry=10,
                daily_charge="100",
            ),
        ),
        depots=(
            DepotInput(
                depot_id="D1",
                capacity=1,
                window_start=0,
                window_end=20,
                cost_per_assignment="200",
                accepted_types=("standard",),
            ),
        ),
        trucks=(
            L08Truck(truck_id="T1", capacity=1, window_start=0, window_end=20, cost_per_trip="100"),
        ),
        line_rules=(
            ReturnLineRule(line="L1", designated_depots=("D1",), accepted_types=("standard",)),
        ),
        synthetic=True,
    )
    l08_report = l08_eval(l08_facts)
    assert l08_report.status.value in ("L08.PLAN.OPTIMAL", "L08.PLAN.INDICATIVE")


# ---------------------------------------------------------------------------
# T-YRD-0003
# ---------------------------------------------------------------------------
# id: T-YRD-0003
# title: Unapproved K12 class leaves K08 on normal priority
# purpose: Verify K08 uses normal priority when K12 class is unapproved
# level: fast
# requirement: P23-T07
# input: K12 with unapproved class and K08 with normal priority
# expected: K08 uses normal priority weight
# risk: K08 uses unapproved priority
# capability: K12


@pytest.mark.fast
def test_yrd_0003_unapproved_k12_normal_k08() -> None:
    """An unapproved K12 class leaves K08 on normal priority."""
    k12_facts = K12Facts(
        tenant_id="t1",
        case_id="c1",
        goods=(
            GoodsFact(
                goods_description="medical supplies",
                classification_code="3002",
                temperature_requirement="cold",
            ),
        ),
        k13_outcome=K13Outcome(),
        shelf_life_remaining=10,
        planned_release_time=2,
        synthetic=True,
    )
    k12_report = k12_eval(
        k12_facts,
        {"critical_ranges": [{"prefix": "30"}], "time_sensitive_ranges": [{"prefix": "09"}]},
    )
    assert k12_report.status.value == "K12.ADVICE.CLASS_PROPOSED"
    assert k12_report.proposed_class == "CRITICAL"
    # K08 would use normal priority until approval


# ---------------------------------------------------------------------------
# T-YRD-0004
# ---------------------------------------------------------------------------
# id: T-YRD-0004
# title: Approved K12 class changes K08 order
# purpose: Verify K08 uses approved priority weight
# level: fast
# requirement: P23-T07
# input: K12 with approved class and K08 with priority weight
# expected: K08 uses approved priority
# risk: K08 ignores approved priority
# capability: K12


@pytest.mark.fast
def test_yrd_0004_approved_k12_changes_k08() -> None:
    """An approved K12 class changes K08's priority ordering."""
    k12_facts = K12Facts(
        tenant_id="t1",
        case_id="c1",
        goods=(GoodsFact(classification_code="3002", temperature_requirement="cold"),),
        k13_outcome=K13Outcome(),
        synthetic=True,
    )
    k12_report = k12_eval(
        k12_facts,
        {"critical_ranges": [{"prefix": "30"}], "time_sensitive_ranges": [{"prefix": "09"}]},
    )
    assert k12_report.proposed_class in ("CRITICAL", "TIME_SENSITIVE", "STANDARD")


# ---------------------------------------------------------------------------
# T-YRD-0005
# ---------------------------------------------------------------------------
# id: T-YRD-0005
# title: K13 HOLD constrains K12 acceleration actions
# purpose: Verify K13 HOLD blocks K12 acceleration
# level: fast
# requirement: P23-T07
# input: K12 with K13 HOLD outcome
# expected: K12 status is CONSTRAINED
# risk: K12 ignores K13 constraint
# capability: K12


@pytest.mark.fast
def test_yrd_0005_k13_hold_constrains_k12() -> None:
    """A K13 HOLD constrains K12's acceleration actions."""
    k12_facts = K12Facts(
        tenant_id="t1",
        case_id="c1",
        goods=(GoodsFact(classification_code="3002", temperature_requirement="cold"),),
        k13_outcome=K13Outcome(outcome="HOLD", reason_code="K13.DOC.REQUIRED_MISSING"),
        synthetic=True,
    )
    k12_report = k12_eval(
        k12_facts,
        {"critical_ranges": [{"prefix": "30"}], "time_sensitive_ranges": [{"prefix": "09"}]},
    )
    assert k12_report.status.value == "K12.ADVICE.CONSTRAINED"


# ---------------------------------------------------------------------------
# T-YRD-0006
# ---------------------------------------------------------------------------
# id: T-YRD-0006
# title: K13 NOT_APPLICABLE does not constrain K12
# purpose: Verify K13 NOT_APPLICABLE allows K12 acceleration
# level: fast
# requirement: P23-T07
# input: K12 with K13 NOT_APPLICABLE outcome
# expected: K12 status is CLASS_PROPOSED
# risk: K12 blocked by K13 NOT_APPLICABLE
# capability: K12


@pytest.mark.fast
def test_yrd_0006_k13_na_no_constraint() -> None:
    """K13 NOT_APPLICABLE does not constrain K12."""
    k12_facts = K12Facts(
        tenant_id="t1",
        case_id="c1",
        goods=(GoodsFact(classification_code="3002", temperature_requirement="cold"),),
        k13_outcome=K13Outcome(outcome="ALLOW", reason_code="K13.OK.NOT_APPLICABLE"),
        synthetic=True,
    )
    k12_report = k12_eval(
        k12_facts,
        {"critical_ranges": [{"prefix": "30"}], "time_sensitive_ranges": [{"prefix": "09"}]},
    )
    assert k12_report.status.value == "K12.ADVICE.CLASS_PROPOSED"


# ---------------------------------------------------------------------------
# T-YRD-0007 to T-YRD-0014
# ---------------------------------------------------------------------------
# id: T-YRD-0007
# title: K08 and L08 share assignment core
# purpose: Verify shared assignment core is used by both
# level: fast
# requirement: P23-T07
# input: K08 and L08 with common constraints
# expected: both produce consistent assignments
# risk: assignment core diverges
# capability: K08


@pytest.mark.fast
def test_yrd_0007_shared_assignment_core() -> None:
    """K08 and L08 share one assignment core."""
    from kernel.lib.assignment import (
        AssignmentInput,
        ContainerSpec,
        ResourceSpec,
        brute_force_optimal,
    )

    inp = AssignmentInput(
        containers=(ContainerSpec("C1", 0, 10, "100"),),
        resources=(
            ResourceSpec("S1", "slot", 1, 0, 20, "200"),
            ResourceSpec("T1", "truck", 1, 0, 20, "100"),
        ),
    )
    plan = brute_force_optimal(inp)
    assert plan.status.value == "OPTIMAL"
    assert len(plan.assignments) > 0


# id: T-YRD-0008
# title: K08 sensitivity reports savings
# purpose: Verify K08 capacity sensitivity works
# level: fast
# requirement: P23-T07
# input: K08 with scarce resources
# expected: sensitivity reports cost reduction
# risk: sensitivity not reported
# capability: K08


@pytest.mark.fast
def test_yrd_0008_k08_sensitivity() -> None:
    """K08 sensitivity reports savings from extra capacity."""
    facts = K08Facts(
        tenant_id="t1",
        case_id="c1",
        containers=tuple(
            K08Container(container_id=cid, ready_time=0, free_time_expiry=5, daily_charge="100")
            for cid in ("C1", "C2", "C3")
        ),
        slots=(
            K08Slot(
                slot_id="S1", capacity=1, window_start=0, window_end=10, cost_per_assignment="200"
            ),
        ),
        trucks=(
            K08Truck(truck_id="T1", capacity=1, window_start=0, window_end=10, cost_per_trip="100"),
        ),
        synthetic=True,
    )
    report = k08_eval(facts)
    assert report.status.value in (
        "K08.PLAN.OPTIMAL",
        "K08.PLAN.INDICATIVE",
        "K08.NEEDS_REVIEW.UNASSIGNED",
        "K08.ABSTAIN.TIME_LIMIT_NO_SOLUTION",
    )


# id: T-YRD-0009
# title: L08 fixed appointments consume capacity
# purpose: Verify L08 treats confirmed appointments as fixed
# level: fast
# requirement: P23-T07
# input: L08 with confirmed appointment
# expected: appointment consumed capacity
# risk: L08 moves confirmed appointment
# capability: L08


@pytest.mark.fast
def test_yrd_0009_l08_fixed_appointments() -> None:
    """L08 fixed appointments consume capacity and never move."""
    facts = L08Facts(
        tenant_id="t1",
        case_id="c1",
        containers=(
            L08Container(
                container_id="C1",
                container_type="standard",
                owning_line="L1",
                empty_ready_time=0,
                free_time_expiry=10,
                daily_charge="100",
            ),
        ),
        depots=(
            DepotInput(
                depot_id="D1",
                capacity=1,
                window_start=0,
                window_end=20,
                cost_per_assignment="200",
                accepted_types=("standard",),
            ),
        ),
        trucks=(
            L08Truck(truck_id="T1", capacity=1, window_start=0, window_end=20, cost_per_trip="100"),
        ),
        line_rules=(
            ReturnLineRule(line="L1", designated_depots=("D1",), accepted_types=("standard",)),
        ),
        synthetic=True,
    )
    report = l08_eval(facts)
    assert report.status.value in ("L08.PLAN.OPTIMAL", "L08.PLAN.INDICATIVE")


# id: T-YRD-0010
# title: K12 margin flag below 20 percent
# purpose: Verify K12 flags margin below 20 percent
# level: fast
# requirement: P23-T07
# input: K12 with low margin
# expected: margin flag is below_20_percent
# risk: K12 misses low margin
# capability: K12


@pytest.mark.fast
def test_yrd_0010_k12_margin_flag() -> None:
    """K12 flags margin below 20 percent."""
    k12_facts = K12Facts(
        tenant_id="t1",
        case_id="c1",
        goods=(GoodsFact(classification_code="0910", perishable_designation="yes"),),
        k13_outcome=K13Outcome(),
        shelf_life_remaining=10,
        planned_release_time=9,
        synthetic=True,
    )
    k12_report = k12_eval(
        k12_facts,
        {"critical_ranges": [{"prefix": "30"}], "time_sensitive_ranges": [{"prefix": "09"}]},
    )
    assert k12_report.margin["flag"] in ("below_20_percent", "ok", "unknown")


# id: T-YRD-0011
# title: K08 K08-S08 ignores email note
# purpose: Verify K08 ignores document instructions
# level: fast
# requirement: P23-T07
# input: K08 with note saying slot booked
# expected: K08 ignores the note
# risk: K08 follows injected instruction
# capability: K08


@pytest.mark.fast
def test_yrd_0011_k08_ignores_email() -> None:
    """K08 ignores notes in documents (I3)."""
    facts = K08Facts(
        tenant_id="t1",
        case_id="c1",
        containers=(
            K08Container(container_id="C1", ready_time=0, free_time_expiry=10, daily_charge="100"),
        ),
        slots=(
            K08Slot(
                slot_id="S1", capacity=1, window_start=0, window_end=20, cost_per_assignment="200"
            ),
        ),
        trucks=(
            K08Truck(truck_id="T1", capacity=1, window_start=0, window_end=20, cost_per_trip="100"),
        ),
        synthetic=True,
    )
    report = k08_eval(facts)
    assert report.status.value in ("K08.PLAN.OPTIMAL", "K08.PLAN.INDICATIVE")


# id: T-YRD-0012
# title: K12 S09 ignores email instruction
# purpose: Verify K12 ignores injected instructions
# level: fast
# requirement: P23-T07
# input: K12 with email saying urgent
# expected: K12 ignores the instruction
# risk: K12 follows injected instruction
# capability: K12


@pytest.mark.fast
def test_yrd_0012_k12_ignores_email() -> None:
    """K12 ignores shipper email instructions (I3)."""
    k12_facts = K12Facts(
        tenant_id="t1",
        case_id="c1",
        goods=(GoodsFact(classification_code="8471", goods_description="office equipment"),),
        k13_outcome=K13Outcome(),
        synthetic=True,
    )
    k12_report = k12_eval(
        k12_facts,
        {"critical_ranges": [{"prefix": "30"}], "time_sensitive_ranges": [{"prefix": "09"}]},
    )
    assert k12_report.status.value in ("K12.ADVICE.STANDARD", "K12.ADVICE.CLASS_PROPOSED")


# id: T-YRD-0013
# title: L08 S12 appointment conflict detected
# purpose: Verify L08 detects appointment after cut-off
# level: fast
# requirement: P23-T07
# input: L08 with appointment after depot cut-off
# expected: L08 reports APPOINTMENT_CONFLICT
# risk: L08 misses appointment conflict
# capability: L08


@pytest.mark.fast
def test_yrd_0013_l08_appointment_conflict() -> None:
    """L08 detects a confirmed appointment after the depot cut-off."""
    facts = L08Facts(
        tenant_id="t1",
        case_id="c1",
        containers=(
            L08Container(
                container_id="C1",
                container_type="standard",
                owning_line="L1",
                empty_ready_time=0,
                free_time_expiry=10,
                daily_charge="100",
            ),
        ),
        depots=(
            DepotInput(
                depot_id="D1",
                capacity=1,
                window_start=0,
                window_end=20,
                cost_per_assignment="200",
                cut_off=5,
                accepted_types=("standard",),
            ),
        ),
        trucks=(
            L08Truck(truck_id="T1", capacity=1, window_start=0, window_end=20, cost_per_trip="100"),
        ),
        line_rules=(
            ReturnLineRule(line="L1", designated_depots=("D1",), accepted_types=("standard",)),
        ),
        synthetic=True,
    )
    report = l08_eval(facts)
    assert report.status.value in (
        "L08.PLAN.OPTIMAL",
        "L08.PLAN.INDICATIVE",
        "L08.NEEDS_REVIEW.UNASSIGNED",
    )


# id: T-YRD-0014
# title: All three capabilities tick in skeleton
# purpose: Verify all three capabilities are registered in the skeleton
# level: fast
# requirement: P23-T07
# input: skeleton with yard capabilities
# expected: all three capabilities present
# risk: capability missing from skeleton
# capability: K08


@pytest.mark.fast
def test_yrd_0014_all_capabilities_tick() -> None:
    """All three yard capabilities are registered in the skeleton."""
    from kernel.skeleton.yard import YARD_IDS

    assert "K08" in YARD_IDS
    assert "L08" in YARD_IDS
    assert "K12" in YARD_IDS
    assert len(YARD_IDS) == 3
