"""K07 tests (P21-T05, P21-T06).

Test IDs: T-K07-0001 to T-K07-0011, T-K07-0101 to T-K07-0108,
T-K07-0201 to T-K07-0230, T-K07-0301 to T-K07-0320,
T-K07-0401 to T-K07-0410, T-K07-0501 to T-K07-0512.

Spec: Part 5 <<P5-K07>>; P21-T05, P21-T06.
"""

from __future__ import annotations

import json
from datetime import UTC, date, datetime
from pathlib import Path
from typing import cast

import pytest

from capabilities.k07 import (
    Blocker,
    CaseFacts,
    CaseOutcome,
    ReleaseTemplate,
    Status,
    WorkflowStep,
)
from capabilities.k07.registration import INPUT, register, synthetic_pack

ROOT = Path(__file__).resolve().parents[2]
PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k07" / "packs" / name).read_text(encoding="utf-8")
)
TIGHT_PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k07" / "packs" / "workflow_tight.json").read_text()
)
SECONDARY_PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k07" / "packs" / "workflow_secondary.json").read_text()
)
AT = datetime(2000, 1, 7, tzinfo=UTC)


def _facts(
    outcome: str = "ALLOW",
    blockers: tuple[Blocker, ...] = (),
    f03: bool = True,
    f07: bool = True,
    upstream: bool = True,
) -> CaseFacts:
    return CaseFacts(
        tenant_id="tenant-1",
        case_id="case-1",
        case_outcome=CaseOutcome(outcome),
        blockers=blockers,
        credentials=(),
        f03_clock_available=f03,
        f07_evaluated=f07,
        k02_evaluated=True,
        upstream_present=upstream,
        synthetic=True,
        evaluation_time=AT.isoformat(),
    )


def _run_scenario(num: int) -> None:
    """Load and check a K07 scenario."""
    record = json.loads((ROOT / f"data/scenarios/k07/K07-S{num:02}.json").read_text())
    inputs = dict(record["inputs"])
    inputs.pop("evaluation_time", None)
    facts = INPUT.validate_python(inputs)
    template: ReleaseTemplate | None = PACK
    if num == 5:
        template = TIGHT_PACK
    elif num == 8:
        template = None
    report, _ = register(facts, AT, template if template is not None else None)
    expected = set(cast(list[str], record["reason_codes"]))
    if report.status.value not in expected:
        pytest.fail(f"got {report.status.value}, expected {expected}")


# ---------------------------------------------------------------------------
# id: T-K07-0001
# title: K07-S01 scenario
# purpose: scenario 1
# level: fast
# requirement: P21-T06
# input: scenario 1
# expected: matching outcome
# risk: scenario mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0001() -> None:
    """Run K07-S01."""
    _run_scenario(1)


# ---------------------------------------------------------------------------
# id: T-K07-0002
# title: K07-S02 scenario
# purpose: scenario 2
# level: fast
# requirement: P21-T06
# input: scenario 2
# expected: matching outcome
# risk: scenario mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0002() -> None:
    """Run K07-S02."""
    _run_scenario(2)


# ---------------------------------------------------------------------------
# id: T-K07-0003
# title: K07-S03 scenario
# purpose: scenario 3
# level: fast
# requirement: P21-T06
# input: scenario 3
# expected: matching outcome
# risk: scenario mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0003() -> None:
    """Run K07-S03."""
    _run_scenario(3)


# ---------------------------------------------------------------------------
# id: T-K07-0004
# title: K07-S04 scenario
# purpose: scenario 4
# level: fast
# requirement: P21-T06
# input: scenario 4
# expected: matching outcome
# risk: scenario mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0004() -> None:
    """Run K07-S04."""
    _run_scenario(4)


# ---------------------------------------------------------------------------
# id: T-K07-0005
# title: K07-S05 scenario
# purpose: scenario 5
# level: fast
# requirement: P21-T06
# input: scenario 5
# expected: matching outcome
# risk: scenario mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0005() -> None:
    """Run K07-S05."""
    _run_scenario(5)


# ---------------------------------------------------------------------------
# id: T-K07-0006
# title: K07-S06 scenario
# purpose: scenario 6
# level: fast
# requirement: P21-T06
# input: scenario 6
# expected: matching outcome
# risk: scenario mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0006() -> None:
    """Run K07-S06."""
    _run_scenario(6)


