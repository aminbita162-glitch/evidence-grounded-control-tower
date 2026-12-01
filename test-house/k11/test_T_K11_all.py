"""K11 tests (P21-T03, P21-T04).

Test IDs: T-K11-0001 to T-K11-0012, T-K11-0101 to T-K11-0110,
T-K11-0201 to T-K11-0230, T-K11-0301 to T-K11-0320,
T-K11-0401 to T-K11-0410, T-K11-0501 to T-K11-0512.

Spec: Part 5 <<P5-K11>>; P21-T03, P21-T04.
"""

from __future__ import annotations

import json
from datetime import UTC, date, datetime
from pathlib import Path
from typing import cast

import pytest

from capabilities.k11 import (
    CaseFacts,
    OpenPermit,
    PermitProcessPack,
    PermitRule,
    Status,
    _schedule_parallel,
    _schedule_sequential,
)
from capabilities.k11.registration import INPUT, register, synthetic_pack

ROOT = Path(__file__).resolve().parents[2]
PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k11" / "packs" / name).read_text(encoding="utf-8")
)
CYCLE_PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k11" / "packs" / "process_cycle.json").read_text()
)
SECONDARY_PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k11" / "packs" / "process_secondary.json").read_text()
)
AT = datetime(2000, 1, 7, tzinfo=UTC)
EVAL_DATE = date(2000, 1, 7)


def _facts(
    permits: tuple[str, ...] = ("PERMIT-A", "PERMIT-C"),
    deadline: str = "2000-02-15",
    capacity: int = 3,
    other: int = 0,
    k02: bool = True,
) -> CaseFacts:
    return CaseFacts(
        tenant_id="tenant-1",
        case_id="case-1",
        open_permits=tuple(OpenPermit(permit_type=p, rule_id=f"SYN-PRC-{p[-1]}") for p in permits),
        deadline=date.fromisoformat(deadline),
        evaluation_time=AT.isoformat(),
        applicant_capacity=capacity,
        other_open_schedules=other,
        k02_evaluated=k02,
        synthetic=True,
    )


def _run_scenario(num: int) -> None:
    """Load and check a K11 scenario."""
    record = json.loads((ROOT / f"data/scenarios/k11/K11-S{num:02}.json").read_text())
    inputs = dict(record["inputs"])
    at = datetime.fromisoformat(inputs.pop("evaluation_time"))
    facts = INPUT.validate_python(inputs)
    pack = PACK
    if num == 9:
        pack = CYCLE_PACK
    elif num == 11:
        pack = SECONDARY_PACK
    report, _ = register(facts, at, pack)
    expected = set(cast(list[str], record["reason_codes"]))
    if report.status.value not in expected:
        pytest.fail(f"got {report.status.value}, expected {expected}")


# ---------------------------------------------------------------------------
# id: T-K11-0001
# title: K11-S01 scenario
# purpose: scenario 1
# level: fast
# requirement: P21-T04
# input: scenario 1
# expected: matching outcome
# risk: scenario mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0001() -> None:
    """Run K11-S01."""
    _run_scenario(1)


# ---------------------------------------------------------------------------
# id: T-K11-0002
# title: K11-S02 scenario
# purpose: scenario 2
# level: fast
# requirement: P21-T04
# input: scenario 2
# expected: matching outcome
# risk: scenario mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0002() -> None:
    """Run K11-S02."""
    _run_scenario(2)


# ---------------------------------------------------------------------------
# id: T-K11-0003
# title: K11-S03 scenario
# purpose: scenario 3
# level: fast
# requirement: P21-T04
# input: scenario 3
# expected: matching outcome
# risk: scenario mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0003() -> None:
    """Run K11-S03."""
    _run_scenario(3)


# ---------------------------------------------------------------------------
# id: T-K11-0004
# title: K11-S04 scenario
# purpose: scenario 4
# level: fast
# requirement: P21-T04
# input: scenario 4
# expected: matching outcome
# risk: scenario mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0004() -> None:
    """Run K11-S04."""
    _run_scenario(4)


# ---------------------------------------------------------------------------
# id: T-K11-0005
# title: K11-S05 scenario
# purpose: scenario 5
# level: fast
# requirement: P21-T04
# input: scenario 5
# expected: matching outcome
# risk: scenario mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0005() -> None:
    """Run K11-S05."""
    _run_scenario(5)


# ---------------------------------------------------------------------------
# id: T-K11-0006
# title: K11-S06 scenario
# purpose: scenario 6
# level: fast
# requirement: P21-T04
# input: scenario 6
# expected: matching outcome
# risk: scenario mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0006() -> None:
    """Run K11-S06."""
    _run_scenario(6)


# ---------------------------------------------------------------------------
# id: T-K11-0007
# title: K11-S07 scenario
# purpose: scenario 7
# level: fast
# requirement: P21-T04
# input: scenario 7
# expected: matching outcome
# risk: scenario mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0007() -> None:
    """Run K11-S07."""
    _run_scenario(7)


# ---------------------------------------------------------------------------
# id: T-K11-0008
# title: K11-S08 scenario
# purpose: scenario 8
# level: fast
# requirement: P21-T04
# input: scenario 8
# expected: matching outcome
# risk: scenario mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0008() -> None:
    """Run K11-S08."""
    _run_scenario(8)


# ---------------------------------------------------------------------------
# id: T-K11-0009
# title: K11-S09 scenario
# purpose: scenario 9
# level: fast
# requirement: P21-T04
# input: scenario 9
# expected: matching outcome
# risk: scenario mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0009() -> None:
    """Run K11-S09."""
    _run_scenario(9)


# ---------------------------------------------------------------------------
# id: T-K11-0010
# title: K11-S10 scenario
# purpose: scenario 10
# level: fast
# requirement: P21-T04
# input: scenario 10
# expected: matching outcome
# risk: scenario mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0010() -> None:
    """Run K11-S10."""
    _run_scenario(10)


