"""F08 reason-code reachability tests (T-F08-0101 to T-F08-0108)."""

from __future__ import annotations

import pytest

from capabilities.f08 import evaluate

# ---------------------------------------------------------------------------
# T-F08-0101
# ---------------------------------------------------------------------------
# id: T-F08-0101
# title: reason F08.OK.NO_FINDINGS reachable
# purpose: Verify F08.OK.NO_FINDINGS
# level: fast
# requirement: P26-T06
# input: triggering input
# expected: F08.OK.NO_FINDINGS in reasons
# risk: reason unreachable
# capability: F08


@pytest.mark.fast
def test_f08_reason_0101() -> None:
    r = evaluate("DEC", data_origin="SYNTHETIC")
    assert any(s.value == "F08.OK.NO_FINDINGS" for s in r.reasons)


# ---------------------------------------------------------------------------
# T-F08-0102
# ---------------------------------------------------------------------------
# id: T-F08-0102
# title: reason F08.FINDING.EVIDENCE_WEAK reachable
# purpose: Verify F08.FINDING.EVIDENCE_WEAK
# level: fast
# requirement: P26-T06
# input: triggering input
# expected: F08.FINDING.EVIDENCE_WEAK in reasons
# risk: reason unreachable
# capability: F08


@pytest.mark.fast
def test_f08_reason_0102() -> None:
    r = evaluate("DEC", facts=[{"key": "f", "locator": ""}], data_origin="SYNTHETIC")
    assert any(s.value == "F08.FINDING.EVIDENCE_WEAK" for s in r.reasons)


# ---------------------------------------------------------------------------
# T-F08-0103
# ---------------------------------------------------------------------------
# id: T-F08-0103
# title: reason F08.FINDING.WINDOW_FLIP reachable
# purpose: Verify F08.FINDING.WINDOW_FLIP
# level: fast
# requirement: P26-T06
# input: triggering input
# expected: F08.FINDING.WINDOW_FLIP in reasons
# risk: reason unreachable
# capability: F08


@pytest.mark.fast
def test_f08_reason_0103() -> None:
    r = evaluate("DEC", facts=[{"key": "f", "at_window_edge": True}], data_origin="SYNTHETIC")
    assert any(s.value == "F08.FINDING.WINDOW_FLIP" for s in r.reasons)


# ---------------------------------------------------------------------------
# T-F08-0104
# ---------------------------------------------------------------------------
# id: T-F08-0104
# title: reason F08.FINDING.PACK_VERSION_FLIP reachable
# purpose: Verify F08.FINDING.PACK_VERSION_FLIP
# level: fast
# requirement: P26-T06
# input: triggering input
# expected: F08.FINDING.PACK_VERSION_FLIP in reasons
# risk: reason unreachable
# capability: F08


@pytest.mark.fast
def test_f08_reason_0104() -> None:
    r = evaluate("DEC", pack_versions={"p1": "v1", "p2": "v2"}, data_origin="SYNTHETIC")
    assert any(s.value == "F08.FINDING.PACK_VERSION_FLIP" for s in r.reasons)


# ---------------------------------------------------------------------------
# T-F08-0105
# ---------------------------------------------------------------------------
# id: T-F08-0105
# title: reason F08.FINDING.PERTURBATION_UNSTABLE reachable
# purpose: Verify F08.FINDING.PERTURBATION_UNSTABLE
# level: fast
# requirement: P26-T06
# input: triggering input
# expected: F08.FINDING.PERTURBATION_UNSTABLE in reasons
# risk: reason unreachable
# capability: F08


@pytest.mark.fast
def test_f08_reason_0105() -> None:
    r = evaluate("DEC", facts=[{"key": "f", "perturbation_flip": True}], data_origin="SYNTHETIC")
    assert any(s.value == "F08.FINDING.PERTURBATION_UNSTABLE" for s in r.reasons)


# ---------------------------------------------------------------------------
# T-F08-0106
# ---------------------------------------------------------------------------
# id: T-F08-0106
# title: reason F08.FINDING.CROSS_CAPABILITY_CONFLICT reachable
# purpose: Verify F08.FINDING.CROSS_CAPABILITY_CONFLICT
# level: fast
# requirement: P26-T06
# input: triggering input
# expected: F08.FINDING.CROSS_CAPABILITY_CONFLICT in reasons
# risk: reason unreachable
# capability: F08


@pytest.mark.fast
def test_f08_reason_0106() -> None:
    r = evaluate("DEC", cross_outputs={"A": "x", "B": "y"}, data_origin="SYNTHETIC")
    assert any(s.value == "F08.FINDING.CROSS_CAPABILITY_CONFLICT" for s in r.reasons)


# ---------------------------------------------------------------------------
# T-F08-0107
# ---------------------------------------------------------------------------
# id: T-F08-0107
# title: reason F08.FINDING.LABEL_OVERSTATED reachable
# purpose: Verify F08.FINDING.LABEL_OVERSTATED
# level: fast
# requirement: P26-T06
# input: triggering input
# expected: F08.FINDING.LABEL_OVERSTATED in reasons
# risk: reason unreachable
# capability: F08


@pytest.mark.fast
def test_f08_reason_0107() -> None:
    r = evaluate("DEC", facts=[{"key": "f", "label_overstated": True}], data_origin="SYNTHETIC")
    assert any(s.value == "F08.FINDING.LABEL_OVERSTATED" for s in r.reasons)


# ---------------------------------------------------------------------------
# T-F08-0108
# ---------------------------------------------------------------------------
# id: T-F08-0108
# title: reason F08.ABSTAIN.NOTHING_TO_REVIEW reachable
# purpose: Verify F08.ABSTAIN.NOTHING_TO_REVIEW
# level: fast
# requirement: P26-T06
# input: triggering input
# expected: F08.ABSTAIN.NOTHING_TO_REVIEW in reasons
# risk: reason unreachable
# capability: F08


@pytest.mark.fast
def test_f08_reason_0108() -> None:
    r = evaluate(None, data_origin="SYNTHETIC")
    assert any(s.value == "F08.ABSTAIN.NOTHING_TO_REVIEW" for s in r.reasons)