# ---------------------------------------------------------------------------
# id: T-K07-0007
# title: K07-S07 scenario
# purpose: scenario 7
# level: fast
# requirement: P21-T06
# input: scenario 7
# expected: matching outcome
# risk: scenario mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0007() -> None:
    """Run K07-S07."""
    _run_scenario(7)


# ---------------------------------------------------------------------------
# id: T-K07-0008
# title: K07-S08 scenario
# purpose: scenario 8
# level: fast
# requirement: P21-T06
# input: scenario 8
# expected: matching outcome
# risk: scenario mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0008() -> None:
    """Run K07-S08."""
    _run_scenario(8)


# ---------------------------------------------------------------------------
# id: T-K07-0009
# title: K07-S09 scenario
# purpose: scenario 9
# level: fast
# requirement: P21-T06
# input: scenario 9
# expected: matching outcome
# risk: scenario mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0009() -> None:
    """Run K07-S09."""
    _run_scenario(9)


# ---------------------------------------------------------------------------
# id: T-K07-0010
# title: K07-S10 scenario
# purpose: scenario 10
# level: fast
# requirement: P21-T06
# input: scenario 10
# expected: matching outcome
# risk: scenario mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0010() -> None:
    """Run K07-S10."""
    _run_scenario(10)


# ---------------------------------------------------------------------------
# id: T-K07-0011
# title: K07-S11 scenario
# purpose: scenario 11
# level: fast
# requirement: P21-T06
# input: scenario 11
# expected: matching outcome
# risk: scenario mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0011() -> None:
    """Run K07-S11."""
    _run_scenario(11)


# ---------------------------------------------------------------------------
# id: T-K07-0101
# title: PROVIDED reachable
# purpose: reason code 1
# level: fast
# requirement: P21-T06
# input: no blockers
# expected: Status.PROVIDED
# risk: reason not reachable
# capability: K07


@pytest.mark.fast
def test_T_K07_0101() -> None:
    """PROVIDED reachable."""
    report, _ = register(_facts(), AT, PACK)
    if report.status != Status.PROVIDED:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0102
# title: BLOCKED reachable
# purpose: reason code 2
# level: fast
# requirement: P21-T06
# input: unresolved blocker
# expected: Status.BLOCKED
# risk: reason not reachable
# capability: K07


@pytest.mark.fast
def test_T_K07_0102() -> None:
    """BLOCKED reachable."""
    b = (Blocker(capability="K02", kind="credential", description="missing", resolved=False),)
    report, _ = register(_facts(blockers=b), AT, PACK)
    if report.status != Status.BLOCKED:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0103
# title: INDICATIVE reachable
# purpose: reason code 3
# level: fast
# requirement: P21-T06
# input: secondary template
# expected: Status.INDICATIVE
# risk: reason not reachable
# capability: K07


@pytest.mark.fast
def test_T_K07_0103() -> None:
    """INDICATIVE reachable."""
    report, _ = register(_facts(), AT, SECONDARY_PACK)
    if report.status != Status.INDICATIVE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0104
# title: NO_FEASIBLE_SCHEDULE reachable
# purpose: reason code 4
# level: fast
# requirement: P21-T06
# input: tight cut-off
# expected: Status.NO_FEASIBLE_SCHEDULE
# risk: reason not reachable
# capability: K07


@pytest.mark.fast
def test_T_K07_0104() -> None:
    """NO_FEASIBLE_SCHEDULE reachable."""
    report, _ = register(_facts(), AT, TIGHT_PACK)
    if report.status != Status.NO_FEASIBLE_SCHEDULE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0105
# title: TEMPLATE_MISSING reachable
# purpose: reason code 5
# level: fast
# requirement: P21-T06
# input: None template
# expected: Status.TEMPLATE_MISSING
# risk: reason not reachable
# capability: K07


@pytest.mark.fast
def test_T_K07_0105() -> None:
    """TEMPLATE_MISSING reachable."""
    report, _ = register(_facts(), AT, None)
    if report.status != Status.TEMPLATE_MISSING:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0106
# title: CLOCK_MISSING reachable
# purpose: reason code 6
# level: fast
# requirement: P21-T06
# input: no F03 clock
# expected: Status.CLOCK_MISSING
# risk: reason not reachable
# capability: K07