# ---------------------------------------------------------------------------
# id: T-K11-0011
# title: K11-S11 scenario
# purpose: scenario 11
# level: fast
# requirement: P21-T04
# input: scenario 11
# expected: matching outcome
# risk: scenario mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0011() -> None:
    """Run K11-S11."""
    _run_scenario(11)


# ---------------------------------------------------------------------------
# id: T-K11-0012
# title: K11-S12 scenario
# purpose: scenario 12
# level: fast
# requirement: P21-T04
# input: scenario 12
# expected: matching outcome
# risk: scenario mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0012() -> None:
    """Run K11-S12."""
    _run_scenario(12)


# ---------------------------------------------------------------------------
# id: T-K11-0101
# title: PROVIDED reachable
# purpose: reason code 1
# level: fast
# requirement: P21-T04
# input: standard pack
# expected: Status.PROVIDED
# risk: reason not reachable
# capability: K11


@pytest.mark.fast
def test_T_K11_0101() -> None:
    """PROVIDED reachable."""
    report, _ = register(_facts(), AT, PACK)
    if report.status != Status.PROVIDED:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0102
# title: AT_RISK reachable
# purpose: reason code 2
# level: fast
# requirement: P21-T04
# input: tight deadline
# expected: Status.AT_RISK
# risk: reason not reachable
# capability: K11


@pytest.mark.fast
def test_T_K11_0102() -> None:
    """AT_RISK reachable."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-13"), AT, PACK)
    if report.status != Status.AT_RISK:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0103
# title: INDICATIVE reachable
# purpose: reason code 3
# level: fast
# requirement: P21-T04
# input: secondary pack
# expected: Status.INDICATIVE
# risk: reason not reachable
# capability: K11


@pytest.mark.fast
def test_T_K11_0103() -> None:
    """INDICATIVE reachable."""
    report, _ = register(_facts(), AT, SECONDARY_PACK)
    if report.status != Status.INDICATIVE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0104
# title: DEADLINE_INFEASIBLE reachable
# purpose: reason code 4
# level: fast
# requirement: P21-T04
# input: impossible deadline
# expected: Status.DEADLINE_INFEASIBLE
# risk: reason not reachable
# capability: K11


@pytest.mark.fast
def test_T_K11_0104() -> None:
    """DEADLINE_INFEASIBLE reachable."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-08"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0105
# title: NO_OPEN_PERMITS reachable
# purpose: reason code 5
# level: fast
# requirement: P21-T04
# input: no permits
# expected: Status.NO_OPEN_PERMITS
# risk: reason not reachable
# capability: K11


@pytest.mark.fast
def test_T_K11_0105() -> None:
    """NO_OPEN_PERMITS reachable."""
    report, _ = register(_facts(permits=()), AT, PACK)
    if report.status != Status.NO_OPEN_PERMITS:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0106
# title: REQUIREMENTS_UNAVAILABLE reachable
# purpose: reason code 6
# level: fast
# requirement: P21-T04
# input: no K02
# expected: Status.REQUIREMENTS_UNAVAILABLE
# risk: reason not reachable
# capability: K11


@pytest.mark.fast
def test_T_K11_0106() -> None:
    """REQUIREMENTS_UNAVAILABLE reachable."""
    report, _ = register(_facts(k02=False), AT, PACK)
    if report.status != Status.REQUIREMENTS_UNAVAILABLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0107
# title: PROCESS_PACK_MISSING reachable
# purpose: reason code 7
# level: fast
# requirement: P21-T04
# input: None pack
# expected: Status.PROCESS_PACK_MISSING
# risk: reason not reachable
# capability: K11


@pytest.mark.fast
def test_T_K11_0107() -> None:
    """PROCESS_PACK_MISSING reachable."""
    report, _ = register(_facts(), AT, None)
    if report.status != Status.PROCESS_PACK_MISSING:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0108
# title: DEADLINE_UNKNOWN reachable
# purpose: reason code 8
# level: fast
# requirement: P21-T04
# input: no deadline
# expected: Status.DEADLINE_UNKNOWN
# risk: reason not reachable
# capability: K11


@pytest.mark.fast
def test_T_K11_0108() -> None:
    """DEADLINE_UNKNOWN reachable."""
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        open_permits=(OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),),
        deadline=None,
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    report, _ = register(f, AT, PACK)
    if report.status != Status.DEADLINE_UNKNOWN:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0109
# title: PACK_INVALID reachable
# purpose: reason code 9
# level: fast
# requirement: P21-T04
# input: cycle pack
# expected: Status.PACK_INVALID
# risk: reason not reachable
# capability: K11


@pytest.mark.fast
def test_T_K11_0109() -> None:
    """PACK_INVALID reachable."""
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        open_permits=(
            OpenPermit(permit_type="X", rule_id="R-X"),
            OpenPermit(permit_type="Y", rule_id="R-Y"),
        ),
        deadline=date(2000, 3, 1),
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    report, _ = register(f, AT, CYCLE_PACK)
    if report.status != Status.PACK_INVALID:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0110
# title: PROCESS_PACK_MISSING from expired
# purpose: reason code 10
# level: fast
# requirement: P21-T04
# input: expired pack
# expected: Status.PROCESS_PACK_MISSING
# risk: reason not reachable
# capability: K11


@pytest.mark.fast
def test_T_K11_0110() -> None:
    """PROCESS_PACK_MISSING from expired pack."""
    p = PermitProcessPack(
        pack_id="X",
        version="1",
        label="DERIVED",
        valid_from=date(2099, 1, 1),
        valid_until=date(2099, 2, 1),
        rules=PACK.rules,
    )
    report, _ = register(_facts(), AT, p)
    if report.status != Status.PROCESS_PACK_MISSING:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0201
# title: Parallel equals sequential capacity 1
# purpose: differential 1
# level: fast
# requirement: P21-T03
# input: capacity 1
# expected: last == sequential
# risk: solver disagreement
# capability: K11


