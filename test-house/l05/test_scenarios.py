"""Scenario golden tests for L05 (P25-T01, P25-T02, P25-T03).

Test IDs: T-L05-0001 to T-L05-0016.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from capabilities.l05 import CaseFacts, evaluate_from_facts

_SCENARIOS = Path(__file__).resolve().parents[2] / "data/scenarios/l05"

# ---------------------------------------------------------------------------
# T-L05-0001
# ---------------------------------------------------------------------------
# id: T-L05-0001
# title: Scenario L05-S01
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0001
# expected: expected status matches
# risk: scenario 1 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0001() -> None:
    """Scenario L05-S01 golden test."""
    path = _SCENARIOS / "L05-S01.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0002
# ---------------------------------------------------------------------------
# id: T-L05-0002
# title: Scenario L05-S02
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0002
# expected: expected status matches
# risk: scenario 2 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0002() -> None:
    """Scenario L05-S02 golden test."""
    path = _SCENARIOS / "L05-S02.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0003
# ---------------------------------------------------------------------------
# id: T-L05-0003
# title: Scenario L05-S03
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0003
# expected: expected status matches
# risk: scenario 3 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0003() -> None:
    """Scenario L05-S03 golden test."""
    path = _SCENARIOS / "L05-S03.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0004
# ---------------------------------------------------------------------------
# id: T-L05-0004
# title: Scenario L05-S04
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0004
# expected: expected status matches
# risk: scenario 4 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0004() -> None:
    """Scenario L05-S04 golden test."""
    path = _SCENARIOS / "L05-S04.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0005
# ---------------------------------------------------------------------------
# id: T-L05-0005
# title: Scenario L05-S05
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0005
# expected: expected status matches
# risk: scenario 5 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0005() -> None:
    """Scenario L05-S05 golden test."""
    path = _SCENARIOS / "L05-S05.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0006
# ---------------------------------------------------------------------------
# id: T-L05-0006
# title: Scenario L05-S06
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0006
# expected: expected status matches
# risk: scenario 6 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0006() -> None:
    """Scenario L05-S06 golden test."""
    path = _SCENARIOS / "L05-S06.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0007
# ---------------------------------------------------------------------------
# id: T-L05-0007
# title: Scenario L05-S07
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0007
# expected: expected status matches
# risk: scenario 7 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0007() -> None:
    """Scenario L05-S07 golden test."""
    path = _SCENARIOS / "L05-S07.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0008
# ---------------------------------------------------------------------------
# id: T-L05-0008
# title: Scenario L05-S08
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0008
# expected: expected status matches
# risk: scenario 8 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0008() -> None:
    """Scenario L05-S08 golden test."""
    path = _SCENARIOS / "L05-S08.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0009
# ---------------------------------------------------------------------------
# id: T-L05-0009
# title: Scenario L05-S09
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0009
# expected: expected status matches
# risk: scenario 9 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0009() -> None:
    """Scenario L05-S09 golden test."""
    path = _SCENARIOS / "L05-S09.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0010
# ---------------------------------------------------------------------------
# id: T-L05-0010
# title: Scenario L05-S10
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0010
# expected: expected status matches
# risk: scenario 10 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0010() -> None:
    """Scenario L05-S10 golden test."""
    path = _SCENARIOS / "L05-S10.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0011
# ---------------------------------------------------------------------------
# id: T-L05-0011
# title: Scenario L05-S11
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0011
# expected: expected status matches
# risk: scenario 11 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0011() -> None:
    """Scenario L05-S11 golden test."""
    path = _SCENARIOS / "L05-S11.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0012
# ---------------------------------------------------------------------------
# id: T-L05-0012
# title: Scenario L05-S12
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0012
# expected: expected status matches
# risk: scenario 12 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0012() -> None:
    """Scenario L05-S12 golden test."""
    path = _SCENARIOS / "L05-S12.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0013
# ---------------------------------------------------------------------------
# id: T-L05-0013
# title: Scenario L05-S13
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0013
# expected: expected status matches
# risk: scenario 13 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0013() -> None:
    """Scenario L05-S13 golden test."""
    path = _SCENARIOS / "L05-S13.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0014
# ---------------------------------------------------------------------------
# id: T-L05-0014
# title: Scenario L05-S14
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0014
# expected: expected status matches
# risk: scenario 14 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0014() -> None:
    """Scenario L05-S14 golden test."""
    path = _SCENARIOS / "L05-S14.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0015
# ---------------------------------------------------------------------------
# id: T-L05-0015
# title: Scenario L05-S15
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0015
# expected: expected status matches
# risk: scenario 15 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0015() -> None:
    """Scenario L05-S15 golden test."""
    path = _SCENARIOS / "L05-S15.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )


# ---------------------------------------------------------------------------
# T-L05-0016
# ---------------------------------------------------------------------------
# id: T-L05-0016
# title: Scenario L05-S16
# purpose: Scenario golden test
# level: fast
# requirement: P25-T01
# input: scenario T-L05-0016
# expected: expected status matches
# risk: scenario 16 violated
# capability: L05


@pytest.mark.fast
def test_l05_t_l05_0016() -> None:
    """Scenario L05-S16 golden test."""
    path = _SCENARIOS / "L05-S16.json"
    expected = json.loads(path.read_text())
    inputs = dict(expected["inputs"])
    facts = CaseFacts.model_validate(inputs)
    report = evaluate_from_facts(facts)
    assert report.status.value == expected["status"], (
        f"expected {expected['status']}, got {report.status.value}"
    )