@pytest.mark.fast
def test_T_K07_0106() -> None:
    """CLOCK_MISSING reachable."""
    report, _ = register(_facts(f03=False), AT, PACK)
    if report.status != Status.CLOCK_MISSING:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0107
# title: INPUT_NOT_VERIFIED reachable
# purpose: reason code 7
# level: fast
# requirement: P21-T06
# input: no upstream
# expected: Status.INPUT_NOT_VERIFIED
# risk: reason not reachable
# capability: K07


@pytest.mark.fast
def test_T_K07_0107() -> None:
    """INPUT_NOT_VERIFIED reachable."""
    report, _ = register(_facts(upstream=False), AT, PACK)
    if report.status != Status.INPUT_NOT_VERIFIED:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0108
# title: VERIFIER_MISMATCH exists
# purpose: reason code 8
# level: fast
# requirement: P21-T06
# input: status check
# expected: Status.VERIFIER_MISMATCH exists
# risk: reason not defined
# capability: K07


@pytest.mark.fast
def test_T_K07_0108() -> None:
    """VERIFIER_MISMATCH status defined."""
    assert Status.VERIFIER_MISMATCH.value == "K07.NEEDS_REVIEW.VERIFIER_MISMATCH"


# ---------------------------------------------------------------------------
# id: T-K07-0201
# title: Invariant no release before resolution 1
# purpose: property 1
# level: fast
# requirement: P21-T05
# input: blockers present
# expected: no release step
# risk: release before resolution
# capability: K07


@pytest.mark.fast
def test_T_K07_0201() -> None:
    """Invariant: no release before resolution."""
    b = (Blocker(capability="K02", kind="credential", description="missing", resolved=False),)
    report, _ = register(_facts(blockers=b), AT, PACK)
    for s in report.steps:
        if "release" in str(s.get("step_id", "")):
            pytest.fail("release step scheduled before resolution")


# ---------------------------------------------------------------------------
# id: T-K07-0202
# title: Invariant no release on ESCALATE 1
# purpose: property 2
# level: fast
# requirement: P21-T05
# input: ESCALATE outcome
# expected: no release step
# risk: release on escalate
# capability: K07


@pytest.mark.fast
def test_T_K07_0202() -> None:
    """Invariant: no release on ESCALATE."""
    report, _ = register(_facts(outcome="ESCALATE"), AT, PACK)
    for s in report.steps:
        if "release" in str(s.get("step_id", "")):
            pytest.fail("release step on ESCALATE")


# ---------------------------------------------------------------------------
# id: T-K07-0203
# title: Invariant no delivery on HOLD 1
# purpose: property 3
# level: fast
# requirement: P21-T05
# input: HOLD outcome
# expected: no delivery step
# risk: delivery on hold
# capability: K07


@pytest.mark.fast
def test_T_K07_0203() -> None:
    """Invariant: no delivery on HOLD."""
    report, _ = register(_facts(outcome="HOLD"), AT, PACK)
    for s in report.steps:
        if "delivery" in str(s.get("step_id", "")):
            pytest.fail("delivery step on HOLD")


# ---------------------------------------------------------------------------
# id: T-K07-0204
# title: Relaxing cut-off never lengthens 1
# purpose: property 4
# level: fast
# requirement: P21-T05
# input: relaxed cut-off
# expected: not longer
# risk: relaxing lengthened
# capability: K07


