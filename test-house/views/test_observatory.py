"""Live agent observatory tests (P37-T01).

Test IDs: T-VIW-0281 to T-VIW-0286, T-VIW-0297 to T-VIW-0298 and
T-VIW-0299.
Covers: valid path builds, renders and replays; single tamper; reorder;
missing event; wrong root; empty trace; live route smoke check; live
reflection of a recent synthetic invocation.

Spec: Part 3 §3.17, §3.5; P37-T01.
"""

from __future__ import annotations

import asyncio
import dataclasses
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from kernel.auth.tokens import InMemoryTokenStore, TokenService
from kernel.ledger.replay import (
    ObservatoryStep,
    ObservatoryTrace,
    build_observatory_trace,
    observatory_payload,
    replay_observatory,
)
from views.observatory import render_observatory, synthetic_events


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


# ---------------------------------------------------------------------------
# T-VIW-0297
# ---------------------------------------------------------------------------
# id: T-VIW-0297
# title: test_T_VIW_0287_live_route_serves_candidate_page
# purpose: the public observatory route serves the page with labels and data
# level: fast
# requirement: P37-T01, Part 3 §3.17
# input: GET request to the /observatory route of the main application
# expected: 200 HTML response with the Candidate title, the SYNTHETIC banner,
#           the advisory footer and the timeline steps with the root
# risk: the live route serves a page without the synthetic-data labels
# capability: views
@pytest.mark.fast
def test_T_VIW_0287_live_route_serves_candidate_page() -> None:
    """T-VIW-0297: the live route serves the labeled Candidate page."""
    from api.app import AppPorts, create_app

    with TestClient(create_app(AppPorts())) as client:
        response = client.get("/observatory")
    assert response.status_code == 200
    page = response.text
    assert "Agent Observatory (Candidate)" in page
    assert "SYNTHETIC" in page
    assert "advisory pre-checks" in page
    assert "intake" in page
    assert "decision" in page
    assert "Inclusion proofs" in page


# ---------------------------------------------------------------------------
# T-VIW-0298
# ---------------------------------------------------------------------------
# id: T-VIW-0298
# title: test_T_VIW_0288_route_uses_only_synthetic_events
# purpose: the live route renders the fixed synthetic demonstration stream
# level: fast
# requirement: P37-T01, Part 3 §3.17
# input: the synthetic demonstration event stream
# expected: the rendered page matches the replay of the synthetic trace and
#           its Merkle root appears on the page
# risk: the live route renders anything other than the synthetic stream
# capability: views
@pytest.mark.fast
def test_T_VIW_0288_route_uses_only_synthetic_events() -> None:
    """T-VIW-0298: the route renders only the synthetic demonstration stream."""
    from api.app import AppPorts, create_app

    trace = build_observatory_trace(synthetic_events())
    replay = replay_observatory(trace)
    assert replay.ok, replay.failures
    with TestClient(create_app(AppPorts())) as client:
        response = client.get("/observatory")
    assert response.status_code == 200
    assert trace.root in response.text


# ---------------------------------------------------------------------------
# T-VIW-0299
# ---------------------------------------------------------------------------
# id: T-VIW-0299
# title: test_T_VIW_0299_reflects_recent_synthetic_invocation
# purpose: the observatory shows the steps of a recent synthetic live invocation
# level: fast
# requirement: P37-T01, Part 3 §3.17
# input: POST /api/v1/capabilities/F01/invoke through the live API, then
#        GET /observatory on the same application
# expected: 200 HTML page with the Candidate title, the SYNTHETIC labels,
#           the recorded invoke step of the invocation and the advisory footer
# risk: the observatory ignores operations the live API has served
# capability: views
@pytest.mark.fast
def test_T_VIW_0299_reflects_recent_synthetic_invocation() -> None:
    """T-VIW-0299: the page reflects a recent synthetic invocation."""
    from api.app import AppPorts, create_app

    store = InMemoryTokenStore()
    tokens = TokenService(store)
    expires = (datetime.now(UTC) + timedelta(hours=1)).isoformat(timespec="seconds")
    token, record = tokens.create_token(
        principal_id="SYN-OPERATOR-001",
        role="operator",
        tenant_id="SYN-TEN-0001",
        expires_at=expires.replace("+00:00", "Z"),
    )
    asyncio.run(store.store(record))
    app = create_app(AppPorts(tokens=tokens), production=True)
    with TestClient(app, headers={"Authorization": f"Bearer {token}"}) as client:
        invoke = client.post("/api/v1/capabilities/F01/invoke", json={})
        assert invoke.status_code == 200
        assert invoke.json()["label"] == "SYNTHETIC"
        page = client.get("/observatory")
    assert page.status_code == 200
    text = page.text
    assert "Agent Observatory (Candidate)" in text
    assert "SYNTHETIC" in text
    assert "advisory pre-checks" in text
    assert "invoke F01" in text
    assert "ROLE-OPERATOR" in text
    assert "Recent SYNTHETIC capability invocations" in text
    assert "Inclusion proofs" in text
    trace = build_observatory_trace(
        [
            {
                "step": "invoke F01",
                "actor": "ROLE-OPERATOR",
                "detail": f"status {invoke.json()['status']}, label SYNTHETIC",
            }
        ]
    )
    assert trace.root in text