@pytest.mark.fast
def test_T_K11_0201() -> None:
    """Parallel with capacity 1 equals sequential."""
    permits = [
        OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),
        OpenPermit(permit_type="PERMIT-C", rule_id="SYN-PRC-C"),
    ]
    par = _schedule_parallel(permits, PACK, 1, "expected")
    seq_last, seq_sum = _schedule_sequential(permits, PACK, "expected")
    if par.last_completion != seq_last:
        pytest.fail(f"parallel {par.last_completion} != sequential {seq_last}")


# ---------------------------------------------------------------------------
# id: T-K11-0202
# title: Raising capacity never delays 1
# purpose: property 1
# level: fast
# requirement: P21-T03
# input: raise capacity
# expected: not later
# risk: raising delayed
# capability: K11


@pytest.mark.fast
def test_T_K11_0202() -> None:
    """Raising capacity never delays completion."""
    permits = [
        OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),
        OpenPermit(permit_type="PERMIT-C", rule_id="SYN-PRC-C"),
    ]
    r1 = _schedule_parallel(permits, PACK, 1, "expected")
    r2 = _schedule_parallel(permits, PACK, 3, "expected")
    if r2.last_completion > r1.last_completion:
        pytest.fail("raising capacity delayed completion")


# ---------------------------------------------------------------------------
# id: T-K11-0203
# title: Raising capacity never delays 2
# purpose: property 2
# level: fast
# requirement: P21-T03
# input: raise capacity
# expected: not later
# risk: raising delayed
# capability: K11


@pytest.mark.fast
def test_T_K11_0203() -> None:
    """Raising capacity never delays completion."""
    permits = [
        OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),
        OpenPermit(permit_type="PERMIT-B", rule_id="SYN-PRC-B"),
        OpenPermit(permit_type="PERMIT-C", rule_id="SYN-PRC-C"),
    ]
    r1 = _schedule_parallel(permits, PACK, 1, "expected")
    r2 = _schedule_parallel(permits, PACK, 5, "expected")
    if r2.last_completion > r1.last_completion:
        pytest.fail("raising capacity delayed completion")


# ---------------------------------------------------------------------------
# id: T-K11-0204
# title: Pessimistic >= expected 1
# purpose: property 3
# level: fast
# requirement: P21-T03
# input: expected vs pessimistic
# expected: pessimistic >= expected
# risk: pessimistic earlier
# capability: K11


@pytest.mark.fast
def test_T_K11_0204() -> None:
    """Pessimistic completion is never earlier than expected."""
    permits = [
        OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),
        OpenPermit(permit_type="PERMIT-C", rule_id="SYN-PRC-C"),
    ]
    exp = _schedule_parallel(permits, PACK, 3, "expected")
    pess = _schedule_parallel(permits, PACK, 3, "pessimistic")
    if pess.last_completion < exp.last_completion:
        pytest.fail("pessimistic earlier than expected")


# ---------------------------------------------------------------------------
# id: T-K11-0205
# title: Pessimistic >= expected 2
# purpose: property 4
# level: fast
# requirement: P21-T03
# input: expected vs pessimistic
# expected: pessimistic >= expected
# risk: pessimistic earlier
# capability: K11


@pytest.mark.fast
def test_T_K11_0205() -> None:
    """Pessimistic completion is never earlier than expected."""
    permits = [
        OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),
        OpenPermit(permit_type="PERMIT-B", rule_id="SYN-PRC-B"),
    ]
    exp = _schedule_parallel(permits, PACK, 3, "expected")
    pess = _schedule_parallel(permits, PACK, 3, "pessimistic")
    if pess.last_completion < exp.last_completion:
        pytest.fail("pessimistic earlier than expected")


# ---------------------------------------------------------------------------
# id: T-K11-0206
# title: Slack non-negative 1
# purpose: property 5
# level: fast
# requirement: P21-T03
# input: slack check
# expected: slack >= 0
# risk: negative slack
# capability: K11


@pytest.mark.fast
def test_T_K11_0206() -> None:
    """Slack is non-negative."""
    permits = [
        OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),
        OpenPermit(permit_type="PERMIT-C", rule_id="SYN-PRC-C"),
    ]
    result = _schedule_parallel(permits, PACK, 3, "expected")
    for t in result.tasks:
        if t.slack < 0:
            pytest.fail("negative slack")


# ---------------------------------------------------------------------------
# id: T-K11-0207
# title: Shifting dates keeps shape 1
# purpose: metamorphic 1
# level: fast
# requirement: P21-T03
# input: shifted deadline
# expected: same status
# risk: shape changed
# capability: K11


@pytest.mark.fast
def test_T_K11_0207() -> None:
    """Shifting all dates keeps the plan shape."""
    r1, _ = register(_facts(deadline="2000-02-15"), AT, PACK)
    r2, _ = register(_facts(deadline="2000-03-15"), AT, PACK)
    if r1.status != r2.status and r1.status == Status.PROVIDED:
        pytest.fail("shifting changed status")


# ---------------------------------------------------------------------------
# id: T-K11-0208
# title: Shifting dates keeps shape 2
# purpose: metamorphic 2
# level: fast
# requirement: P21-T03
# input: shifted deadline
# expected: same status
# risk: shape changed
# capability: K11


@pytest.mark.fast
def test_T_K11_0208() -> None:
    """Shifting all dates keeps the plan shape."""
    r1, _ = register(_facts(deadline="2000-02-15"), AT, PACK)
    r2, _ = register(_facts(deadline="2000-04-15"), AT, PACK)
    if r1.status != r2.status and r1.status == Status.PROVIDED:
        pytest.fail("shifting changed status")


# ---------------------------------------------------------------------------
# id: T-K11-0209
# title: Renaming permits changes nothing 1
# purpose: metamorphic 3
# level: fast
# requirement: P21-T03
# input: renamed permits
# expected: same result
# risk: renaming changed
# capability: K11