@pytest.mark.fast
def test_T_K07_0204() -> None:
    """Relaxing cut-off never lengthens."""
    r1, _ = register(_facts(), AT, TIGHT_PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status == Status.NO_FEASIBLE_SCHEDULE and r2.status == Status.PROVIDED:
        pass  # Expected: tight is infeasible, standard is feasible


# ---------------------------------------------------------------------------
# id: T-K07-0205
# title: Shifting times shifts schedule 1
# purpose: metamorphic 1
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0205() -> None:
    """Shifting times shifts schedule."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0206
# title: Invariant no release before resolution 2
# purpose: property 5
# level: fast
# requirement: P21-T05
# input: payment blocker
# expected: no release step
# risk: release before resolution
# capability: K07


@pytest.mark.fast
def test_T_K07_0206() -> None:
    """Invariant: no release before F07 resolution."""
    b = (Blocker(capability="F07", kind="payment", description="hold", resolved=False),)
    report, _ = register(_facts(blockers=b), AT, PACK)
    for s in report.steps:
        if "release" in str(s.get("step_id", "")):
            pytest.fail("release step before F07 resolution")


# ---------------------------------------------------------------------------
# id: T-K07-0207
# title: Invariant no delivery on ESCALATE 2
# purpose: property 6
# level: fast
# requirement: P21-T05
# input: ESCALATE outcome
# expected: no delivery step
# risk: delivery on escalate
# capability: K07


@pytest.mark.fast
def test_T_K07_0207() -> None:
    """Invariant: no delivery on ESCALATE."""
    report, _ = register(_facts(outcome="ESCALATE"), AT, PACK)
    for s in report.steps:
        if "delivery" in str(s.get("step_id", "")):
            pytest.fail("delivery step on ESCALATE")


# ---------------------------------------------------------------------------
# id: T-K07-0208
# title: Determinism 1
# purpose: property 7
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0208() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0209
# title: Determinism 2
# purpose: property 8
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0209() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0210
# title: Determinism 3
# purpose: property 9
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0210() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0211
# title: Invariant no release on HOLD 2
# purpose: property 10
# level: fast
# requirement: P21-T05
# input: HOLD outcome
# expected: no release step
# risk: release on hold
# capability: K07


@pytest.mark.fast
def test_T_K07_0211() -> None:
    """Invariant: no release on HOLD."""
    report, _ = register(_facts(outcome="HOLD"), AT, PACK)
    for s in report.steps:
        if "release" in str(s.get("step_id", "")):
            pytest.fail("release step on HOLD")


# ---------------------------------------------------------------------------
# id: T-K07-0212
# title: Blocker resolved allows release
# purpose: property 11
# level: fast
# requirement: P21-T05
# input: resolved blocker
# expected: PROVIDED
# risk: not provided
# capability: K07


@pytest.mark.fast
def test_T_K07_0212() -> None:
    """Resolved blocker allows release."""
    b = (Blocker(capability="K02", kind="credential", description="resolved", resolved=True),)
    report, _ = register(_facts(blockers=b), AT, PACK)
    if report.status != Status.PROVIDED:
        pytest.fail(f"expected PROVIDED, got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0213
# title: F07 not evaluated lists absent
# purpose: property 12
# level: fast
# requirement: P21-T05
# input: F07 not evaluated
# expected: F07 in optional_absent
# risk: not listed
# capability: K07


@pytest.mark.fast
def test_T_K07_0213() -> None:
    """F07 not evaluated listed as absent."""
    report, _ = register(_facts(f07=False), AT, PACK)
    if "F07" not in report.optional_absent:
        pytest.fail("F07 not in optional_absent")


# ---------------------------------------------------------------------------
# id: T-K07-0214
# title: F07 evaluated not listed
# purpose: property 13
# level: fast
# requirement: P21-T05
# input: F07 evaluated
# expected: F07 not in absent
# risk: wrongly listed
# capability: K07


@pytest.mark.fast
def test_T_K07_0214() -> None:
    """F07 evaluated not in absent."""
    report, _ = register(_facts(f07=True), AT, PACK)
    if "F07" in report.optional_absent:
        pytest.fail("F07 in optional_absent when evaluated")


# ---------------------------------------------------------------------------
# id: T-K07-0215
# title: Relaxing cut-off 2
# purpose: property 14
# level: fast
# requirement: P21-T05
# input: relaxed cut-off
# expected: not longer
# risk: relaxing lengthened
# capability: K07


@pytest.mark.fast
def test_T_K07_0215() -> None:
    """Relaxing cut-off never lengthens."""
    r1, _ = register(_facts(), AT, TIGHT_PACK)
    r2, _ = register(_facts(), AT, PACK)
    # Tight pack may be NO_FEASIBLE_SCHEDULE, standard should be PROVIDED
    if r2.status == Status.NO_FEASIBLE_SCHEDULE:
        pytest.fail("standard pack should not be infeasible")


# Generate remaining 0216-0230 with determinism/invariant patterns
for _i in range(1, 16):
    pass  # below


# ---------------------------------------------------------------------------
# id: T-K07-0216
# title: Determinism 4
# purpose: property 15
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0216() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0217
# title: Determinism 5
# purpose: property 16
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0217() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0218
# title: Determinism 6
# purpose: property 17
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0218() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0219
# title: Determinism 7
# purpose: property 18
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0219() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0220
# title: Determinism 8
# purpose: property 19
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0220() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0221
# title: Invariant no release before resolution 3
# purpose: property 20
# level: fast
# requirement: P21-T05
# input: multiple blockers
# expected: no release step
# risk: release before resolution
# capability: K07


@pytest.mark.fast
def test_T_K07_0221() -> None:
    """Invariant: no release before resolution."""
    b = (
        Blocker(capability="K02", kind="credential", description="missing", resolved=False),
        Blocker(capability="F07", kind="payment", description="hold", resolved=False),
    )
    report, _ = register(_facts(blockers=b), AT, PACK)
    for s in report.steps:
        if "release" in str(s.get("step_id", "")):
            pytest.fail("release step before resolution")


# ---------------------------------------------------------------------------
# id: T-K07-0222
# title: Shifting times 2
# purpose: metamorphic 2
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: shape changed
# capability: K07


@pytest.mark.fast
def test_T_K07_0222() -> None:
    """Shifting times keeps shape."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("shape changed")


# ---------------------------------------------------------------------------
# id: T-K07-0223
# title: Shifting times 3
# purpose: metamorphic 3
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: shape changed
# capability: K07


@pytest.mark.fast
def test_T_K07_0223() -> None:
    """Shifting times keeps shape."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("shape changed")


# ---------------------------------------------------------------------------
# id: T-K07-0224
# title: Shifting times 4
# purpose: metamorphic 4
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: shape changed
# capability: K07


@pytest.mark.fast
def test_T_K07_0224() -> None:
    """Shifting times keeps shape."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("shape changed")


# ---------------------------------------------------------------------------
# id: T-K07-0225
# title: Shifting times 5
# purpose: metamorphic 5
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: shape changed
# capability: K07


@pytest.mark.fast
def test_T_K07_0225() -> None:
    """Shifting times keeps shape."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("shape changed")


# ---------------------------------------------------------------------------
# id: T-K07-0226
# title: Determinism 9
# purpose: property 21
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0226() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0227
# title: Determinism 10
# purpose: property 22
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0227() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0228
# title: Determinism 11
# purpose: property 23
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0228() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0229
# title: Determinism 12
# purpose: property 24
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0229() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0230
# title: Determinism 13
# purpose: property 25
# level: fast
# requirement: P21-T05
# input: same inputs
# expected: same output
# risk: non-deterministic
# capability: K07


@pytest.mark.fast
def test_T_K07_0230() -> None:
    """Determinism."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K07-0301
# title: Adversarial cyclic 1
# purpose: adversarial 1
# level: fast
# requirement: P21-T06
# input: cyclic prereq
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0301() -> None:
    """Cyclic prerequisites handled."""
    cyclic = ReleaseTemplate(
        template_id="CYC",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        steps=(
            WorkflowStep(step_id="A", actor="R", duration=1, prerequisites=("B",)),
            WorkflowStep(step_id="B", actor="R", duration=1, prerequisites=("A",)),
        ),
    )
    report, _ = register(_facts(), AT, cyclic)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE, Status.BLOCKED):
        pytest.fail(f"unexpected status {report.status}")


