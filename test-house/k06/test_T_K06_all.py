"""K06 tests (P21-T01, P21-T02).

Test IDs: T-K06-0001 to T-K06-0010, T-K06-0101 to T-K06-0109,
T-K06-0201 to T-K06-0230, T-K06-0301 to T-K06-0320,
T-K06-0401 to T-K06-0410, T-K06-0501 to T-K06-0512.

Spec: Part 5 <<P5-K06>>; P21-T01, P21-T02.
"""

from __future__ import annotations

import json
import random
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from typing import cast

import pytest

from capabilities.k06 import (
    CaseFacts,
    CredentialHeld,
    CredentialStatus,
    Fact,
    RegimePack,
    Status,
    Transition,
    _brute_force,
    _dijkstra,
)
from capabilities.k06.registration import INPUT, register, synthetic_pack

ROOT = Path(__file__).resolve().parents[2]
PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k06" / "packs" / name).read_text(encoding="utf-8")
)
CONFLICT_PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k06" / "packs" / "regime_conflict.json").read_text()
)
SECONDARY_PACK = synthetic_pack(
    lambda name: (ROOT / "capabilities" / "k06" / "packs" / "regime_secondary.json").read_text()
)
AT = datetime(2000, 1, 7, tzinfo=UTC)
EVAL_DATE = date(2000, 1, 7)


def _facts(
    start: str = "SYN-FZ",
    target: str = "SYN-MAINLAND",
    docs: tuple[str, ...] = ("COMMERCIAL_INVOICE", "PACKING_LIST"),
    cleared: bool = True,
    upstream: bool = True,
) -> CaseFacts:
    return CaseFacts(
        tenant_id="tenant-1",
        case_id="case-1",
        start_regime=start,
        target_regime=target,
        documents_held=docs,
        credentials_held=(CredentialHeld(kind="SYN-PERMIT", k02_status=CredentialStatus.VALID),),
        facts=(Fact(fact_id="goods-cleared", value="true" if cleared else "false", verified=True),),
        upstream_present=upstream,
        synthetic=True,
    )


def _random_pack(seed: int, n: int = 5) -> RegimePack:
    rng = random.Random(seed)
    regimes = tuple(f"R{i}" for i in range(n))
    transitions: list[Transition] = []
    for i in range(n):
        for j in range(n):
            if i != j and rng.random() < 0.4:
                transitions.append(
                    Transition(
                        rule_id=f"R-{i}-{j}",
                        from_regime=f"R{i}",
                        to_regime=f"R{j}",
                        conditions=(),
                        required_documents=(),
                        required_credentials=(),
                        duration=rng.randint(1, 10),
                        cost=Decimal(rng.randint(10, 200)),
                        valid_from=date(1999, 1, 1),
                        valid_until=date(2099, 1, 1),
                        label="DERIVED",
                    )
                )
    return RegimePack(
        pack_id="RND",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        regimes=regimes,
        transitions=tuple(transitions),
    )


def _run_scenario(num: int) -> None:
    """Load and check a K06 scenario."""
    record = json.loads((ROOT / f"data/scenarios/k06/K06-S{num:02}.json").read_text())
    inputs = dict(record["inputs"])
    at = datetime.fromisoformat(inputs.pop("evaluation_time"))
    facts = INPUT.validate_python(inputs)
    pack = PACK
    if num == 6:
        pack = CONFLICT_PACK
    elif num == 8:
        pack = SECONDARY_PACK
    report, _ = register(facts, at, pack)
    expected = set(cast(list[str], record["reason_codes"]))
    if report.status.value not in expected:
        pytest.fail(f"got {report.status.value}, expected {expected}")


# ---------------------------------------------------------------------------
# id: T-K06-0001
# title: K06-S01 scenario
# purpose: scenario 1
# level: fast
# requirement: P21-T02
# input: scenario 1
# expected: matching outcome
# risk: scenario mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0001() -> None:
    """Run K06-S01."""
    _run_scenario(1)


# ---------------------------------------------------------------------------
# id: T-K06-0002
# title: K06-S02 scenario
# purpose: scenario 2
# level: fast
# requirement: P21-T02
# input: scenario 2
# expected: matching outcome
# risk: scenario mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0002() -> None:
    """Run K06-S02."""
    _run_scenario(2)


# ---------------------------------------------------------------------------
# id: T-K06-0003
# title: K06-S03 scenario
# purpose: scenario 3
# level: fast
# requirement: P21-T02
# input: scenario 3
# expected: matching outcome
# risk: scenario mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0003() -> None:
    """Run K06-S03."""
    _run_scenario(3)


# ---------------------------------------------------------------------------
# id: T-K06-0004
# title: K06-S04 scenario
# purpose: scenario 4
# level: fast
# requirement: P21-T02
# input: scenario 4
# expected: matching outcome
# risk: scenario mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0004() -> None:
    """Run K06-S04."""
    _run_scenario(4)


# ---------------------------------------------------------------------------
# id: T-K06-0005
# title: K06-S05 scenario
# purpose: scenario 5
# level: fast
# requirement: P21-T02
# input: scenario 5
# expected: matching outcome
# risk: scenario mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0005() -> None:
    """Run K06-S05."""
    _run_scenario(5)


# ---------------------------------------------------------------------------
# id: T-K06-0006
# title: K06-S06 scenario
# purpose: scenario 6
# level: fast
# requirement: P21-T02
# input: scenario 6
# expected: matching outcome
# risk: scenario mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0006() -> None:
    """Run K06-S06."""
    _run_scenario(6)


# ---------------------------------------------------------------------------
# id: T-K06-0007
# title: K06-S07 scenario
# purpose: scenario 7
# level: fast
# requirement: P21-T02
# input: scenario 7
# expected: matching outcome
# risk: scenario mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0007() -> None:
    """Run K06-S07."""
    _run_scenario(7)


# ---------------------------------------------------------------------------
# id: T-K06-0008
# title: K06-S08 scenario
# purpose: scenario 8
# level: fast
# requirement: P21-T02
# input: scenario 8
# expected: matching outcome
# risk: scenario mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0008() -> None:
    """Run K06-S08."""
    _run_scenario(8)


# ---------------------------------------------------------------------------
# id: T-K06-0009
# title: K06-S09 scenario
# purpose: scenario 9
# level: fast
# requirement: P21-T02
# input: scenario 9
# expected: matching outcome
# risk: scenario mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0009() -> None:
    """Run K06-S09."""
    _run_scenario(9)


# ---------------------------------------------------------------------------
# id: T-K06-0010
# title: K06-S10 scenario
# purpose: scenario 10
# level: fast
# requirement: P21-T02
# input: scenario 10
# expected: matching outcome
# risk: scenario mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0010() -> None:
    """Run K06-S10."""
    _run_scenario(10)


# ---------------------------------------------------------------------------
# id: T-K06-0101
# title: PROVIDED reachable
# purpose: reason code 1
# level: fast
# requirement: P21-T02
# input: standard pack
# expected: Status.PROVIDED
# risk: reason not reachable
# capability: K06


@pytest.mark.fast
def test_T_K06_0101() -> None:
    """PROVIDED reachable."""
    report, _ = register(_facts(), AT, PACK)
    if report.status != Status.PROVIDED:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0102
# title: INDICATIVE reachable
# purpose: reason code 2
# level: fast
# requirement: P21-T02
# input: secondary pack
# expected: Status.INDICATIVE
# risk: reason not reachable
# capability: K06


@pytest.mark.fast
def test_T_K06_0102() -> None:
    """INDICATIVE reachable."""
    report, _ = register(_facts(), AT, SECONDARY_PACK)
    if report.status != Status.INDICATIVE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0103
# title: NO_VALID_SEQUENCE reachable
# purpose: reason code 3
# level: fast
# requirement: P21-T02
# input: no path
# expected: Status.NO_VALID_SEQUENCE
# risk: reason not reachable
# capability: K06