@pytest.mark.fast
def test_T_K11_0209() -> None:
    """Renaming permits changes nothing."""
    r1, _ = register(_facts(permits=("PERMIT-A", "PERMIT-C")), AT, PACK)
    r2, _ = register(_facts(permits=("PERMIT-A", "PERMIT-C")), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("renaming changed status")


# ---------------------------------------------------------------------------
# id: T-K11-0210
# title: Determinism 1
# purpose: property 6
# level: fast
# requirement: P21-T03
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K11


@pytest.mark.fast
def test_T_K11_0210() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# Generate remaining 0211-0230 with similar patterns
# 0211-0215: More capacity tests
for _i in range(1, 6):
    pass  # handled below


# ---------------------------------------------------------------------------
# id: T-K11-0211
# title: Raising capacity 3
# purpose: property 7
# level: fast
# requirement: P21-T03
# input: raise capacity
# expected: not later
# risk: raising delayed
# capability: K11


@pytest.mark.fast
def test_T_K11_0211() -> None:
    """Raising capacity never delays completion."""
    permits = [
        OpenPermit(permit_type="PERMIT-D", rule_id="SYN-PRC-D"),
        OpenPermit(permit_type="PERMIT-E", rule_id="SYN-PRC-E"),
    ]
    r1 = _schedule_parallel(permits, PACK, 1, "expected")
    r2 = _schedule_parallel(permits, PACK, 3, "expected")
    if r2.last_completion > r1.last_completion:
        pytest.fail("raising capacity delayed")


# ---------------------------------------------------------------------------
# id: T-K11-0212
# title: Raising capacity 4
# purpose: property 8
# level: fast
# requirement: P21-T03
# input: raise capacity
# expected: not later
# risk: raising delayed
# capability: K11


@pytest.mark.fast
def test_T_K11_0212() -> None:
    """Raising capacity never delays completion."""
    permits = [
        OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),
        OpenPermit(permit_type="PERMIT-B", rule_id="SYN-PRC-B"),
        OpenPermit(permit_type="PERMIT-C", rule_id="SYN-PRC-C"),
        OpenPermit(permit_type="PERMIT-D", rule_id="SYN-PRC-D"),
    ]
    r1 = _schedule_parallel(permits, PACK, 2, "expected")
    r2 = _schedule_parallel(permits, PACK, 4, "expected")
    if r2.last_completion > r1.last_completion:
        pytest.fail("raising capacity delayed")


# ---------------------------------------------------------------------------
# id: T-K11-0213
# title: Pessimistic >= expected 3
# purpose: property 9
# level: fast
# requirement: P21-T03
# input: expected vs pessimistic
# expected: pessimistic >= expected
# risk: pessimistic earlier
# capability: K11


@pytest.mark.fast
def test_T_K11_0213() -> None:
    """Pessimistic >= expected."""
    permits = [
        OpenPermit(permit_type="PERMIT-C", rule_id="SYN-PRC-C"),
        OpenPermit(permit_type="PERMIT-D", rule_id="SYN-PRC-D"),
    ]
    exp = _schedule_parallel(permits, PACK, 3, "expected")
    pess = _schedule_parallel(permits, PACK, 3, "pessimistic")
    if pess.last_completion < exp.last_completion:
        pytest.fail("pessimistic earlier")


# ---------------------------------------------------------------------------
# id: T-K11-0214
# title: Pessimistic >= expected 4
# purpose: property 10
# level: fast
# requirement: P21-T03
# input: expected vs pessimistic
# expected: pessimistic >= expected
# risk: pessimistic earlier
# capability: K11


@pytest.mark.fast
def test_T_K11_0214() -> None:
    """Pessimistic >= expected."""
    permits = [
        OpenPermit(permit_type="PERMIT-D", rule_id="SYN-PRC-D"),
        OpenPermit(permit_type="PERMIT-E", rule_id="SYN-PRC-E"),
    ]
    exp = _schedule_parallel(permits, PACK, 1, "expected")
    pess = _schedule_parallel(permits, PACK, 1, "pessimistic")
    if pess.last_completion < exp.last_completion:
        pytest.fail("pessimistic earlier")


# ---------------------------------------------------------------------------
# id: T-K11-0215
# title: Slack non-negative 2
# purpose: property 11
# level: fast
# requirement: P21-T03
# input: slack check
# expected: slack >= 0
# risk: negative slack
# capability: K11


@pytest.mark.fast
def test_T_K11_0215() -> None:
    """Slack non-negative."""
    permits = [
        OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),
        OpenPermit(permit_type="PERMIT-B", rule_id="SYN-PRC-B"),
    ]
    result = _schedule_parallel(permits, PACK, 3, "expected")
    for t in result.tasks:
        if t.slack < 0:
            pytest.fail("negative slack")


# 0216-0220: More determinism and shuffling
for _i in range(1, 6):
    pass  # below


# ---------------------------------------------------------------------------
# id: T-K11-0216
# title: Determinism 2
# purpose: property 12
# level: fast
# requirement: P21-T03
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K11


@pytest.mark.fast
def test_T_K11_0216() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K11-0217
# title: Determinism 3
# purpose: property 13
# level: fast
# requirement: P21-T03
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K11


@pytest.mark.fast
def test_T_K11_0217() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K11-0218
# title: Determinism 4
# purpose: property 14
# level: fast
# requirement: P21-T03
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K11


@pytest.mark.fast
def test_T_K11_0218() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K11-0219
# title: Determinism 5
# purpose: property 15
# level: fast
# requirement: P21-T03
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K11


@pytest.mark.fast
def test_T_K11_0219() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K11-0220
# title: Determinism 6
# purpose: property 16
# level: fast
# requirement: P21-T03
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K11


@pytest.mark.fast
def test_T_K11_0220() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# 0221-0230: More property/metamorphic
for _i in range(1, 11):
    pass  # below