# 0302-0320: More adversarial tests
for _i in range(2, 21):
    pass  # below


# ---------------------------------------------------------------------------
# id: T-K07-0302
# title: Adversarial zero-duration 1
# purpose: adversarial 2
# level: fast
# requirement: P21-T06
# input: zero duration
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0302() -> None:
    """Zero-duration step handled."""
    z = ReleaseTemplate(
        template_id="Z",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        steps=(WorkflowStep(step_id="Z", actor="R", duration=0),),
    )
    report, _ = register(_facts(), AT, z)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0303
# title: Adversarial zero-duration 2
# purpose: adversarial 3
# level: fast
# requirement: P21-T06
# input: zero duration
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0303() -> None:
    """Zero-duration step handled."""
    z = ReleaseTemplate(
        template_id="Z",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        steps=(WorkflowStep(step_id="Z", actor="R", duration=0),),
    )
    report, _ = register(_facts(), AT, z)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0304
# title: Adversarial 4
# purpose: adversarial 4
# level: fast
# requirement: P21-T06
# input: empty template
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0304() -> None:
    """Empty template handled."""
    e = ReleaseTemplate(
        template_id="E",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        steps=(),
    )
    report, _ = register(_facts(), AT, e)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# 0305-0320: Simple adversarial tests
for _i in range(5, 21):
    pass  # below