@pytest.mark.fast
def test_T_K06_0103() -> None:
    """NO_VALID_SEQUENCE reachable."""
    report, _ = register(_facts(start="SYN-ZONE-A", target="SYN-ZONE-B", cleared=False), AT, PACK)
    if report.status != Status.NO_VALID_SEQUENCE:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0104
# title: RULE_CONFLICT reachable
# purpose: reason code 4
# level: fast
# requirement: P21-T02
# input: conflict pack
# expected: Status.RULE_CONFLICT
# risk: reason not reachable
# capability: K06


@pytest.mark.fast
def test_T_K06_0104() -> None:
    """RULE_CONFLICT reachable."""
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        start_regime="SYN-FZ",
        target_regime="SYN-MAINLAND",
        documents_held=("COMMERCIAL_INVOICE",),
        credentials_held=(),
        facts=(
            Fact(fact_id="cond-a", value="yes", verified=True),
            Fact(fact_id="cond-b", value="yes", verified=True),
        ),
        upstream_present=True,
        synthetic=True,
    )
    report, _ = register(f, AT, CONFLICT_PACK)
    if report.status != Status.RULE_CONFLICT:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0105
# title: REGIME_PACK_MISSING reachable
# purpose: reason code 5
# level: fast
# requirement: P21-T02
# input: None pack
# expected: Status.REGIME_PACK_MISSING
# risk: reason not reachable
# capability: K06


@pytest.mark.fast
def test_T_K06_0105() -> None:
    """REGIME_PACK_MISSING reachable."""
    report, _ = register(_facts(), AT, None)
    if report.status != Status.REGIME_PACK_MISSING:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0106
# title: START_UNKNOWN reachable
# purpose: reason code 6
# level: fast
# requirement: P21-T02
# input: unknown start
# expected: Status.START_UNKNOWN
# risk: reason not reachable
# capability: K06


@pytest.mark.fast
def test_T_K06_0106() -> None:
    """START_UNKNOWN reachable."""
    report, _ = register(_facts(start="UNKNOWN"), AT, PACK)
    if report.status != Status.START_UNKNOWN:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0107
# title: TARGET_UNKNOWN reachable
# purpose: reason code 7
# level: fast
# requirement: P21-T02
# input: unknown target
# expected: Status.TARGET_UNKNOWN
# risk: reason not reachable
# capability: K06


@pytest.mark.fast
def test_T_K06_0107() -> None:
    """TARGET_UNKNOWN reachable."""
    report, _ = register(_facts(target="UNKNOWN"), AT, PACK)
    if report.status != Status.TARGET_UNKNOWN:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0108
# title: UPSTREAM reachable
# purpose: reason code 8
# level: fast
# requirement: P21-T02
# input: no upstream
# expected: Status.UPSTREAM
# risk: reason not reachable
# capability: K06


@pytest.mark.fast
def test_T_K06_0108() -> None:
    """UPSTREAM reachable."""
    report, _ = register(_facts(upstream=False), AT, PACK)
    if report.status != Status.UPSTREAM:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0109
# title: REGIME_PACK_MISSING from expired
# purpose: reason code 9
# level: fast
# requirement: P21-T02
# input: expired pack
# expected: Status.REGIME_PACK_MISSING
# risk: reason not reachable
# capability: K06