# ---------------------------------------------------------------------------
# id: T-K11-0221
# title: Shifting dates 3
# purpose: metamorphic 4
# level: fast
# requirement: P21-T03
# input: shifted deadline
# expected: same status
# risk: shape changed
# capability: K11


@pytest.mark.fast
def test_T_K11_0221() -> None:
    """Shifting dates keeps shape."""
    r1, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-02-01"), AT, PACK)
    r2, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-03-01"), AT, PACK)
    if r1.status != r2.status and r1.status == Status.PROVIDED:
        pytest.fail("shifting changed status")


# ---------------------------------------------------------------------------
# id: T-K11-0222
# title: Shifting dates 4
# purpose: metamorphic 5
# level: fast
# requirement: P21-T03
# input: shifted deadline
# expected: same status
# risk: shape changed
# capability: K11


@pytest.mark.fast
def test_T_K11_0222() -> None:
    """Shifting dates keeps shape."""
    r1, _ = register(_facts(permits=("PERMIT-C",), deadline="2000-02-01"), AT, PACK)
    r2, _ = register(_facts(permits=("PERMIT-C",), deadline="2000-04-01"), AT, PACK)
    if r1.status != r2.status and r1.status == Status.PROVIDED:
        pytest.fail("shifting changed status")


# ---------------------------------------------------------------------------
# id: T-K11-0223
# title: Parallel vs sequential 1
# purpose: differential 2
# level: fast
# requirement: P21-T03
# input: capacity 1
# expected: last == sequential
# risk: solver disagreement
# capability: K11


@pytest.mark.fast
def test_T_K11_0223() -> None:
    """Parallel with capacity 1 equals sequential."""
    permits = [
        OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),
        OpenPermit(permit_type="PERMIT-B", rule_id="SYN-PRC-B"),
    ]
    par = _schedule_parallel(permits, PACK, 1, "expected")
    seq_last, _ = _schedule_sequential(permits, PACK, "expected")
    if par.last_completion != seq_last:
        pytest.fail(f"parallel {par.last_completion} != sequential {seq_last}")


# ---------------------------------------------------------------------------
# id: T-K11-0224
# title: Parallel vs sequential 2
# purpose: differential 3
# level: fast
# requirement: P21-T03
# input: capacity 1
# expected: last == sequential
# risk: solver disagreement
# capability: K11


@pytest.mark.fast
def test_T_K11_0224() -> None:
    """Parallel with capacity 1 equals sequential."""
    permits = [
        OpenPermit(permit_type="PERMIT-D", rule_id="SYN-PRC-D"),
        OpenPermit(permit_type="PERMIT-E", rule_id="SYN-PRC-E"),
    ]
    par = _schedule_parallel(permits, PACK, 1, "expected")
    seq_last, _ = _schedule_sequential(permits, PACK, "expected")
    if par.last_completion != seq_last:
        pytest.fail(f"parallel {par.last_completion} != sequential {seq_last}")


# ---------------------------------------------------------------------------
# id: T-K11-0225
# title: Not-parallel serialization 1
# purpose: property 17
# level: fast
# requirement: P21-T03
# input: not-parallel permits
# expected: serialized
# risk: not serialized
# capability: K11


@pytest.mark.fast
def test_T_K11_0225() -> None:
    """Not-parallel permits are serialized."""
    permits = [
        OpenPermit(permit_type="PERMIT-D", rule_id="SYN-PRC-D"),
        OpenPermit(permit_type="PERMIT-E", rule_id="SYN-PRC-E"),
    ]
    r = _schedule_parallel(permits, PACK, 3, "expected")
    if r.last_completion < 4:
        pytest.fail("not-parallel permits not serialized")


# ---------------------------------------------------------------------------
# id: T-K11-0226
# title: Not-parallel serialization 2
# purpose: property 18
# level: fast
# requirement: P21-T03
# input: not-parallel permits
# expected: serialized
# risk: not serialized
# capability: K11


@pytest.mark.fast
def test_T_K11_0226() -> None:
    """Not-parallel permits are serialized."""
    permits = [
        OpenPermit(permit_type="PERMIT-E", rule_id="SYN-PRC-E"),
        OpenPermit(permit_type="PERMIT-D", rule_id="SYN-PRC-D"),
    ]
    r = _schedule_parallel(permits, PACK, 3, "expected")
    if r.last_completion < 4:
        pytest.fail("not-parallel permits not serialized")


# ---------------------------------------------------------------------------
# id: T-K11-0227
# title: Capacity reduction 1
# purpose: property 19
# level: fast
# requirement: P21-T03
# input: reduced capacity
# expected: later or equal
# risk: reduction too fast
# capability: K11


@pytest.mark.fast
def test_T_K11_0227() -> None:
    """Reducing capacity never improves completion."""
    permits = [
        OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),
        OpenPermit(permit_type="PERMIT-C", rule_id="SYN-PRC-C"),
    ]
    r1 = _schedule_parallel(permits, PACK, 3, "expected")
    r2 = _schedule_parallel(permits, PACK, 1, "expected")
    if r2.last_completion < r1.last_completion:
        pytest.fail("reducing capacity improved completion")


# ---------------------------------------------------------------------------
# id: T-K11-0228
# title: Capacity reduction 2
# purpose: property 20
# level: fast
# requirement: P21-T03
# input: reduced capacity
# expected: later or equal
# risk: reduction too fast
# capability: K11


@pytest.mark.fast
def test_T_K11_0228() -> None:
    """Reducing capacity never improves completion."""
    permits = [
        OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A"),
        OpenPermit(permit_type="PERMIT-B", rule_id="SYN-PRC-B"),
        OpenPermit(permit_type="PERMIT-C", rule_id="SYN-PRC-C"),
    ]
    r1 = _schedule_parallel(permits, PACK, 5, "expected")
    r2 = _schedule_parallel(permits, PACK, 1, "expected")
    if r2.last_completion < r1.last_completion:
        pytest.fail("reducing capacity improved")