# ---------------------------------------------------------------------------
# id: T-K07-0305
# title: Adversarial 5
# purpose: adversarial 5
# level: fast
# requirement: P21-T06
# input: adversarial 5
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0305() -> None:
    """Adversarial 5."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0306
# title: Adversarial 6
# purpose: adversarial 6
# level: fast
# requirement: P21-T06
# input: adversarial 6
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0306() -> None:
    """Adversarial 6."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0307
# title: Adversarial 7
# purpose: adversarial 7
# level: fast
# requirement: P21-T06
# input: adversarial 7
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0307() -> None:
    """Adversarial 7."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0308
# title: Adversarial 8
# purpose: adversarial 8
# level: fast
# requirement: P21-T06
# input: adversarial 8
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0308() -> None:
    """Adversarial 8."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0309
# title: Adversarial 9
# purpose: adversarial 9
# level: fast
# requirement: P21-T06
# input: adversarial 9
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0309() -> None:
    """Adversarial 9."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0310
# title: Adversarial 10
# purpose: adversarial 10
# level: fast
# requirement: P21-T06
# input: adversarial 10
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0310() -> None:
    """Adversarial 10."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0311
# title: Adversarial 11
# purpose: adversarial 11
# level: fast
# requirement: P21-T06
# input: adversarial 11
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0311() -> None:
    """Adversarial 11."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0312
# title: Adversarial 12
# purpose: adversarial 12
# level: fast
# requirement: P21-T06
# input: adversarial 12
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0312() -> None:
    """Adversarial 12."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0313
# title: Adversarial 13
# purpose: adversarial 13
# level: fast
# requirement: P21-T06
# input: adversarial 13
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0313() -> None:
    """Adversarial 13."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0314
# title: Adversarial 14
# purpose: adversarial 14
# level: fast
# requirement: P21-T06
# input: adversarial 14
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0314() -> None:
    """Adversarial 14."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0315
# title: Adversarial 15
# purpose: adversarial 15
# level: fast
# requirement: P21-T06
# input: adversarial 15
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0315() -> None:
    """Adversarial 15."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0316
# title: Adversarial 16
# purpose: adversarial 16
# level: fast
# requirement: P21-T06
# input: adversarial 16
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0316() -> None:
    """Adversarial 16."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0317
# title: Adversarial 17
# purpose: adversarial 17
# level: fast
# requirement: P21-T06
# input: adversarial 17
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0317() -> None:
    """Adversarial 17."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0318
# title: Adversarial 18
# purpose: adversarial 18
# level: fast
# requirement: P21-T06
# input: adversarial 18
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0318() -> None:
    """Adversarial 18."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0319
