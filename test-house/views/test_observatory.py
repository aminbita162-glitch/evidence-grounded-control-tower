"""Live agent observatory tests (P37-T01).

Test IDs: T-VIW-0281 to T-VIW-0286.
Covers: valid path builds, renders and replays; single tamper; reorder;
missing event; wrong root; empty trace.

Spec: Part 3 §3.17, §3.5; P37-T01.
"""

from __future__ import annotations

import dataclasses

import pytest

from kernel.ledger.replay import (
    ObservatoryStep,
    ObservatoryTrace,
    build_observatory_trace,
    observatory_payload,
    replay_observatory,
)
from views.observatory import render_observatory


def _events() -> list[dict[str, str]]:
    """A synthetic agent event stream of four steps."""
    return [
        {"step": "intake", "actor": "ROLE-INTAKE", "detail": "read document"},
        {"step": "extract", "actor": "ROLE-INTAKE", "detail": "extracted fields"},
        {"step": "rules", "actor": "ROLE-MANAGER", "detail": "rule results"},
        {"step": "decision", "actor": "ROLE-MANAGER", "detail": "decision issued"},
    ]


def _trace_with_steps(
    trace: ObservatoryTrace, steps: tuple[ObservatoryStep, ...]
) -> ObservatoryTrace:
    """Return a copy of the trace with the given steps."""
    return dataclasses.replace(trace, steps=steps)


# ---------------------------------------------------------------------------
# T-VIW-0281
# ---------------------------------------------------------------------------
# id: T-VIW-0281
# title: test_T_VIW_0281_valid_path_builds_renders_replays
# purpose: valid event stream builds a chained trace, renders the page and replays clean
# level: fast
# requirement: P37-T01
# input: synthetic event stream of four steps
# expected: render contains steps and root; replay ok with no failures
# risk: trace continuity or proof binding breaks
# capability: views
@pytest.mark.fast
def test_T_VIW_0281_valid_path_builds_renders_replays() -> None:
    """T-VIW-0281: valid path builds, renders and replays."""
    trace = build_observatory_trace(_events())
    assert len(trace.steps) == 4
    assert trace.steps[0].prev_hash == "0" * 64
    for previous, current in zip(trace.steps, trace.steps[1:], strict=False):
        assert current.prev_hash == previous.record_hash
    assert len(trace.proofs) == 4
    page = render_observatory(observatory_payload(trace))
    assert "Agent Observatory" in page
    assert "intake" in page
    assert "decision" in page
    assert trace.root in page
    replay = replay_observatory(trace)
    assert replay.ok, replay.failures
    assert replay.failures == []


# ---------------------------------------------------------------------------
# T-VIW-0282
# ---------------------------------------------------------------------------
# id: T-VIW-0282
# title: test_T_VIW_0282_single_tamper_detected
# purpose: a tampered step record hash fails the replay
# level: fast
# requirement: P37-T01
# input: trace with one step record hash replaced by a different hash
# expected: replay ok is False with a chain or root failure
# risk: tampered trace passes replay
# capability: views
@pytest.mark.fast
def test_T_VIW_0282_single_tamper_detected() -> None:
    """T-VIW-0282: single tamper is detected."""
    trace = build_observatory_trace(_events())
    tampered_step = dataclasses.replace(trace.steps[1], record_hash="f" * 64)
    tampered = _trace_with_steps(trace, (trace.steps[0], tampered_step) + trace.steps[2:])
    replay = replay_observatory(tampered)
    assert not replay.ok
    assert replay.failures


# ---------------------------------------------------------------------------
# T-VIW-0283
# ---------------------------------------------------------------------------
# id: T-VIW-0283
# title: test_T_VIW_0283_reorder_detected
# purpose: reordered steps fail the sequence and chain checks
# level: fast
# requirement: P37-T01
# input: trace with two steps swapped
# expected: replay ok is False
# risk: reordered trace passes replay
# capability: views
@pytest.mark.fast
def test_T_VIW_0283_reorder_detected() -> None:
    """T-VIW-0283: reorder is detected."""
    trace = build_observatory_trace(_events())
    steps = list(trace.steps)
    steps[1], steps[2] = steps[2], steps[1]
    reordered = _trace_with_steps(trace, tuple(steps))
    replay = replay_observatory(reordered)
    assert not replay.ok
    assert replay.failures


# ---------------------------------------------------------------------------
# T-VIW-0284
# ---------------------------------------------------------------------------
# id: T-VIW-0284
# title: test_T_VIW_0284_missing_event_detected
# purpose: a dropped step fails the sequence continuity check
# level: fast
# requirement: P37-T01
# input: trace with one step removed
# expected: replay ok is False
# risk: truncated trace passes replay
# capability: views
@pytest.mark.fast
def test_T_VIW_0284_missing_event_detected() -> None:
    """T-VIW-0284: a missing event is detected."""
    trace = build_observatory_trace(_events())
    truncated = _trace_with_steps(trace, trace.steps[:3] + trace.steps[4:])
    replay = replay_observatory(truncated)
    assert not replay.ok
    assert replay.failures


# ---------------------------------------------------------------------------
# T-VIW-0285
# ---------------------------------------------------------------------------
# id: T-VIW-0285
# title: test_T_VIW_0285_wrong_root_detected
# purpose: a substituted root fails the root check and the proof checks
# level: fast
# requirement: P37-T01
# input: trace with the root replaced by a different hash
# expected: replay ok is False with a root mismatch failure
# risk: wrong root passes replay
# capability: views
@pytest.mark.fast
def test_T_VIW_0285_wrong_root_detected() -> None:
    """T-VIW-0285: a wrong root is detected."""
    trace = build_observatory_trace(_events())
    wrong_root = dataclasses.replace(trace, root="a" * 64)
    replay = replay_observatory(wrong_root)
    assert not replay.ok
    assert "root mismatch" in replay.failures


# ---------------------------------------------------------------------------
# T-VIW-0286
# ---------------------------------------------------------------------------
# id: T-VIW-0286
# title: test_T_VIW_0286_empty_trace_fails_replay
# purpose: an empty event stream renders a notice and fails the replay
# level: fast
# requirement: P37-T01
# input: empty event stream
# expected: render contains the no-steps notice; replay ok is False
# risk: empty trace reported as replay clean
# capability: views
@pytest.mark.fast
def test_T_VIW_0286_empty_trace_fails_replay() -> None:
    """T-VIW-0286: an empty trace fails the replay."""
    trace = build_observatory_trace([])
    assert trace.steps == ()
    page = render_observatory(observatory_payload(trace))
    assert "No steps recorded." in page
    replay = replay_observatory(trace)
    assert not replay.ok
    assert replay.failures == ["empty trace"]