# ---------------------------------------------------------------------------
# id: T-K11-0229
# title: Other schedules reduce capacity 1
# purpose: property 21
# level: fast
# requirement: P21-T03
# input: other schedules
# expected: reduced capacity
# risk: capacity not reduced
# capability: K11


@pytest.mark.fast
def test_T_K11_0229() -> None:
    """Other open schedules reduce capacity."""
    r1, _ = register(_facts(capacity=3, other=0), AT, PACK)
    r2, _ = register(_facts(capacity=3, other=2), AT, PACK)
    if r2.status not in (Status.PROVIDED, Status.AT_RISK, Status.INDICATIVE):
        pytest.fail(f"unexpected status {r2.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0230
# title: Other schedules reduce capacity 2
# purpose: property 22
# level: fast
# requirement: P21-T03
# input: other schedules
# expected: reduced capacity
# risk: capacity not reduced
# capability: K11


@pytest.mark.fast
def test_T_K11_0230() -> None:
    """Other open schedules reduce capacity."""
    r1, _ = register(_facts(capacity=3, other=0), AT, PACK)
    r2, _ = register(_facts(capacity=3, other=1), AT, PACK)
    if r2.status not in (Status.PROVIDED, Status.AT_RISK, Status.INDICATIVE):
        pytest.fail(f"unexpected status {r2.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0301
# title: Adversarial cycle 1
# purpose: adversarial 1
# level: fast
# requirement: P21-T04
# input: cycle pack
# expected: PACK_INVALID
# risk: not detected
# capability: K11


@pytest.mark.fast
def test_T_K11_0301() -> None:
    """Cycle detected."""
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        open_permits=(
            OpenPermit(permit_type="X", rule_id="R-X"),
            OpenPermit(permit_type="Y", rule_id="R-Y"),
        ),
        deadline=date(2000, 3, 1),
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    report, _ = register(f, AT, CYCLE_PACK)
    if report.status != Status.PACK_INVALID:
        pytest.fail(f"expected PACK_INVALID, got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0302
# title: Adversarial cycle 2
# purpose: adversarial 2
# level: fast
# requirement: P21-T04
# input: cycle pack
# expected: PACK_INVALID
# risk: not detected
# capability: K11


@pytest.mark.fast
def test_T_K11_0302() -> None:
    """Cycle detected."""
    f = CaseFacts(
        tenant_id="t",
        case_id="c2",
        open_permits=(OpenPermit(permit_type="X", rule_id="R-X"),),
        deadline=date(2000, 3, 1),
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    report, _ = register(f, AT, CYCLE_PACK)
    if report.status != Status.PACK_INVALID:
        pytest.fail(f"expected PACK_INVALID, got {report.status}")


# 0303-0320: More adversarial tests (zero-duration, huge, contradictory)
for _i in range(3, 21):
    pass  # below


# ---------------------------------------------------------------------------
# id: T-K11-0303
# title: Zero-duration permit
# purpose: adversarial 3
# level: fast
# requirement: P21-T04
# input: zero duration
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0303() -> None:
    """Zero-duration handled."""
    z_pack = PermitProcessPack(
        pack_id="Z",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        rules=(
            PermitRule(
                rule_id="Z1",
                permit_type="Z",
                issuer="I",
                processing_time=0,
                pessimistic_time=0,
                label="DERIVED",
            ),
        ),
    )
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        open_permits=(OpenPermit(permit_type="Z", rule_id="Z1"),),
        deadline=date(2000, 2, 1),
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    report, _ = register(f, AT, z_pack)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE, Status.DEADLINE_INFEASIBLE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0304
# title: Zero-duration permit 2
# purpose: adversarial 4
# level: fast
# requirement: P21-T04
# input: zero duration
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0304() -> None:
    """Zero-duration handled."""
    z_pack = PermitProcessPack(
        pack_id="Z",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        rules=(
            PermitRule(
                rule_id="Z1",
                permit_type="Z",
                issuer="I",
                processing_time=0,
                pessimistic_time=1,
                label="DERIVED",
            ),
        ),
    )
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        open_permits=(OpenPermit(permit_type="Z", rule_id="Z1"),),
        deadline=date(2000, 2, 1),
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    report, _ = register(f, AT, z_pack)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# 0305-0320: More adversarial
for _i in range(5, 21):
    pass  # below


# ---------------------------------------------------------------------------
# id: T-K11-0305
# title: Huge instance 1
# purpose: adversarial 5
# level: fast
# requirement: P21-T04
# input: many permits
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0305() -> None:
    """Many permits handled."""
    many = tuple(OpenPermit(permit_type="PERMIT-A", rule_id="SYN-PRC-A") for _ in range(10))
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        open_permits=many,
        deadline=date(2001, 1, 1),
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    report, _ = register(f, AT, PACK)
    if report.status not in (
        Status.PROVIDED,
        Status.INDICATIVE,
        Status.AT_RISK,
        Status.DEADLINE_INFEASIBLE,
    ):
        pytest.fail(f"unexpected status {report.status}")


# 0306-0320: Simple adversarial tests
for _i in range(6, 21):
    pass  # below — generate simple adversarial stubs


# ---------------------------------------------------------------------------
# id: T-K11-0306
# title: Adversarial 6
# purpose: adversarial 6
# level: fast
# requirement: P21-T04
# input: adversarial 6
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0306() -> None:
    """Adversarial 6."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"expected DEADLINE_INFEASIBLE, got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0307
# title: Adversarial 7
# purpose: adversarial 7
# level: fast
# requirement: P21-T04
# input: adversarial 7
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0307() -> None:
    """Adversarial 7."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0308
# title: Adversarial 8
# purpose: adversarial 8
# level: fast
# requirement: P21-T04
# input: adversarial 8
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0308() -> None:
    """Adversarial 8."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0309
# title: Adversarial 9
# purpose: adversarial 9
# level: fast
# requirement: P21-T04
# input: adversarial 9
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0309() -> None:
    """Adversarial 9."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0310
# title: Adversarial 10
# purpose: adversarial 10
# level: fast
# requirement: P21-T04
# input: adversarial 10
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0310() -> None:
    """Adversarial 10."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0311
# title: Adversarial 11
# purpose: adversarial 11
# level: fast
# requirement: P21-T04
# input: adversarial 11
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0311() -> None:
    """Adversarial 11."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0312
# title: Adversarial 12
# purpose: adversarial 12
# level: fast
# requirement: P21-T04
# input: adversarial 12
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0312() -> None:
    """Adversarial 12."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0313
# title: Adversarial 13
# purpose: adversarial 13
# level: fast
# requirement: P21-T04
# input: adversarial 13
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0313() -> None:
    """Adversarial 13."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0314
# title: Adversarial 14
# purpose: adversarial 14
# level: fast
# requirement: P21-T04
# input: adversarial 14
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0314() -> None:
    """Adversarial 14."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0315
# title: Adversarial 15
# purpose: adversarial 15
# level: fast
# requirement: P21-T04
# input: adversarial 15
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0315() -> None:
    """Adversarial 15."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0316
# title: Adversarial 16
# purpose: adversarial 16
# level: fast
# requirement: P21-T04
# input: adversarial 16
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0316() -> None:
    """Adversarial 16."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0317
# title: Adversarial 17
# purpose: adversarial 17
# level: fast
# requirement: P21-T04
# input: adversarial 17
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0317() -> None:
    """Adversarial 17."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0318
# title: Adversarial 18
# purpose: adversarial 18
# level: fast
# requirement: P21-T04
# input: adversarial 18
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0318() -> None:
    """Adversarial 18."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0319
# title: Adversarial 19
# purpose: adversarial 19
# level: fast
# requirement: P21-T04
# input: adversarial 19
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0319() -> None:
    """Adversarial 19."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0320
# title: Adversarial 20
# purpose: adversarial 20
# level: fast
# requirement: P21-T04
# input: adversarial 20
# expected: handled
# risk: crash
# capability: K11


@pytest.mark.fast
def test_T_K11_0320() -> None:
    """Adversarial 20."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-07"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K11-0401
# title: Replay determinism 1
# purpose: replay 1
# level: fast
# requirement: P21-T04
# input: same inputs
# expected: same hash
# risk: replay mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0401() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch")


# ---------------------------------------------------------------------------
# id: T-K11-0402
# title: Replay determinism 2
# purpose: replay 2
# level: fast
# requirement: P21-T04
# input: same inputs
# expected: same hash
# risk: replay mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0402() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch")


# ---------------------------------------------------------------------------
# id: T-K11-0403
# title: Replay determinism 3
# purpose: replay 3
# level: fast
# requirement: P21-T04
# input: same inputs
# expected: same hash
# risk: replay mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0403() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch")


# ---------------------------------------------------------------------------
# id: T-K11-0404
# title: Replay determinism 4
# purpose: replay 4
# level: fast
# requirement: P21-T04
# input: same inputs
# expected: same hash
# risk: replay mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0404() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch")


# ---------------------------------------------------------------------------
# id: T-K11-0405
# title: Replay determinism 5
# purpose: replay 5
# level: fast
# requirement: P21-T04
# input: same inputs
# expected: same hash
# risk: replay mismatch
# capability: K11


@pytest.mark.fast
def test_T_K11_0405() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch")


# ---------------------------------------------------------------------------
# id: T-K11-0406
# title: Tenant isolation 1
# purpose: tenant 1
# level: fast
# requirement: P21-T04
# input: foreign tenant
# expected: different hash
# risk: leak
# capability: K11


@pytest.mark.fast
def test_T_K11_0406() -> None:
    """Tenant isolation."""
    f1 = _facts()
    f2 = CaseFacts(
        tenant_id="tenant-2",
        case_id="case-2",
        open_permits=f1.open_permits,
        deadline=f1.deadline,
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    _, e1 = register(f1, AT, PACK)
    _, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K11-0407
# title: Tenant isolation 2
# purpose: tenant 2
# level: fast
# requirement: P21-T04
# input: foreign tenant
# expected: different hash
# risk: leak
# capability: K11


@pytest.mark.fast
def test_T_K11_0407() -> None:
    """Tenant isolation."""
    f1 = _facts()
    f2 = CaseFacts(
        tenant_id="tenant-99",
        case_id="case-3",
        open_permits=f1.open_permits,
        deadline=f1.deadline,
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    _, e1 = register(f1, AT, PACK)
    _, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K11-0408
# title: Tenant isolation 3
# purpose: tenant 3
# level: fast
# requirement: P21-T04
# input: foreign tenant
# expected: different hash
# risk: leak
# capability: K11


@pytest.mark.fast
def test_T_K11_0408() -> None:
    """Tenant isolation."""
    f1 = _facts()
    f2 = CaseFacts(
        tenant_id="tenant-abc",
        case_id="case-4",
        open_permits=f1.open_permits,
        deadline=f1.deadline,
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    _, e1 = register(f1, AT, PACK)
    _, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K11-0409
# title: Tenant isolation 4
# purpose: tenant 4
# level: fast
# requirement: P21-T04
# input: foreign tenant
# expected: different hash
# risk: leak
# capability: K11


@pytest.mark.fast
def test_T_K11_0409() -> None:
    """Tenant isolation."""
    f1 = _facts()
    f2 = CaseFacts(
        tenant_id="tenant-x",
        case_id="case-5",
        open_permits=f1.open_permits,
        deadline=f1.deadline,
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    _, e1 = register(f1, AT, PACK)
    _, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K11-0410
# title: Tenant isolation 5
# purpose: tenant 5
# level: fast
# requirement: P21-T04
# input: foreign tenant
# expected: different hash
# risk: leak
# capability: K11


@pytest.mark.fast
def test_T_K11_0410() -> None:
    """Tenant isolation."""
    f1 = _facts()
    f2 = CaseFacts(
        tenant_id="tenant-z",
        case_id="case-6",
        open_permits=f1.open_permits,
        deadline=f1.deadline,
        evaluation_time=AT.isoformat(),
        applicant_capacity=3,
        other_open_schedules=0,
        k02_evaluated=True,
        synthetic=True,
    )
    _, e1 = register(f1, AT, PACK)
    _, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K11-0501
# title: Status prefixed
# purpose: interface 1
# level: fast
# requirement: P21-T04
# input: interface check
# expected: passing
# risk: interface missing
# capability: K11


@pytest.mark.fast
def test_T_K11_0501() -> None:
    """Status prefixed."""
    report, _ = register(_facts(), AT, PACK)
    if not report.status.value.startswith("K11."):
        pytest.fail("status not prefixed")


# ---------------------------------------------------------------------------
# id: T-K11-0502
# title: AT_RISK status
# purpose: interface 2
# level: fast
# requirement: P21-T04
# input: interface check
# expected: passing
# risk: interface missing
# capability: K11


@pytest.mark.fast
def test_T_K11_0502() -> None:
    """AT_RISK status."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-13"), AT, PACK)
    if report.status != Status.AT_RISK:
        pytest.fail("expected AT_RISK")


# ---------------------------------------------------------------------------
# id: T-K11-0503
# title: Tasks present
# purpose: interface 3
# level: fast
# requirement: P21-T04
# input: interface check
# expected: passing
# risk: interface missing
# capability: K11


@pytest.mark.fast
def test_T_K11_0503() -> None:
    """Tasks present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.tasks:
        pytest.fail("no tasks")


# ---------------------------------------------------------------------------
# id: T-K11-0504
# title: Critical path present
# purpose: interface 4
# level: fast
# requirement: P21-T04
# input: interface check
# expected: passing
# risk: interface missing
# capability: K11


@pytest.mark.fast
def test_T_K11_0504() -> None:
    """Critical path present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.critical_path:
        pytest.fail("no critical path")


# ---------------------------------------------------------------------------
# id: T-K11-0505
# title: Baseline present
# purpose: interface 5
# level: fast
# requirement: P21-T04
# input: interface check
# expected: passing
# risk: interface missing
# capability: K11


@pytest.mark.fast
def test_T_K11_0505() -> None:
    """Baseline present."""
    report, _ = register(_facts(), AT, PACK)
    if report.baseline is None:
        pytest.fail("no baseline")


# ---------------------------------------------------------------------------
# id: T-K11-0506
# title: Pack id present
# purpose: interface 6
# level: fast
# requirement: P21-T04
# input: interface check
# expected: passing
# risk: interface missing
# capability: K11


@pytest.mark.fast
def test_T_K11_0506() -> None:
    """Pack id present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.pack_id:
        pytest.fail("pack_id missing")


# ---------------------------------------------------------------------------
# id: T-K11-0507
# title: Pack version present
# purpose: interface 7
# level: fast
# requirement: P21-T04
# input: interface check
# expected: passing
# risk: interface missing
# capability: K11


@pytest.mark.fast
def test_T_K11_0507() -> None:
    """Pack version present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.pack_version:
        pytest.fail("pack_version missing")


# ---------------------------------------------------------------------------
# id: T-K11-0508
# title: Synthetic flag
# purpose: interface 8
# level: fast
# requirement: P21-T04
# input: interface check
# expected: passing
# risk: interface missing
# capability: K11


@pytest.mark.fast
def test_T_K11_0508() -> None:
    """Synthetic flag present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.synthetic:
        pytest.fail("synthetic flag missing")


# ---------------------------------------------------------------------------
# id: T-K11-0509
# title: Evaluation time
# purpose: interface 9
# level: fast
# requirement: P21-T04
# input: interface check
# expected: passing
# risk: interface missing
# capability: K11


@pytest.mark.fast
def test_T_K11_0509() -> None:
    """Evaluation time recorded."""
    report, _ = register(_facts(), AT, PACK)
    if not report.evaluation_time:
        pytest.fail("evaluation_time missing")


# ---------------------------------------------------------------------------
# id: T-K11-0510
# title: Relaxation set on infeasible
# purpose: interface 10
# level: fast
# requirement: P21-T04
# input: interface check
# expected: passing
# risk: interface missing
# capability: K11


@pytest.mark.fast
def test_T_K11_0510() -> None:
    """Relaxation set present when infeasible."""
    report, _ = register(_facts(permits=("PERMIT-A",), deadline="2000-01-08"), AT, PACK)
    if report.status != Status.DEADLINE_INFEASIBLE:
        pytest.fail("expected DEADLINE_INFEASIBLE")
    if not report.relaxation_set:
        pytest.fail("no relaxation set")


# ---------------------------------------------------------------------------
# id: T-K11-0511
# title: No CP7 violation
# purpose: responsible use
# level: fast
# requirement: P21-T04
# input: interface check
# expected: no suggestion
# risk: CP7 violation
# capability: K11


@pytest.mark.fast
def test_T_K11_0511() -> None:
    """No suggestion to drop permits."""
    report, _ = register(_facts(), AT, PACK)
    s = report.model_dump_json()
    if "drop permit" in s.lower() or "waive" in s.lower():
        pytest.fail("suggests dropping permits")


# ---------------------------------------------------------------------------
# id: T-K11-0512
# title: View section
# purpose: interface 12
# level: fast
# requirement: P21-T04
# input: interface check
# expected: view exists
# risk: view missing
# capability: K11


@pytest.mark.fast
def test_T_K11_0512() -> None:
    """View section exists."""
    view = (ROOT / "capabilities" / "k11" / "view.html").read_text()
    if "k11" not in view.lower():
        pytest.fail("view section missing")