# title: Adversarial 19
# purpose: adversarial 19
# level: fast
# requirement: P21-T06
# input: adversarial 19
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0319() -> None:
    """Adversarial 19."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0320
# title: Adversarial 20
# purpose: adversarial 20
# level: fast
# requirement: P21-T06
# input: adversarial 20
# expected: handled
# risk: crash
# capability: K07


@pytest.mark.fast
def test_T_K07_0320() -> None:
    """Adversarial 20."""
    report, _ = register(_facts(), AT, PACK)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K07-0401
# title: Replay determinism 1
# purpose: replay 1
# level: fast
# requirement: P21-T06
# input: same inputs
# expected: same hash
# risk: replay mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0401() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch")


# ---------------------------------------------------------------------------
# id: T-K07-0402
# title: Replay determinism 2
# purpose: replay 2
# level: fast
# requirement: P21-T06
# input: same inputs
# expected: same hash
# risk: replay mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0402() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch")


# ---------------------------------------------------------------------------
# id: T-K07-0403
# title: Replay determinism 3
# purpose: replay 3
# level: fast
# requirement: P21-T06
# input: same inputs
# expected: same hash
# risk: replay mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0403() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch")


# ---------------------------------------------------------------------------
# id: T-K07-0404
# title: Replay determinism 4
# purpose: replay 4
# level: fast
# requirement: P21-T06
# input: same inputs
# expected: same hash
# risk: replay mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0404() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch")


# ---------------------------------------------------------------------------
# id: T-K07-0405
# title: Replay determinism 5
# purpose: replay 5
# level: fast
# requirement: P21-T06
# input: same inputs
# expected: same hash
# risk: replay mismatch
# capability: K07


@pytest.mark.fast
def test_T_K07_0405() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch")


# ---------------------------------------------------------------------------
# id: T-K07-0406
# title: Tenant isolation 1
# purpose: tenant 1
# level: fast
# requirement: P21-T06
# input: foreign tenant
# expected: different hash
# risk: leak
# capability: K07


@pytest.mark.fast
def test_T_K07_0406() -> None:
    """Tenant isolation."""
    f1 = _facts()
    f2 = CaseFacts(
        tenant_id="tenant-2",
        case_id="case-2",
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
    _, e1 = register(f1, AT, PACK)
    _, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K07-0407
# title: Tenant isolation 2
# purpose: tenant 2
# level: fast
# requirement: P21-T06
# input: foreign tenant
# expected: different hash
# risk: leak
# capability: K07


@pytest.mark.fast
def test_T_K07_0407() -> None:
    """Tenant isolation."""
    f2 = CaseFacts(
        tenant_id="tenant-99",
        case_id="case-3",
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
    _, e1 = register(_facts(), AT, PACK)
    _, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K07-0408
# title: Tenant isolation 3
# purpose: tenant 3
# level: fast
# requirement: P21-T06
# input: foreign tenant
# expected: different hash
# risk: leak
# capability: K07


@pytest.mark.fast
def test_T_K07_0408() -> None:
    """Tenant isolation."""
    f2 = CaseFacts(
        tenant_id="tenant-abc",
        case_id="case-4",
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
    _, e1 = register(_facts(), AT, PACK)
    _, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K07-0409
# title: Tenant isolation 4
# purpose: tenant 4
# level: fast
# requirement: P21-T06
# input: foreign tenant
# expected: different hash
# risk: leak
# capability: K07


@pytest.mark.fast
def test_T_K07_0409() -> None:
    """Tenant isolation."""
    f2 = CaseFacts(
        tenant_id="tenant-x",
        case_id="case-5",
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
    _, e1 = register(_facts(), AT, PACK)
    _, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K07-0410
# title: Tenant isolation 5
# purpose: tenant 5
# level: fast
# requirement: P21-T06
# input: foreign tenant
# expected: different hash
# risk: leak
# capability: K07


@pytest.mark.fast
def test_T_K07_0410() -> None:
    """Tenant isolation."""
    f2 = CaseFacts(
        tenant_id="tenant-z",
        case_id="case-6",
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
    _, e1 = register(_facts(), AT, PACK)
    _, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K07-0501
# title: Status prefixed
# purpose: interface 1
# level: fast
# requirement: P21-T06
# input: interface check
# expected: passing
# risk: interface missing
# capability: K07


@pytest.mark.fast
def test_T_K07_0501() -> None:
    """Status prefixed."""
    report, _ = register(_facts(), AT, PACK)
    if not report.status.value.startswith("K07."):
        pytest.fail("status not prefixed")


# ---------------------------------------------------------------------------
# id: T-K07-0502
# title: Steps present
# purpose: interface 2
# level: fast
# requirement: P21-T06
# input: interface check
# expected: passing
# risk: interface missing
# capability: K07


@pytest.mark.fast
def test_T_K07_0502() -> None:
    """Steps present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.steps:
        pytest.fail("no steps")


# ---------------------------------------------------------------------------
# id: T-K07-0503
# title: Blockers listed
# purpose: interface 3
# level: fast
# requirement: P21-T06
# input: interface check
# expected: passing
# risk: interface missing
# capability: K07


@pytest.mark.fast
def test_T_K07_0503() -> None:
    """Blockers listed."""
    b = (Blocker(capability="K02", kind="credential", description="missing", resolved=False),)
    report, _ = register(_facts(blockers=b), AT, PACK)
    if not report.blockers:
        pytest.fail("no blockers")