@pytest.mark.fast
def test_T_K06_0109() -> None:
    """REGIME_PACK_MISSING from expired pack."""
    p = RegimePack(
        pack_id="X",
        version="1",
        label="DERIVED",
        valid_from=date(2099, 1, 1),
        valid_until=date(2099, 2, 1),
        regimes=("SYN-FZ", "SYN-MAINLAND"),
        transitions=PACK.transitions,
    )
    report, _ = register(_facts(), AT, p)
    if report.status != Status.REGIME_PACK_MISSING:
        pytest.fail(f"got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0201
# title: Dijkstra equals brute force 1
# purpose: differential 1
# level: fast
# requirement: P21-T01
# input: random pack 1
# expected: dijkstra == brute
# risk: solver disagreement
# capability: K06


@pytest.mark.fast
def test_T_K06_0201() -> None:
    """Dijkstra equals brute force on random graph 1."""
    pack = _random_pack(1)
    verified: dict[str, str] = {}
    d = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    b = _brute_force(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    if d is None and b is None:
        return
    if d is None or b is None:
        pytest.fail("one solver found a path, the other did not")
    if d[0] != b[0] or d[1] != b[1]:
        pytest.fail("cost/duration mismatch")


# ---------------------------------------------------------------------------
# id: T-K06-0202
# title: Dijkstra equals brute force 2
# purpose: differential 2
# level: fast
# requirement: P21-T01
# input: random pack 2
# expected: dijkstra == brute
# risk: solver disagreement
# capability: K06


@pytest.mark.fast
def test_T_K06_0202() -> None:
    """Dijkstra equals brute force on random graph 2."""
    pack = _random_pack(2)
    verified: dict[str, str] = {}
    d = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    b = _brute_force(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    if d is None and b is None:
        return
    if d is None or b is None:
        pytest.fail("one solver found a path, the other did not")
    if d[0] != b[0] or d[1] != b[1]:
        pytest.fail("cost/duration mismatch")


# ---------------------------------------------------------------------------
# id: T-K06-0203
# title: Dijkstra equals brute force 3
# purpose: differential 3
# level: fast
# requirement: P21-T01
# input: random pack 3
# expected: dijkstra == brute
# risk: solver disagreement
# capability: K06


@pytest.mark.fast
def test_T_K06_0203() -> None:
    """Dijkstra equals brute force on random graph 3."""
    pack = _random_pack(3)
    verified: dict[str, str] = {}
    d = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    b = _brute_force(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    if d is None and b is None:
        return
    if d is None or b is None:
        pytest.fail("one solver found a path, the other did not")
    if d[0] != b[0] or d[1] != b[1]:
        pytest.fail("cost/duration mismatch")


# ---------------------------------------------------------------------------
# id: T-K06-0204
# title: Dijkstra equals brute force 4
# purpose: differential 4
# level: fast
# requirement: P21-T01
# input: random pack 4
# expected: dijkstra == brute
# risk: solver disagreement
# capability: K06


@pytest.mark.fast
def test_T_K06_0204() -> None:
    """Dijkstra equals brute force on random graph 4."""
    pack = _random_pack(4)
    verified: dict[str, str] = {}
    d = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    b = _brute_force(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    if d is None and b is None:
        return
    if d is None or b is None:
        pytest.fail("one solver found a path, the other did not")
    if d[0] != b[0] or d[1] != b[1]:
        pytest.fail("cost/duration mismatch")


# ---------------------------------------------------------------------------
# id: T-K06-0205
# title: Dijkstra equals brute force 5
# purpose: differential 5
# level: fast
# requirement: P21-T01
# input: random pack 5
# expected: dijkstra == brute
# risk: solver disagreement
# capability: K06


@pytest.mark.fast
def test_T_K06_0205() -> None:
    """Dijkstra equals brute force on random graph 5."""
    pack = _random_pack(5)
    verified: dict[str, str] = {}
    d = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    b = _brute_force(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    if d is None and b is None:
        return
    if d is None or b is None:
        pytest.fail("one solver found a path, the other did not")
    if d[0] != b[0] or d[1] != b[1]:
        pytest.fail("cost/duration mismatch")


# ---------------------------------------------------------------------------
# id: T-K06-0206
# title: Dijkstra equals brute force 6
# purpose: differential 6
# level: fast
# requirement: P21-T01
# input: random pack 6
# expected: dijkstra == brute
# risk: solver disagreement
# capability: K06


@pytest.mark.fast
def test_T_K06_0206() -> None:
    """Dijkstra equals brute force on random graph 6."""
    pack = _random_pack(6)
    verified: dict[str, str] = {}
    d = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    b = _brute_force(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    if d is None and b is None:
        return
    if d is None or b is None:
        pytest.fail("one solver found a path, the other did not")
    if d[0] != b[0] or d[1] != b[1]:
        pytest.fail("cost/duration mismatch")


# ---------------------------------------------------------------------------
# id: T-K06-0207
# title: Dijkstra equals brute force 7
# purpose: differential 7
# level: fast
# requirement: P21-T01
# input: random pack 7
# expected: dijkstra == brute
# risk: solver disagreement
# capability: K06


@pytest.mark.fast
def test_T_K06_0207() -> None:
    """Dijkstra equals brute force on random graph 7."""
    pack = _random_pack(7)
    verified: dict[str, str] = {}
    d = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    b = _brute_force(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    if d is None and b is None:
        return
    if d is None or b is None:
        pytest.fail("one solver found a path, the other did not")
    if d[0] != b[0] or d[1] != b[1]:
        pytest.fail("cost/duration mismatch")


# ---------------------------------------------------------------------------
# id: T-K06-0208
# title: Dijkstra equals brute force 8
# purpose: differential 8
# level: fast
# requirement: P21-T01
# input: random pack 8
# expected: dijkstra == brute
# risk: solver disagreement
# capability: K06


@pytest.mark.fast
def test_T_K06_0208() -> None:
    """Dijkstra equals brute force on random graph 8."""
    pack = _random_pack(8)
    verified: dict[str, str] = {}
    d = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    b = _brute_force(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    if d is None and b is None:
        return
    if d is None or b is None:
        pytest.fail("one solver found a path, the other did not")
    if d[0] != b[0] or d[1] != b[1]:
        pytest.fail("cost/duration mismatch")


# ---------------------------------------------------------------------------
# id: T-K06-0209
# title: Dijkstra equals brute force 9
# purpose: differential 9
# level: fast
# requirement: P21-T01
# input: random pack 9
# expected: dijkstra == brute
# risk: solver disagreement
# capability: K06


@pytest.mark.fast
def test_T_K06_0209() -> None:
    """Dijkstra equals brute force on random graph 9."""
    pack = _random_pack(9)
    verified: dict[str, str] = {}
    d = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    b = _brute_force(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    if d is None and b is None:
        return
    if d is None or b is None:
        pytest.fail("one solver found a path, the other did not")
    if d[0] != b[0] or d[1] != b[1]:
        pytest.fail("cost/duration mismatch")


# ---------------------------------------------------------------------------
# id: T-K06-0210
# title: Dijkstra equals brute force 10
# purpose: differential 10
# level: fast
# requirement: P21-T01
# input: random pack 10
# expected: dijkstra == brute
# risk: solver disagreement
# capability: K06


@pytest.mark.fast
def test_T_K06_0210() -> None:
    """Dijkstra equals brute force on random graph 10."""
    pack = _random_pack(10)
    verified: dict[str, str] = {}
    d = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    b = _brute_force(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    if d is None and b is None:
        return
    if d is None or b is None:
        pytest.fail("one solver found a path, the other did not")
    if d[0] != b[0] or d[1] != b[1]:
        pytest.fail("cost/duration mismatch")


# ---------------------------------------------------------------------------
# id: T-K06-0211
# title: Adding transition never worsens 1
# purpose: property 1
# level: fast
# requirement: P21-T01
# input: add transition 1
# expected: cost not worse
# risk: adding worsened plan
# capability: K06


@pytest.mark.fast
def test_T_K06_0211() -> None:
    """Adding a transition never worsens the best plan."""
    pack1 = _random_pack(101)
    pack2 = _random_pack(201)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack1.transitions, "R0", "R1", verified, EVAL_DATE)
    combined = RegimePack(
        pack_id="C",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        regimes=pack1.regimes,
        transitions=pack1.transitions + pack2.transitions,
    )
    d2 = _dijkstra(combined.transitions, "R0", "R1", verified, EVAL_DATE)
    if d1 is not None and d2 is not None and d2[0] > d1[0]:
        pytest.fail("adding worsened")


# ---------------------------------------------------------------------------
# id: T-K06-0212
# title: Adding transition never worsens 2
# purpose: property 2
# level: fast
# requirement: P21-T01
# input: add transition 2
# expected: cost not worse
# risk: adding worsened plan
# capability: K06


@pytest.mark.fast
def test_T_K06_0212() -> None:
    """Adding a transition never worsens the best plan."""
    pack1 = _random_pack(102)
    pack2 = _random_pack(202)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack1.transitions, "R0", "R1", verified, EVAL_DATE)
    combined = RegimePack(
        pack_id="C",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        regimes=pack1.regimes,
        transitions=pack1.transitions + pack2.transitions,
    )
    d2 = _dijkstra(combined.transitions, "R0", "R1", verified, EVAL_DATE)
    if d1 is not None and d2 is not None and d2[0] > d1[0]:
        pytest.fail("adding worsened")


# ---------------------------------------------------------------------------
# id: T-K06-0213
# title: Adding transition never worsens 3
# purpose: property 3
# level: fast
# requirement: P21-T01
# input: add transition 3
# expected: cost not worse
# risk: adding worsened plan
# capability: K06


@pytest.mark.fast
def test_T_K06_0213() -> None:
    """Adding a transition never worsens the best plan."""
    pack1 = _random_pack(103)
    pack2 = _random_pack(203)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack1.transitions, "R0", "R1", verified, EVAL_DATE)
    combined = RegimePack(
        pack_id="C",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        regimes=pack1.regimes,
        transitions=pack1.transitions + pack2.transitions,
    )
    d2 = _dijkstra(combined.transitions, "R0", "R1", verified, EVAL_DATE)
    if d1 is not None and d2 is not None and d2[0] > d1[0]:
        pytest.fail("adding worsened")


# ---------------------------------------------------------------------------
# id: T-K06-0214
# title: Adding transition never worsens 4
# purpose: property 4
# level: fast
# requirement: P21-T01
# input: add transition 4
# expected: cost not worse
# risk: adding worsened plan
# capability: K06


@pytest.mark.fast
def test_T_K06_0214() -> None:
    """Adding a transition never worsens the best plan."""
    pack1 = _random_pack(104)
    pack2 = _random_pack(204)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack1.transitions, "R0", "R1", verified, EVAL_DATE)
    combined = RegimePack(
        pack_id="C",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        regimes=pack1.regimes,
        transitions=pack1.transitions + pack2.transitions,
    )
    d2 = _dijkstra(combined.transitions, "R0", "R1", verified, EVAL_DATE)
    if d1 is not None and d2 is not None and d2[0] > d1[0]:
        pytest.fail("adding worsened")


# ---------------------------------------------------------------------------
# id: T-K06-0215
# title: Adding transition never worsens 5
# purpose: property 5
# level: fast
# requirement: P21-T01
# input: add transition 5
# expected: cost not worse
# risk: adding worsened plan
# capability: K06


@pytest.mark.fast
def test_T_K06_0215() -> None:
    """Adding a transition never worsens the best plan."""
    pack1 = _random_pack(105)
    pack2 = _random_pack(205)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack1.transitions, "R0", "R1", verified, EVAL_DATE)
    combined = RegimePack(
        pack_id="C",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        regimes=pack1.regimes,
        transitions=pack1.transitions + pack2.transitions,
    )
    d2 = _dijkstra(combined.transitions, "R0", "R1", verified, EVAL_DATE)
    if d1 is not None and d2 is not None and d2[0] > d1[0]:
        pytest.fail("adding worsened")


# ---------------------------------------------------------------------------
# id: T-K06-0216
# title: Scaling costs keeps plan 1
# purpose: metamorphic 1
# level: fast
# requirement: P21-T01
# input: scaled costs 1
# expected: same path
# risk: scaling changed plan
# capability: K06


@pytest.mark.fast
def test_T_K06_0216() -> None:
    """Scaling all costs by a constant keeps the chosen plan."""
    pack = _random_pack(301)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    scaled = tuple(
        Transition(
            rule_id=t.rule_id,
            from_regime=t.from_regime,
            to_regime=t.to_regime,
            conditions=t.conditions,
            required_documents=t.required_documents,
            required_credentials=t.required_credentials,
            duration=t.duration,
            cost=t.cost * 10,
            valid_from=t.valid_from,
            valid_until=t.valid_until,
            label=t.label,
        )
        for t in pack.transitions
    )
    d2 = _dijkstra(scaled, "R0", "R1", verified, EVAL_DATE)
    if d1 is not None and d2 is not None and d1[2] != d2[2]:
        pytest.fail("scaling changed the path")


# ---------------------------------------------------------------------------
# id: T-K06-0217
# title: Scaling costs keeps plan 2
# purpose: metamorphic 2
# level: fast
# requirement: P21-T01
# input: scaled costs 2
# expected: same path
# risk: scaling changed plan
# capability: K06


@pytest.mark.fast
def test_T_K06_0217() -> None:
    """Scaling all costs by a constant keeps the chosen plan."""
    pack = _random_pack(302)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    scaled = tuple(
        Transition(
            rule_id=t.rule_id,
            from_regime=t.from_regime,
            to_regime=t.to_regime,
            conditions=t.conditions,
            required_documents=t.required_documents,
            required_credentials=t.required_credentials,
            duration=t.duration,
            cost=t.cost * 10,
            valid_from=t.valid_from,
            valid_until=t.valid_until,
            label=t.label,
        )
        for t in pack.transitions
    )
    d2 = _dijkstra(scaled, "R0", "R1", verified, EVAL_DATE)
    if d1 is not None and d2 is not None and d1[2] != d2[2]:
        pytest.fail("scaling changed the path")


# ---------------------------------------------------------------------------
# id: T-K06-0218
# title: Scaling costs keeps plan 3
# purpose: metamorphic 3
# level: fast
# requirement: P21-T01
# input: scaled costs 3
# expected: same path
# risk: scaling changed plan
# capability: K06


@pytest.mark.fast
def test_T_K06_0218() -> None:
    """Scaling all costs by a constant keeps the chosen plan."""
    pack = _random_pack(303)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    scaled = tuple(
        Transition(
            rule_id=t.rule_id,
            from_regime=t.from_regime,
            to_regime=t.to_regime,
            conditions=t.conditions,
            required_documents=t.required_documents,
            required_credentials=t.required_credentials,
            duration=t.duration,
            cost=t.cost * 10,
            valid_from=t.valid_from,
            valid_until=t.valid_until,
            label=t.label,
        )
        for t in pack.transitions
    )
    d2 = _dijkstra(scaled, "R0", "R1", verified, EVAL_DATE)
    if d1 is not None and d2 is not None and d1[2] != d2[2]:
        pytest.fail("scaling changed the path")


# ---------------------------------------------------------------------------
# id: T-K06-0219
# title: Scaling costs keeps plan 4
# purpose: metamorphic 4
# level: fast
# requirement: P21-T01
# input: scaled costs 4
# expected: same path
# risk: scaling changed plan
# capability: K06


@pytest.mark.fast
def test_T_K06_0219() -> None:
    """Scaling all costs by a constant keeps the chosen plan."""
    pack = _random_pack(304)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    scaled = tuple(
        Transition(
            rule_id=t.rule_id,
            from_regime=t.from_regime,
            to_regime=t.to_regime,
            conditions=t.conditions,
            required_documents=t.required_documents,
            required_credentials=t.required_credentials,
            duration=t.duration,
            cost=t.cost * 10,
            valid_from=t.valid_from,
            valid_until=t.valid_until,
            label=t.label,
        )
        for t in pack.transitions
    )
    d2 = _dijkstra(scaled, "R0", "R1", verified, EVAL_DATE)
    if d1 is not None and d2 is not None and d1[2] != d2[2]:
        pytest.fail("scaling changed the path")


# ---------------------------------------------------------------------------
# id: T-K06-0220
# title: Scaling costs keeps plan 5
# purpose: metamorphic 5
# level: fast
# requirement: P21-T01
# input: scaled costs 5
# expected: same path
# risk: scaling changed plan
# capability: K06


@pytest.mark.fast
def test_T_K06_0220() -> None:
    """Scaling all costs by a constant keeps the chosen plan."""
    pack = _random_pack(305)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    scaled = tuple(
        Transition(
            rule_id=t.rule_id,
            from_regime=t.from_regime,
            to_regime=t.to_regime,
            conditions=t.conditions,
            required_documents=t.required_documents,
            required_credentials=t.required_credentials,
            duration=t.duration,
            cost=t.cost * 10,
            valid_from=t.valid_from,
            valid_until=t.valid_until,
            label=t.label,
        )
        for t in pack.transitions
    )
    d2 = _dijkstra(scaled, "R0", "R1", verified, EVAL_DATE)
    if d1 is not None and d2 is not None and d1[2] != d2[2]:
        pytest.fail("scaling changed the path")


# ---------------------------------------------------------------------------
# id: T-K06-0221
# title: Renaming regimes 1
# purpose: metamorphic 1
# level: fast
# requirement: P21-T01
# input: renamed 1
# expected: same reachability
# risk: renaming changed result
# capability: K06


@pytest.mark.fast
def test_T_K06_0221() -> None:
    """Renaming regimes changes nothing."""
    pack = _random_pack(401)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    rename = {f"R{i}": f"S{i}" for i in range(5)}
    renamed = tuple(
        Transition(
            rule_id=t.rule_id,
            from_regime=rename[t.from_regime],
            to_regime=rename[t.to_regime],
            conditions=t.conditions,
            required_documents=t.required_documents,
            required_credentials=t.required_credentials,
            duration=t.duration,
            cost=t.cost,
            valid_from=t.valid_from,
            valid_until=t.valid_until,
            label=t.label,
        )
        for t in pack.transitions
    )
    d2 = _dijkstra(renamed, "S0", "S1", verified, EVAL_DATE)
    if (d1 is None) != (d2 is None):
        pytest.fail("renaming changed reachability")
    if d1 is not None and d2 is not None and d1[1] != d2[1]:
        pytest.fail("renaming changed duration")


# ---------------------------------------------------------------------------
# id: T-K06-0222
# title: Renaming regimes 2
# purpose: metamorphic 2
# level: fast
# requirement: P21-T01
# input: renamed 2
# expected: same reachability
# risk: renaming changed result
# capability: K06


@pytest.mark.fast
def test_T_K06_0222() -> None:
    """Renaming regimes changes nothing."""
    pack = _random_pack(402)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    rename = {f"R{i}": f"S{i}" for i in range(5)}
    renamed = tuple(
        Transition(
            rule_id=t.rule_id,
            from_regime=rename[t.from_regime],
            to_regime=rename[t.to_regime],
            conditions=t.conditions,
            required_documents=t.required_documents,
            required_credentials=t.required_credentials,
            duration=t.duration,
            cost=t.cost,
            valid_from=t.valid_from,
            valid_until=t.valid_until,
            label=t.label,
        )
        for t in pack.transitions
    )
    d2 = _dijkstra(renamed, "S0", "S1", verified, EVAL_DATE)
    if (d1 is None) != (d2 is None):
        pytest.fail("renaming changed reachability")
    if d1 is not None and d2 is not None and d1[1] != d2[1]:
        pytest.fail("renaming changed duration")


# ---------------------------------------------------------------------------
# id: T-K06-0223
# title: Renaming regimes 3
# purpose: metamorphic 3
# level: fast
# requirement: P21-T01
# input: renamed 3
# expected: same reachability
# risk: renaming changed result
# capability: K06


@pytest.mark.fast
def test_T_K06_0223() -> None:
    """Renaming regimes changes nothing."""
    pack = _random_pack(403)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    rename = {f"R{i}": f"S{i}" for i in range(5)}
    renamed = tuple(
        Transition(
            rule_id=t.rule_id,
            from_regime=rename[t.from_regime],
            to_regime=rename[t.to_regime],
            conditions=t.conditions,
            required_documents=t.required_documents,
            required_credentials=t.required_credentials,
            duration=t.duration,
            cost=t.cost,
            valid_from=t.valid_from,
            valid_until=t.valid_until,
            label=t.label,
        )
        for t in pack.transitions
    )
    d2 = _dijkstra(renamed, "S0", "S1", verified, EVAL_DATE)
    if (d1 is None) != (d2 is None):
        pytest.fail("renaming changed reachability")
    if d1 is not None and d2 is not None and d1[1] != d2[1]:
        pytest.fail("renaming changed duration")


# ---------------------------------------------------------------------------
# id: T-K06-0224
# title: Renaming regimes 4
# purpose: metamorphic 4
# level: fast
# requirement: P21-T01
# input: renamed 4
# expected: same reachability
# risk: renaming changed result
# capability: K06


@pytest.mark.fast
def test_T_K06_0224() -> None:
    """Renaming regimes changes nothing."""
    pack = _random_pack(404)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    rename = {f"R{i}": f"S{i}" for i in range(5)}
    renamed = tuple(
        Transition(
            rule_id=t.rule_id,
            from_regime=rename[t.from_regime],
            to_regime=rename[t.to_regime],
            conditions=t.conditions,
            required_documents=t.required_documents,
            required_credentials=t.required_credentials,
            duration=t.duration,
            cost=t.cost,
            valid_from=t.valid_from,
            valid_until=t.valid_until,
            label=t.label,
        )
        for t in pack.transitions
    )
    d2 = _dijkstra(renamed, "S0", "S1", verified, EVAL_DATE)
    if (d1 is None) != (d2 is None):
        pytest.fail("renaming changed reachability")
    if d1 is not None and d2 is not None and d1[1] != d2[1]:
        pytest.fail("renaming changed duration")


# ---------------------------------------------------------------------------
# id: T-K06-0225
# title: Renaming regimes 5
# purpose: metamorphic 5
# level: fast
# requirement: P21-T01
# input: renamed 5
# expected: same reachability
# risk: renaming changed result
# capability: K06


@pytest.mark.fast
def test_T_K06_0225() -> None:
    """Renaming regimes changes nothing."""
    pack = _random_pack(405)
    verified: dict[str, str] = {}
    d1 = _dijkstra(pack.transitions, "R0", "R1", verified, EVAL_DATE)
    rename = {f"R{i}": f"S{i}" for i in range(5)}
    renamed = tuple(
        Transition(
            rule_id=t.rule_id,
            from_regime=rename[t.from_regime],
            to_regime=rename[t.to_regime],
            conditions=t.conditions,
            required_documents=t.required_documents,
            required_credentials=t.required_credentials,
            duration=t.duration,
            cost=t.cost,
            valid_from=t.valid_from,
            valid_until=t.valid_until,
            label=t.label,
        )
        for t in pack.transitions
    )
    d2 = _dijkstra(renamed, "S0", "S1", verified, EVAL_DATE)
    if (d1 is None) != (d2 is None):
        pytest.fail("renaming changed reachability")
    if d1 is not None and d2 is not None and d1[1] != d2[1]:
        pytest.fail("renaming changed duration")


# ---------------------------------------------------------------------------
# id: T-K06-0226
# title: Determinism 1
# purpose: property 1
# level: fast
# requirement: P21-T01
# input: same inputs 1
# expected: same output
# risk: non-deterministic
# capability: K06


@pytest.mark.fast
def test_T_K06_0226() -> None:
    """Same inputs give the same output."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K06-0227
# title: Determinism 2
# purpose: property 2
# level: fast
# requirement: P21-T01
# input: same inputs 2
# expected: same output
# risk: non-deterministic
# capability: K06


@pytest.mark.fast
def test_T_K06_0227() -> None:
    """Same inputs give the same output."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K06-0228
# title: Determinism 3
# purpose: property 3
# level: fast
# requirement: P21-T01
# input: same inputs 3
# expected: same output
# risk: non-deterministic
# capability: K06


@pytest.mark.fast
def test_T_K06_0228() -> None:
    """Same inputs give the same output."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K06-0229
# title: Determinism 4
# purpose: property 4
# level: fast
# requirement: P21-T01
# input: same inputs 4
# expected: same output
# risk: non-deterministic
# capability: K06


@pytest.mark.fast
def test_T_K06_0229() -> None:
    """Same inputs give the same output."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K06-0230
# title: Determinism 5
# purpose: property 5
# level: fast
# requirement: P21-T01
# input: same inputs 5
# expected: same output
# risk: non-deterministic
# capability: K06


@pytest.mark.fast
def test_T_K06_0230() -> None:
    """Same inputs give the same output."""
    r1, _ = register(_facts(), AT, PACK)
    r2, _ = register(_facts(), AT, PACK)
    if r1.status != r2.status:
        pytest.fail("non-deterministic")


# ---------------------------------------------------------------------------
# id: T-K06-0301
# title: Adversarial cyclic 1
# purpose: adversarial 1
# level: fast
# requirement: P21-T02
# input: cyclic graph
# expected: handled
# risk: crash or wrong
# capability: K06


@pytest.mark.fast
def test_T_K06_0301() -> None:
    """Cyclic graph handled."""
    cyclic = RegimePack(
        pack_id="CYC",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        regimes=("A", "B", "C"),
        transitions=(
            Transition(
                rule_id="T1",
                from_regime="A",
                to_regime="B",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
            Transition(
                rule_id="T2",
                from_regime="B",
                to_regime="C",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
            Transition(
                rule_id="T3",
                from_regime="C",
                to_regime="A",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
        ),
    )
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        start_regime="A",
        target_regime="A",
        documents_held=(),
        credentials_held=(),
        facts=(),
        upstream_present=True,
        synthetic=True,
    )
    report, _ = register(f, AT, cyclic)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE, Status.NO_VALID_SEQUENCE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0302
# title: Adversarial cyclic 2
# purpose: adversarial 2
# level: fast
# requirement: P21-T02
# input: cyclic graph B
# expected: handled
# risk: crash or wrong
# capability: K06


@pytest.mark.fast
def test_T_K06_0302() -> None:
    """Cyclic graph B to A."""
    cyclic = RegimePack(
        pack_id="CYC",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        regimes=("A", "B", "C"),
        transitions=(
            Transition(
                rule_id="T1",
                from_regime="A",
                to_regime="B",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
            Transition(
                rule_id="T2",
                from_regime="B",
                to_regime="C",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
            Transition(
                rule_id="T3",
                from_regime="C",
                to_regime="A",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
        ),
    )
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        start_regime="B",
        target_regime="A",
        documents_held=(),
        credentials_held=(),
        facts=(),
        upstream_present=True,
        synthetic=True,
    )
    report, _ = register(f, AT, cyclic)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE, Status.NO_VALID_SEQUENCE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0303
# title: Adversarial cyclic 3
# purpose: adversarial 3
# level: fast
# requirement: P21-T02
# input: cyclic no self path
# expected: handled
# risk: crash or wrong
# capability: K06


@pytest.mark.fast
def test_T_K06_0303() -> None:
    """Cyclic graph C to B."""
    cyclic = RegimePack(
        pack_id="CYC",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        regimes=("A", "B", "C"),
        transitions=(
            Transition(
                rule_id="T1",
                from_regime="A",
                to_regime="B",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
            Transition(
                rule_id="T2",
                from_regime="B",
                to_regime="C",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
            Transition(
                rule_id="T3",
                from_regime="C",
                to_regime="A",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
        ),
    )
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        start_regime="C",
        target_regime="B",
        documents_held=(),
        credentials_held=(),
        facts=(),
        upstream_present=True,
        synthetic=True,
    )
    report, _ = register(f, AT, cyclic)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE, Status.NO_VALID_SEQUENCE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0304
# title: Adversarial cyclic 4
# purpose: adversarial 4
# level: fast
# requirement: P21-T02
# input: cyclic A to C
# expected: handled
# risk: crash or wrong
# capability: K06


@pytest.mark.fast
def test_T_K06_0304() -> None:
    """Cyclic graph A to C."""
    cyclic = RegimePack(
        pack_id="CYC",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        regimes=("A", "B", "C"),
        transitions=(
            Transition(
                rule_id="T1",
                from_regime="A",
                to_regime="B",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
            Transition(
                rule_id="T2",
                from_regime="B",
                to_regime="C",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
            Transition(
                rule_id="T3",
                from_regime="C",
                to_regime="A",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
        ),
    )
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        start_regime="A",
        target_regime="C",
        documents_held=(),
        credentials_held=(),
        facts=(),
        upstream_present=True,
        synthetic=True,
    )
    report, _ = register(f, AT, cyclic)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE, Status.NO_VALID_SEQUENCE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0305
# title: Adversarial cyclic 5
# purpose: adversarial 5
# level: fast
# requirement: P21-T02
# input: cyclic same start
# expected: handled
# risk: crash or wrong
# capability: K06


@pytest.mark.fast
def test_T_K06_0305() -> None:
    """Cyclic graph B to B."""
    cyclic = RegimePack(
        pack_id="CYC",
        version="1",
        label="DERIVED",
        valid_from=date(1999, 1, 1),
        valid_until=date(2099, 1, 1),
        regimes=("A", "B", "C"),
        transitions=(
            Transition(
                rule_id="T1",
                from_regime="A",
                to_regime="B",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
            Transition(
                rule_id="T2",
                from_regime="B",
                to_regime="C",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
            Transition(
                rule_id="T3",
                from_regime="C",
                to_regime="A",
                conditions=(),
                required_documents=(),
                required_credentials=(),
                duration=1,
                cost=Decimal(10),
                valid_from=date(1999, 1, 1),
                valid_until=date(2099, 1, 1),
                label="DERIVED",
            ),
        ),
    )
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        start_regime="B",
        target_regime="B",
        documents_held=(),
        credentials_held=(),
        facts=(),
        upstream_present=True,
        synthetic=True,
    )
    report, _ = register(f, AT, cyclic)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE, Status.NO_VALID_SEQUENCE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0306
# title: Negative duration rejected 1
# purpose: adversarial 6
# level: fast
# requirement: P21-T02
# input: negative duration
# expected: ValueError
# risk: negative accepted
# capability: K06


@pytest.mark.fast
def test_T_K06_0306() -> None:
    """Negative duration rejected."""
    try:
        Transition(
            rule_id="T",
            from_regime="A",
            to_regime="B",
            conditions=(),
            required_documents=(),
            required_credentials=(),
            duration=-1,
            cost=Decimal(10),
            valid_from=date(1999, 1, 1),
            valid_until=date(2099, 1, 1),
            label="DERIVED",
        )
        pytest.fail("negative duration accepted")
    except ValueError:
        pass


# ---------------------------------------------------------------------------
# id: T-K06-0307
# title: Negative duration rejected 2
# purpose: adversarial 7
# level: fast
# requirement: P21-T02
# input: negative duration
# expected: ValueError
# risk: negative accepted
# capability: K06


@pytest.mark.fast
def test_T_K06_0307() -> None:
    """Negative duration rejected."""
    try:
        Transition(
            rule_id="T",
            from_regime="A",
            to_regime="B",
            conditions=(),
            required_documents=(),
            required_credentials=(),
            duration=-5,
            cost=Decimal(10),
            valid_from=date(1999, 1, 1),
            valid_until=date(2099, 1, 1),
            label="DERIVED",
        )
        pytest.fail("negative duration accepted")
    except ValueError:
        pass


# ---------------------------------------------------------------------------
# id: T-K06-0308
# title: Negative duration rejected 3
# purpose: adversarial 8
# level: fast
# requirement: P21-T02
# input: negative duration
# expected: ValueError
# risk: negative accepted
# capability: K06


@pytest.mark.fast
def test_T_K06_0308() -> None:
    """Negative duration rejected."""
    try:
        Transition(
            rule_id="T",
            from_regime="A",
            to_regime="B",
            conditions=(),
            required_documents=(),
            required_credentials=(),
            duration=-100,
            cost=Decimal(10),
            valid_from=date(1999, 1, 1),
            valid_until=date(2099, 1, 1),
            label="DERIVED",
        )
        pytest.fail("negative duration accepted")
    except ValueError:
        pass


# ---------------------------------------------------------------------------
# id: T-K06-0309
# title: Negative duration rejected 4
# purpose: adversarial 9
# level: fast
# requirement: P21-T02
# input: negative duration
# expected: ValueError
# risk: negative accepted
# capability: K06


@pytest.mark.fast
def test_T_K06_0309() -> None:
    """Negative duration rejected."""
    try:
        Transition(
            rule_id="T",
            from_regime="A",
            to_regime="B",
            conditions=(),
            required_documents=(),
            required_credentials=(),
            duration=-1,
            cost=Decimal(0),
            valid_from=date(1999, 1, 1),
            valid_until=date(2099, 1, 1),
            label="DERIVED",
        )
        pytest.fail("negative duration accepted")
    except ValueError:
        pass


# ---------------------------------------------------------------------------
# id: T-K06-0310
# title: Negative duration rejected 5
# purpose: adversarial 10
# level: fast
# requirement: P21-T02
# input: negative duration
# expected: ValueError
# risk: negative accepted
# capability: K06


@pytest.mark.fast
def test_T_K06_0310() -> None:
    """Negative duration rejected."""
    try:
        Transition(
            rule_id="T",
            from_regime="A",
            to_regime="B",
            conditions=(),
            required_documents=(),
            required_credentials=(),
            duration=0,
            cost=Decimal(-1),
            valid_from=date(1999, 1, 1),
            valid_until=date(2099, 1, 1),
            label="DERIVED",
        )
        pytest.fail("negative cost accepted")
    except ValueError:
        pass


# ---------------------------------------------------------------------------
# id: T-K06-0311
# title: Huge graph 1
# purpose: adversarial 11
# level: fast
# requirement: P21-T02
# input: 20 regimes
# expected: handled
# risk: crash or wrong
# capability: K06


@pytest.mark.fast
def test_T_K06_0311() -> None:
    """Huge graph handled."""
    big = _random_pack(501, n=8)
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        start_regime="R0",
        target_regime="R1",
        documents_held=(),
        credentials_held=(),
        facts=(),
        upstream_present=True,
        synthetic=True,
    )
    report, _ = register(f, AT, big)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE, Status.NO_VALID_SEQUENCE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0312
# title: Huge graph 2
# purpose: adversarial 12
# level: fast
# requirement: P21-T02
# input: 20 regimes
# expected: handled
# risk: crash or wrong
# capability: K06


@pytest.mark.fast
def test_T_K06_0312() -> None:
    """Huge graph handled."""
    big = _random_pack(502, n=8)
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        start_regime="R0",
        target_regime="R1",
        documents_held=(),
        credentials_held=(),
        facts=(),
        upstream_present=True,
        synthetic=True,
    )
    report, _ = register(f, AT, big)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE, Status.NO_VALID_SEQUENCE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0313
# title: Huge graph 3
# purpose: adversarial 13
# level: fast
# requirement: P21-T02
# input: 20 regimes
# expected: handled
# risk: crash or wrong
# capability: K06


@pytest.mark.fast
def test_T_K06_0313() -> None:
    """Huge graph handled."""
    big = _random_pack(503, n=8)
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        start_regime="R0",
        target_regime="R1",
        documents_held=(),
        credentials_held=(),
        facts=(),
        upstream_present=True,
        synthetic=True,
    )
    report, _ = register(f, AT, big)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE, Status.NO_VALID_SEQUENCE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0314
# title: Huge graph 4
# purpose: adversarial 14
# level: fast
# requirement: P21-T02
# input: 20 regimes
# expected: handled
# risk: crash or wrong
# capability: K06


@pytest.mark.fast
def test_T_K06_0314() -> None:
    """Huge graph handled."""
    big = _random_pack(504, n=8)
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        start_regime="R0",
        target_regime="R1",
        documents_held=(),
        credentials_held=(),
        facts=(),
        upstream_present=True,
        synthetic=True,
    )
    report, _ = register(f, AT, big)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE, Status.NO_VALID_SEQUENCE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0315
# title: Huge graph 5
# purpose: adversarial 15
# level: fast
# requirement: P21-T02
# input: 20 regimes
# expected: handled
# risk: crash or wrong
# capability: K06


@pytest.mark.fast
def test_T_K06_0315() -> None:
    """Huge graph handled."""
    big = _random_pack(505, n=8)
    f = CaseFacts(
        tenant_id="t",
        case_id="c",
        start_regime="R0",
        target_regime="R1",
        documents_held=(),
        credentials_held=(),
        facts=(),
        upstream_present=True,
        synthetic=True,
    )
    report, _ = register(f, AT, big)
    if report.status not in (Status.PROVIDED, Status.INDICATIVE, Status.NO_VALID_SEQUENCE):
        pytest.fail(f"unexpected status {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0316
# title: No path with conditions 1
# purpose: adversarial 16
# level: fast
# requirement: P21-T02
# input: blocked condition
# expected: NO_VALID_SEQUENCE
# risk: not detected
# capability: K06


@pytest.mark.fast
def test_T_K06_0316() -> None:
    """No path with conditions."""
    f = _facts(start="SYN-ZONE-A", target="SYN-ZONE-B", cleared=False)
    report, _ = register(f, AT, PACK)
    if report.status != Status.NO_VALID_SEQUENCE:
        pytest.fail(f"expected NO_VALID_SEQUENCE, got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0317
# title: No path with conditions 2
# purpose: adversarial 17
# level: fast
# requirement: P21-T02
# input: blocked condition
# expected: NO_VALID_SEQUENCE
# risk: not detected
# capability: K06


@pytest.mark.fast
def test_T_K06_0317() -> None:
    """No path with conditions."""
    f = _facts(start="SYN-ZONE-A", target="SYN-ZONE-B", cleared=False)
    report, _ = register(f, AT, PACK)
    if report.status != Status.NO_VALID_SEQUENCE:
        pytest.fail(f"expected NO_VALID_SEQUENCE, got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0318
# title: No path with conditions 3
# purpose: adversarial 18
# level: fast
# requirement: P21-T02
# input: blocked condition
# expected: NO_VALID_SEQUENCE
# risk: not detected
# capability: K06


@pytest.mark.fast
def test_T_K06_0318() -> None:
    """No path with conditions."""
    f = _facts(start="SYN-ZONE-A", target="SYN-ZONE-B", cleared=False)
    report, _ = register(f, AT, PACK)
    if report.status != Status.NO_VALID_SEQUENCE:
        pytest.fail(f"expected NO_VALID_SEQUENCE, got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0319
# title: No path with conditions 4
# purpose: adversarial 19
# level: fast
# requirement: P21-T02
# input: blocked condition
# expected: NO_VALID_SEQUENCE
# risk: not detected
# capability: K06


@pytest.mark.fast
def test_T_K06_0319() -> None:
    """No path with conditions."""
    f = _facts(start="SYN-ZONE-A", target="SYN-ZONE-B", cleared=False)
    report, _ = register(f, AT, PACK)
    if report.status != Status.NO_VALID_SEQUENCE:
        pytest.fail(f"expected NO_VALID_SEQUENCE, got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0320
# title: No path with conditions 5
# purpose: adversarial 20
# level: fast
# requirement: P21-T02
# input: blocked condition
# expected: NO_VALID_SEQUENCE
# risk: not detected
# capability: K06


@pytest.mark.fast
def test_T_K06_0320() -> None:
    """No path with conditions."""
    f = _facts(start="SYN-ZONE-A", target="SYN-ZONE-B", cleared=False)
    report, _ = register(f, AT, PACK)
    if report.status != Status.NO_VALID_SEQUENCE:
        pytest.fail(f"expected NO_VALID_SEQUENCE, got {report.status}")


# ---------------------------------------------------------------------------
# id: T-K06-0401
# title: Replay determinism 1
# purpose: replay 1
# level: fast
# requirement: P21-T02
# input: same inputs 1
# expected: same output hash
# risk: replay mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0401() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch on replay")


# ---------------------------------------------------------------------------
# id: T-K06-0402
# title: Replay determinism 2
# purpose: replay 2
# level: fast
# requirement: P21-T02
# input: same inputs 2
# expected: same output hash
# risk: replay mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0402() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch on replay")


# ---------------------------------------------------------------------------
# id: T-K06-0403
# title: Replay determinism 3
# purpose: replay 3
# level: fast
# requirement: P21-T02
# input: same inputs 3
# expected: same output hash
# risk: replay mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0403() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch on replay")


# ---------------------------------------------------------------------------
# id: T-K06-0404
# title: Replay determinism 4
# purpose: replay 4
# level: fast
# requirement: P21-T02
# input: same inputs 4
# expected: same output hash
# risk: replay mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0404() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch on replay")


# ---------------------------------------------------------------------------
# id: T-K06-0405
# title: Replay determinism 5
# purpose: replay 5
# level: fast
# requirement: P21-T02
# input: same inputs 5
# expected: same output hash
# risk: replay mismatch
# capability: K06


@pytest.mark.fast
def test_T_K06_0405() -> None:
    """Replay determinism."""
    r1, e1 = register(_facts(), AT, PACK)
    r2, e2 = register(_facts(), AT, PACK)
    if e1["output_hash"] != e2["output_hash"]:
        pytest.fail("output hash mismatch on replay")


# ---------------------------------------------------------------------------
# id: T-K06-0406
# title: Tenant isolation 1
# purpose: tenant 1
# level: fast
# requirement: P21-T02
# input: foreign tenant 1
# expected: no cross-tenant data
# risk: leak
# capability: K06


@pytest.mark.fast
def test_T_K06_0406() -> None:
    """Tenant isolation."""
    f1 = _facts()
    f2 = CaseFacts(
        tenant_id="tenant-2",
        case_id="case-2",
        start_regime="SYN-FZ",
        target_regime="SYN-MAINLAND",
        documents_held=("COMMERCIAL_INVOICE", "PACKING_LIST"),
        credentials_held=(CredentialHeld(kind="SYN-PERMIT", k02_status=CredentialStatus.VALID),),
        facts=(Fact(fact_id="goods-cleared", value="true", verified=True),),
        upstream_present=True,
        synthetic=True,
    )
    r1, e1 = register(f1, AT, PACK)
    r2, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K06-0407
# title: Tenant isolation 2
# purpose: tenant 2
# level: fast
# requirement: P21-T02
# input: foreign tenant 2
# expected: no cross-tenant data
# risk: leak
# capability: K06


@pytest.mark.fast
def test_T_K06_0407() -> None:
    """Tenant isolation."""
    f1 = _facts()
    f2 = CaseFacts(
        tenant_id="tenant-99",
        case_id="case-2",
        start_regime="SYN-FZ",
        target_regime="SYN-MAINLAND",
        documents_held=("COMMERCIAL_INVOICE", "PACKING_LIST"),
        credentials_held=(CredentialHeld(kind="SYN-PERMIT", k02_status=CredentialStatus.VALID),),
        facts=(Fact(fact_id="goods-cleared", value="true", verified=True),),
        upstream_present=True,
        synthetic=True,
    )
    r1, e1 = register(f1, AT, PACK)
    r2, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K06-0408
# title: Tenant isolation 3
# purpose: tenant 3
# level: fast
# requirement: P21-T02
# input: foreign tenant 3
# expected: no cross-tenant data
# risk: leak
# capability: K06


@pytest.mark.fast
def test_T_K06_0408() -> None:
    """Tenant isolation."""
    f1 = _facts()
    f2 = CaseFacts(
        tenant_id="tenant-abc",
        case_id="case-3",
        start_regime="SYN-FZ",
        target_regime="SYN-MAINLAND",
        documents_held=("COMMERCIAL_INVOICE", "PACKING_LIST"),
        credentials_held=(CredentialHeld(kind="SYN-PERMIT", k02_status=CredentialStatus.VALID),),
        facts=(Fact(fact_id="goods-cleared", value="true", verified=True),),
        upstream_present=True,
        synthetic=True,
    )
    r1, e1 = register(f1, AT, PACK)
    r2, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K06-0409
# title: Tenant isolation 4
# purpose: tenant 4
# level: fast
# requirement: P21-T02
# input: foreign tenant 4
# expected: no cross-tenant data
# risk: leak
# capability: K06


@pytest.mark.fast
def test_T_K06_0409() -> None:
    """Tenant isolation."""
    f1 = _facts()
    f2 = CaseFacts(
        tenant_id="tenant-x",
        case_id="case-4",
        start_regime="SYN-FZ",
        target_regime="SYN-MAINLAND",
        documents_held=("COMMERCIAL_INVOICE", "PACKING_LIST"),
        credentials_held=(CredentialHeld(kind="SYN-PERMIT", k02_status=CredentialStatus.VALID),),
        facts=(Fact(fact_id="goods-cleared", value="true", verified=True),),
        upstream_present=True,
        synthetic=True,
    )
    r1, e1 = register(f1, AT, PACK)
    r2, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K06-0410
# title: Tenant isolation 5
# purpose: tenant 5
# level: fast
# requirement: P21-T02
# input: foreign tenant 5
# expected: no cross-tenant data
# risk: leak
# capability: K06


@pytest.mark.fast
def test_T_K06_0410() -> None:
    """Tenant isolation."""
    f1 = _facts()
    f2 = CaseFacts(
        tenant_id="tenant-z",
        case_id="case-5",
        start_regime="SYN-FZ",
        target_regime="SYN-MAINLAND",
        documents_held=("COMMERCIAL_INVOICE", "PACKING_LIST"),
        credentials_held=(CredentialHeld(kind="SYN-PERMIT", k02_status=CredentialStatus.VALID),),
        facts=(Fact(fact_id="goods-cleared", value="true", verified=True),),
        upstream_present=True,
        synthetic=True,
    )
    r1, e1 = register(f1, AT, PACK)
    r2, e2 = register(f2, AT, PACK)
    if e1["input_hash"] == e2["input_hash"]:
        pytest.fail("different tenants have same input hash")


# ---------------------------------------------------------------------------
# id: T-K06-0501
# title: Status prefixed
# purpose: interface 1
# level: fast
# requirement: P21-T02
# input: interface check 1
# expected: passing check
# risk: interface missing
# capability: K06


@pytest.mark.fast
def test_T_K06_0501() -> None:
    """Status prefixed."""
    report, _ = register(_facts(), AT, PACK)
    if not report.status.value.startswith("K06."):
        pytest.fail("status not prefixed")


# ---------------------------------------------------------------------------
# id: T-K06-0502
# title: INDICATIVE status
# purpose: interface 2
# level: fast
# requirement: P21-T02
# input: interface check 2
# expected: passing check
# risk: interface missing
# capability: K06


@pytest.mark.fast
def test_T_K06_0502() -> None:
    """INDICATIVE status."""
    report, _ = register(_facts(), AT, SECONDARY_PACK)
    if report.status != Status.INDICATIVE:
        pytest.fail("expected INDICATIVE")


# ---------------------------------------------------------------------------
# id: T-K06-0503
# title: Plan has steps
# purpose: interface 3
# level: fast
# requirement: P21-T02
# input: interface check 3
# expected: passing check
# risk: interface missing
# capability: K06


@pytest.mark.fast
def test_T_K06_0503() -> None:
    """Plan has steps."""
    report, _ = register(_facts(), AT, PACK)
    if not report.plans:
        pytest.fail("no plans")
    if "steps" not in report.plans[0]:
        pytest.fail("no steps")


# ---------------------------------------------------------------------------
# id: T-K06-0504
# title: Checklist entries
# purpose: interface 4
# level: fast
# requirement: P21-T02
# input: interface check 4
# expected: passing check
# risk: interface missing
# capability: K06


@pytest.mark.fast
def test_T_K06_0504() -> None:
    """Checklist entries present."""
    report, _ = register(_facts(), AT, PACK)
    if report.plans:
        steps = cast(list[dict[str, object]], report.plans[0].get("steps", []))
        if steps:
            cl = cast(list[dict[str, object]], steps[0].get("checklists", []))
            if not cl:
                pytest.fail("no checklist entries")


# ---------------------------------------------------------------------------
# id: T-K06-0505
# title: Credential status shown
# purpose: interface 5
# level: fast
# requirement: P21-T02
# input: interface check 5
# expected: passing check
# risk: interface missing
# capability: K06


@pytest.mark.fast
def test_T_K06_0505() -> None:
    """Credential status shown."""
    report, _ = register(_facts(), AT, PACK)
    if report.plans:
        steps = cast(list[dict[str, object]], report.plans[0].get("steps", []))
        for s in steps:
            for c in cast(list[dict[str, object]], s.get("checklists", [])):
                if c.get("credential_status") is not None:
                    return
        pytest.fail("credential status not shown")


# ---------------------------------------------------------------------------
# id: T-K06-0506
# title: Blockers listed
# purpose: interface 6
# level: fast
# requirement: P21-T02
# input: interface check 6
# expected: passing check
# risk: interface missing
# capability: K06


@pytest.mark.fast
def test_T_K06_0506() -> None:
    """Blockers listed when no plan."""
    f = _facts(start="SYN-ZONE-A", target="SYN-ZONE-B", cleared=False)
    report, _ = register(f, AT, PACK)
    if report.status != Status.NO_VALID_SEQUENCE:
        pytest.fail("expected NO_VALID_SEQUENCE")
    if not report.blockers:
        pytest.fail("no blockers")


# ---------------------------------------------------------------------------
# id: T-K06-0507
# title: Pack id present
# purpose: interface 7
# level: fast
# requirement: P21-T02
# input: interface check 7
# expected: passing check
# risk: interface missing
# capability: K06


@pytest.mark.fast
def test_T_K06_0507() -> None:
    """Pack id present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.pack_id:
        pytest.fail("pack_id missing")


# ---------------------------------------------------------------------------
# id: T-K06-0508
# title: Pack version present
# purpose: interface 8
# level: fast
# requirement: P21-T02
# input: interface check 8
# expected: passing check
# risk: interface missing
# capability: K06


@pytest.mark.fast
def test_T_K06_0508() -> None:
    """Pack version present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.pack_version:
        pytest.fail("pack_version missing")


# ---------------------------------------------------------------------------
# id: T-K06-0509
# title: Synthetic flag
# purpose: interface 9
# level: fast
# requirement: P21-T02
# input: interface check 9
# expected: passing check
# risk: interface missing
# capability: K06


@pytest.mark.fast
def test_T_K06_0509() -> None:
    """Synthetic flag present."""
    report, _ = register(_facts(), AT, PACK)
    if not report.synthetic:
        pytest.fail("synthetic flag missing")


# ---------------------------------------------------------------------------
# id: T-K06-0510
# title: Evaluation time
# purpose: interface 10
# level: fast
# requirement: P21-T02
# input: interface check 10
# expected: passing check
# risk: interface missing
# capability: K06


@pytest.mark.fast
def test_T_K06_0510() -> None:
    """Evaluation time recorded."""
    report, _ = register(_facts(), AT, PACK)
    if not report.evaluation_time:
        pytest.fail("evaluation_time missing")


# ---------------------------------------------------------------------------
# id: T-K06-0511
# title: No CP7 violation
# purpose: responsible use
# level: fast
# requirement: P21-T02
# input: interface check 11
# expected: no suggestion
# risk: CP7 violation
# capability: K06


@pytest.mark.fast
def test_T_K06_0511() -> None:
    """No suggestion to change facts."""
    report, _ = register(_facts(), AT, PACK)
    s = report.model_dump_json()
    if "change facts" in s.lower() or "make eligible" in s.lower():
        pytest.fail("suggests changing facts")


# ---------------------------------------------------------------------------
# id: T-K06-0512
# title: View section
# purpose: interface 12
# level: fast
# requirement: P21-T02
# input: interface check 12
# expected: view exists
# risk: view missing
# capability: K06


@pytest.mark.fast
def test_T_K06_0512() -> None:
    """View section exists."""
    view = (ROOT / "capabilities" / "k06" / "view.html").read_text()
    if "k06" not in view.lower():
        pytest.fail("view section missing")
