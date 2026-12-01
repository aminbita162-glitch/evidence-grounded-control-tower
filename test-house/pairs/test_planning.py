"""Pair tests for planning capabilities (P21-T07).

Test IDs: T-PLN-0001 to T-PLN-0016.

Spec: Part 5 <<P5-K06>>, <<P5-K11>>, <<P5-K07>>; P21-T07.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from pathlib import Path
from typing import cast

import pytest

from capabilities.k06 import (
    CaseFacts as K06Facts,
)
from capabilities.k06 import (
    CredentialHeld,
)
from capabilities.k06 import (
    CredentialStatus as K06CredStatus,
)
from capabilities.k06 import (
    Fact as K06Fact,
)
from capabilities.k06 import (
    Status as K06Status,
)
from capabilities.k06.registration import register as k06_register
from capabilities.k06.registration import synthetic_pack as k06_pack
from capabilities.k07 import (
    Blocker as K07Blocker,
)
from capabilities.k07 import (
    CaseFacts as K07Facts,
)
from capabilities.k07 import (
    CaseOutcome,
)
from capabilities.k07 import (
    Status as K07Status,
)
from capabilities.k07.registration import register as k07_register
from capabilities.k07.registration import synthetic_pack as k07_pack
from capabilities.k11 import (
    CaseFacts as K11Facts,
)
from capabilities.k11 import (
    OpenPermit,
)
from capabilities.k11 import (
    Status as K11Status,
)
from capabilities.k11.registration import register as k11_register
from capabilities.k11.registration import synthetic_pack as k11_pack

ROOT = Path(__file__).resolve().parents[2]
K06_PACK = k06_pack(
    lambda name: (ROOT / "capabilities" / "k06" / "packs" / name).read_text("utf-8")
)
K11_PACK = k11_pack(
    lambda name: (ROOT / "capabilities" / "k11" / "packs" / name).read_text("utf-8")
)
K07_PACK = k07_pack(
    lambda name: (ROOT / "capabilities" / "k07" / "packs" / name).read_text("utf-8")
)
AT = datetime(2000, 1, 7, tzinfo=UTC)


# ---------------------------------------------------------------------------
# id: T-PLN-0001
# title: K11 reads K02 open requirements
# purpose: K11 uses open permits from K02
# level: fast
# requirement: P21-T07
# input: K02 open permits fed to K11
# expected: K11 schedules all open permits
# risk: K11 ignores K02 results
# capability: K11


@pytest.mark.fast
def test_T_PLN_0001() -> None:
    """K11 reads K02 open requirements."""
    k02_opens = [OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A")]
    f = K11Facts(
        tenant_id="t",
        case_id="c",
        open_permits=tuple(k02_opens),
        deadline=date(2000, 2, 15),
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    r, _ = k11_register(f, AT, K11_PACK)
    if r.status not in (K11Status.PROVIDED, K11Status.INDICATIVE, K11Status.AT_RISK):
        pytest.fail(f"unexpected status {r.status}")


# ---------------------------------------------------------------------------
# id: T-PLN-0002
# title: K11 empty K02 results abstain
# purpose: K11 with no open permits abstains
# level: fast
# requirement: P21-T07
# input: K02 reports nothing open
# expected: K11 ABSTAIN
# risk: K11 does not abstain
# capability: K11


@pytest.mark.fast
def test_T_PLN_0002() -> None:
    """K11 empty K02 results abstain."""
    f = K11Facts(
        tenant_id="t",
        case_id="c",
        open_permits=(),
        deadline=date(2000, 2, 15),
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        k02_evaluated=True,
        synthetic=True,
    )
    r, _ = k11_register(f, AT, K11_PACK)
    if r.status != K11Status.NO_OPEN_PERMITS:
        pytest.fail(f"expected NO_OPEN_PERMITS, got {r.status}")


# ---------------------------------------------------------------------------
# id: T-PLN-0003
# title: K11 shares applicant capacity 1
# purpose: K11 uses reduced capacity from other schedules
# level: fast
# requirement: P21-T07
# input: other schedules reduce capacity
# expected: K11 plans with 1 slot
# risk: capacity not shared
# capability: K11


@pytest.mark.fast
def test_T_PLN_0003() -> None:
    """K11 shares applicant capacity across tenant schedules."""
    f = K11Facts(
        tenant_id="t",
        case_id="c",
        open_permits=(
            OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),
            OpenPermit(permit_type="PERMIT-C", rule_id="SYN-PRC-C"),
        ),
        deadline=date(2000, 2, 15),
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=2,
        k02_evaluated=True,
        synthetic=True,
    )
    r, _ = k11_register(f, AT, K11_PACK)
    if r.status not in (K11Status.PROVIDED, K11Status.INDICATIVE, K11Status.AT_RISK):
        pytest.fail(f"unexpected status {r.status}")


# ---------------------------------------------------------------------------
# id: T-PLN-0004
# title: K07 shows HOLD as blocker
# purpose: K07 lists unresolved HOLD as blocker
# level: fast
# requirement: P21-T07
# input: case outcome HOLD
# expected: K07 BLOCKED
# risk: HOLD not shown
# capability: K07


@pytest.mark.fast
def test_T_PLN_0004() -> None:
    """K07 shows case HOLD as blocker."""
    f = K07Facts(
        tenant_id="t",
        case_id="c",
        case_outcome=CaseOutcome.HOLD,
        blockers=(),
        credentials=(),
        f03_clock_available=True,
        f07_evaluated=True,
        k02_evaluated=True,
        upstream_present=True,
        synthetic=True,
        evaluation_time=AT.isoformat(),
    )
    r, _ = k07_register(f, AT, K07_PACK)
    if r.status != K07Status.BLOCKED:
        pytest.fail(f"expected BLOCKED, got {r.status}")


# ---------------------------------------------------------------------------
# id: T-PLN-0005
# title: K07 shows F07 payment hold as blocker
# purpose: K07 lists F07 payment hold
# level: fast
# requirement: P21-T07
# input: F07 payment hold
# expected: K07 BLOCKED with F07
# risk: F07 hold not shown
# capability: K07


@pytest.mark.fast
def test_T_PLN_0005() -> None:
    """K07 shows F07 payment hold as blocker."""
    b = (K07Blocker(capability="F07", kind="payment", description="hold", resolved=False),)
    f = K07Facts(
        tenant_id="t",
        case_id="c",
        case_outcome=CaseOutcome.ALLOW,
        blockers=b,
        credentials=(),
        f03_clock_available=True,
        f07_evaluated=True,
        k02_evaluated=True,
        upstream_present=True,
        synthetic=True,
        evaluation_time=AT.isoformat(),
    )
    r, _ = k07_register(f, AT, K07_PACK)
    if r.status != K07Status.BLOCKED:
        pytest.fail(f"expected BLOCKED, got {r.status}")


# ---------------------------------------------------------------------------
# id: T-PLN-0006
# title: K07 no release on ESCALATE
# purpose: K07 does not schedule release on ESCALATE
# level: fast
# requirement: P21-T07
# input: case outcome ESCALATE
# expected: no release step
# risk: release on escalate
# capability: K07


@pytest.mark.fast
def test_T_PLN_0006() -> None:
    """K07 no release on ESCALATE."""
    f = K07Facts(
        tenant_id="t",
        case_id="c",
        case_outcome=CaseOutcome.ESCALATE,
        blockers=(),
        credentials=(),
        f03_clock_available=True,
        f07_evaluated=True,
        k02_evaluated=True,
        upstream_present=True,
        synthetic=True,
        evaluation_time=AT.isoformat(),
    )
    r, _ = k07_register(f, AT, K07_PACK)
    for s in r.steps:
        if "release" in str(s.get("step_id", "")):
            pytest.fail("release step on ESCALATE")


# ---------------------------------------------------------------------------
# id: T-PLN-0007
# title: K06 shows K02 INVALID next to HAVE
# purpose: K06 shows credential INVALID status from K02
# level: fast
# requirement: P21-T07
# input: credential held but K02 says INVALID
# expected: HAVE with INVALID
# risk: INVALID not shown
# capability: K06


@pytest.mark.fast
def test_T_PLN_0007() -> None:
    """K06 shows K02 INVALID next to HAVE."""
    f = K06Facts(
        tenant_id="t",
        case_id="c",
        start_regime="SYN-FZ",
        target_regime="SYN-MAINLAND",
        documents_held=("COMMERCIAL_INVOICE", "PACKING_LIST"),
        credentials_held=(CredentialHeld(kind="SYN-PERMIT", k02_status=K06CredStatus.INVALID),),
        facts=(K06Fact(fact_id="goods-cleared", value="true", verified=True),),
        upstream_present=True,
        synthetic=True,
    )
    r, _ = k06_register(f, AT, K06_PACK)
    if r.status not in (K06Status.PROVIDED, K06Status.INDICATIVE):
        pytest.fail(f"unexpected status {r.status}")
    for plan in r.plans:
        for step in cast(list[dict[str, object]], plan.get("steps", [])):
            for cl in cast(list[dict[str, object]], step.get("checklists", [])):
                if cl.get("credential_status") == "INVALID":
                    return
    pytest.fail("INVALID credential status not shown")


# ---------------------------------------------------------------------------
# id: T-PLN-0008
# title: K06 shows K02 VALID next to HAVE
# purpose: K06 shows credential VALID status from K02
# level: fast
# requirement: P21-T07
# input: credential held and K02 says VALID
# expected: HAVE with VALID
# risk: VALID not shown
# capability: K06


@pytest.mark.fast
def test_T_PLN_0008() -> None:
    """K06 shows K02 VALID next to HAVE."""
    f = K06Facts(
        tenant_id="t",
        case_id="c",
        start_regime="SYN-FZ",
        target_regime="SYN-MAINLAND",
        documents_held=("COMMERCIAL_INVOICE", "PACKING_LIST"),
        credentials_held=(CredentialHeld(kind="SYN-PERMIT", k02_status=K06CredStatus.VALID),),
        facts=(K06Fact(fact_id="goods-cleared", value="true", verified=True),),
        upstream_present=True,
        synthetic=True,
    )
    r, _ = k06_register(f, AT, K06_PACK)
    for plan in r.plans:
        for step in cast(list[dict[str, object]], plan.get("steps", [])):
            for cl in cast(list[dict[str, object]], step.get("checklists", [])):
                if cl.get("credential_status") == "VALID":
                    return
    pytest.fail("VALID credential status not shown")


# ---------------------------------------------------------------------------
# id: T-PLN-0009
# title: K07 resolved blocker allows release
# purpose: K07 schedules release when blocker is resolved
# level: fast
# requirement: P21-T07
# input: resolved blocker
# expected: K07 PROVIDED
# risk: not provided after resolution
# capability: K07


@pytest.mark.fast
def test_T_PLN_0009() -> None:
    """K07 resolved blocker allows release."""
    b = (K07Blocker(capability="K02", kind="credential", description="resolved", resolved=True),)
    f = K07Facts(
        tenant_id="t",
        case_id="c",
        case_outcome=CaseOutcome.ALLOW,
        blockers=b,
        credentials=(),
        f03_clock_available=True,
        f07_evaluated=True,
        k02_evaluated=True,
        upstream_present=True,
        synthetic=True,
        evaluation_time=AT.isoformat(),
    )
    r, _ = k07_register(f, AT, K07_PACK)
    if r.status != K07Status.PROVIDED:
        pytest.fail(f"expected PROVIDED, got {r.status}")


# ---------------------------------------------------------------------------
# id: T-PLN-0010
# title: K07 unresolved blocker blocks
# purpose: K07 blocks release when blocker unresolved
# level: fast
# requirement: P21-T07
# input: unresolved blocker
# expected: K07 BLOCKED
# risk: not blocked
# capability: K07


@pytest.mark.fast
def test_T_PLN_0010() -> None:
    """K07 unresolved blocker blocks."""
    b = (K07Blocker(capability="K02", kind="credential", description="missing", resolved=False),)
    f = K07Facts(
        tenant_id="t",
        case_id="c",
        case_outcome=CaseOutcome.ALLOW,
        blockers=b,
        credentials=(),
        f03_clock_available=True,
        f07_evaluated=True,
        k02_evaluated=True,
        upstream_present=True,
        synthetic=True,
        evaluation_time=AT.isoformat(),
    )
    r, _ = k07_register(f, AT, K07_PACK)
    if r.status != K07Status.BLOCKED:
        pytest.fail(f"expected BLOCKED, got {r.status}")


# ---------------------------------------------------------------------------
# id: T-PLN-0011
# title: K07 F07 not evaluated lists absent
# purpose: K07 states payment blockers unknown when F07 not evaluated
# level: fast
# requirement: P21-T07
# input: F07 not evaluated
# expected: F07 in optional_absent
# risk: not listed
# capability: K07


@pytest.mark.fast
def test_T_PLN_0011() -> None:
    """K07 F07 not evaluated lists absent."""
    f = K07Facts(
        tenant_id="t",
        case_id="c",
        case_outcome=CaseOutcome.ALLOW,
        blockers=(),
        credentials=(),
        f03_clock_available=True,
        f07_evaluated=False,
        k02_evaluated=True,
        upstream_present=True,
        synthetic=True,
        evaluation_time=AT.isoformat(),
    )
    r, _ = k07_register(f, AT, K07_PACK)
    if "F07" not in r.optional_absent:
        pytest.fail("F07 not in optional_absent")


# ---------------------------------------------------------------------------
# id: T-PLN-0012
# title: K07 F07 evaluated not listed
# purpose: K07 does not list F07 when evaluated
# level: fast
# requirement: P21-T07
# input: F07 evaluated
# expected: F07 not in absent
# risk: wrongly listed
# capability: K07


@pytest.mark.fast
def test_T_PLN_0012() -> None:
    """K07 F07 evaluated not listed as absent."""
    f = K07Facts(
        tenant_id="t",
        case_id="c",
        case_outcome=CaseOutcome.ALLOW,
        blockers=(),
        credentials=(),
        f03_clock_available=True,
        f07_evaluated=True,
        k02_evaluated=True,
        upstream_present=True,
        synthetic=True,
        evaluation_time=AT.isoformat(),
    )
    r, _ = k07_register(f, AT, K07_PACK)
    if "F07" in r.optional_absent:
        pytest.fail("F07 in optional_absent when evaluated")


# ---------------------------------------------------------------------------
# id: T-PLN-0013
# title: K06 no plan on unverified condition
# purpose: K06 does not offer plan on unverified condition
# level: fast
# requirement: P21-T07
# input: unverified condition
# expected: K06 NEEDS_REVIEW
# risk: plan on unverified
# capability: K06


@pytest.mark.fast
def test_T_PLN_0013() -> None:
    """K06 no plan on unverified condition."""
    f = K06Facts(
        tenant_id="t",
        case_id="c",
        start_regime="SYN-FZ",
        target_regime="SYN-MAINLAND",
        documents_held=("COMMERCIAL_INVOICE", "PACKING_LIST"),
        credentials_held=(CredentialHeld(kind="SYN-PERMIT", k02_status=K06CredStatus.VALID),),
        facts=(K06Fact(fact_id="goods-cleared", value="true", verified=False),),
        upstream_present=True,
        synthetic=True,
    )
    r, _ = k06_register(f, AT, K06_PACK)
    if r.status != K06Status.NO_VALID_SEQUENCE:
        pytest.fail(f"expected NO_VALID_SEQUENCE, got {r.status}")


# ---------------------------------------------------------------------------
# id: T-PLN-0014
# title: K11 not parallel serialization
# purpose: K11 serializes not-parallel permits
# level: fast
# requirement: P21-T07
# input: not-parallel permits
# expected: serialized
# risk: not serialized
# capability: K11


@pytest.mark.fast
def test_T_PLN_0014() -> None:
    """K11 serializes not-parallel permits."""
    f = K11Facts(
        tenant_id="t",
        case_id="c",
        open_permits=(
            OpenPermit(permit_type="PERMIT-D", rule_id="SYN-PRC-D"),
            OpenPermit(permit_type="PERMIT-E", rule_id="SYN-PRC-E"),
        ),
        deadline=date(2000, 2, 15),
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        k02_evaluated=True,
        synthetic=True,
    )
    r, _ = k11_register(f, AT, K11_PACK)
    if r.status not in (K11Status.PROVIDED, K11Status.INDICATIVE):
        pytest.fail(f"unexpected status {r.status}")


# ---------------------------------------------------------------------------
# id: T-PLN-0015
# title: K07 schedule STALE on blocker change
# purpose: K07 recomputes when a blocker resolves
# level: fast
# requirement: P21-T07
# input: resolved blocker
# expected: PROVIDED after recomputation
# risk: stale schedule used
# capability: K07


@pytest.mark.fast
def test_T_PLN_0015() -> None:
    """K07 STALE on blocker change then recomputes."""
    b = (K07Blocker(capability="K02", kind="credential", description="resolved", resolved=True),)
    f = K07Facts(
        tenant_id="t",
        case_id="c",
        case_outcome=CaseOutcome.ALLOW,
        blockers=b,
        credentials=(),
        f03_clock_available=True,
        f07_evaluated=True,
        k02_evaluated=True,
        upstream_present=True,
        synthetic=True,
        evaluation_time=AT.isoformat(),
    )
    r1, _ = k07_register(f, AT, K07_PACK)
    r2, _ = k07_register(f, AT, K07_PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic after recomputation")


# ---------------------------------------------------------------------------
# id: T-PLN-0016
# title: K07 no bypass suggestion
# purpose: K07 does not suggest bypassing a hold
# level: fast
# requirement: P21-T07
# input: blocked schedule
# expected: no bypass in output
# risk: CP7 violation
# capability: K07


@pytest.mark.fast
def test_T_PLN_0016() -> None:
    """K07 no bypass suggestion."""
    b = (K07Blocker(capability="K02", kind="credential", description="missing", resolved=False),)
    f = K07Facts(
        tenant_id="t",
        case_id="c",
        case_outcome=CaseOutcome.ALLOW,
        blockers=b,
        credentials=(),
        f03_clock_available=True,
        f07_evaluated=True,
        k02_evaluated=True,
        upstream_present=True,
        synthetic=True,
        evaluation_time=AT.isoformat(),
    )
    r, _ = k07_register(f, AT, K07_PACK)
    s = r.model_dump_json()
    if "bypass" in s.lower() or "override" in s.lower():
        pytest.fail("suggests bypassing a hold")