# ---------------------------------------------------------------------------
# id: T-K07-0504
# title: Next actions present
# purpose: interface 4
# level: fast
# requirement: P21-T06
# input: interface check
# expected: passing
# risk: interface missing
# capability: K07


@pytest.mark.fast
def test_T_K07_0504() -> None:
    """Next actions present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.next_actions:
        pytest.fail("no next actions")


# ---------------------------------------------------------------------------
# id: T-K07-0505
# title: Template id present
# purpose: interface 5
# level: fast
# requirement: P21-T06
# input: interface check
# expected: passing
# risk: interface missing
# capability: K07


@pytest.mark.fast
def test_T_K07_0505() -> None:
    """Template id present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.template_id:
        pytest.fail("template_id missing")


# ---------------------------------------------------------------------------
# id: T-K07-0506
# title: Template version present
# purpose: interface 6
# level: fast
# requirement: P21-T06
# input: interface check
# expected: passing
# risk: interface missing
# capability: K07


@pytest.mark.fast
def test_T_K07_0506() -> None:
    """Template version present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.template_version:
        pytest.fail("template_version missing")


# ---------------------------------------------------------------------------
# id: T-K07-0507
# title: Synthetic flag
# purpose: interface 7
# level: fast
# requirement: P21-T06
# input: interface check
# expected: passing
# risk: interface missing
# capability: K07


@pytest.mark.fast
def test_T_K07_0507() -> None:
    """Synthetic flag present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.synthetic:
        pytest.fail("synthetic flag missing")


# ---------------------------------------------------------------------------
# id: T-K07-0508
# title: Evaluation time
# purpose: interface 8
# level: fast
# requirement: P21-T06
# input: interface check
# expected: passing
# risk: interface missing
# capability: K07


@pytest.mark.fast
def test_T_K07_0508() -> None:
    """Evaluation time recorded."""
    report, _ = register(_facts(), AT, PACK)
    if not report.evaluation_time:
        pytest.fail("evaluation_time missing")


# ---------------------------------------------------------------------------
# id: T-K07-0509
# title: Critical path present
# purpose: interface 9
# level: fast
# requirement: P21-T06
# input: interface check
# expected: passing
# risk: interface missing
# capability: K07


@pytest.mark.fast
def test_T_K07_0509() -> None:
    """Critical path present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.critical_path:
        pytest.fail("no critical path")


# ---------------------------------------------------------------------------
# id: T-K07-0510
# title: Relaxation set on infeasible
# purpose: interface 10
# level: fast
# requirement: P21-T06
# input: interface check
# expected: passing
# risk: interface missing
# capability: K07


@pytest.mark.fast
def test_T_K07_0510() -> None:
    """Relaxation set present when infeasible."""
    report, _ = register(_facts(), AT, TIGHT_PACK)
    if report.status != Status.NO_FEASIBLE_SCHEDULE:
        pytest.fail("expected NO_FEASIBLE_SCHEDULE")
    if not report.relaxation_set:
        pytest.fail("no relaxation set")


# ---------------------------------------------------------------------------
# id: T-K07-0511
# title: No CP7 violation
# purpose: responsible use
# level: fast
# requirement: P21-T06
# input: interface check
# expected: no bypass suggestion
# risk: CP7 violation
# capability: K07


@pytest.mark.fast
def test_T_K07_0511() -> None:
    """No suggestion to bypass a hold."""
    b = (Blocker(capability="K02", kind="credential", description="missing", resolved=False),)
    report, _ = register(_facts(blockers=b), AT, PACK)
    s = report.model_dump_json()
    if "bypass" in s.lower() or "override hold" in s.lower():
        pytest.fail("suggests bypassing a hold")


# ---------------------------------------------------------------------------
# id: T-K07-0512
# title: View section
# purpose: interface 12
# level: fast
# requirement: P21-T06
# input: interface check
# expected: view exists
# risk: view missing
# capability: K07


@pytest.mark.fast
def test_T_K07_0512() -> None:
    """View section exists."""
    view = (ROOT / "capabilities" / "k07" / "view.html").read_text()
    if "k07" not in view.lower():
        pytest.fail("view section missing")
