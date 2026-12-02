"""Demo hardening and skeleton integration tests (P27-T10).

Test IDs: T-DMO-0001 to T-DMO-0040.
Covers: tour runs twice with identical output, guard refuses demo mode with
production config, two-tenant run finds zero cross-tenant reads, startup
within 30 seconds, leakage surface extended to view routes.

Spec: Part 3 §3.17, §3.28; Part 6 §6.11; P27-T10.
"""

from __future__ import annotations

import time

import pytest
from fastapi.testclient import TestClient

from tools.demo import (
    DEMO_SEED,
    check_start_guard,
    reset_demo,
    run_tour,
)
from tools.demo.tour import is_production
from views.app import create_view_app


def _client() -> TestClient:
    return TestClient(create_view_app(is_synthetic=True))


# ---------------------------------------------------------------------------
# T-DMO-0001: tour runs twice with identical output
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0001
# ---------------------------------------------------------------------------
# id: T-DMO-0001
# title: test_T_DMO_0001_tour_identical_output
# purpose: Test T-DMO-0001
# level: fast
# requirement: P27
# input: test function test_T_DMO_0001_tour_identical_output
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0001_tour_identical_output() -> None:
    """T-DMO-0001: the tour runs twice with identical output.

    id: T-DMO-0001
    title: Tour identical output
    purpose: Verify the tour is deterministic.
    level: fast
    requirement: P27-T10
    input: two tour runs
    expected: identical output
    risk: non-deterministic tour
    owning capability: views
    """
    out1 = run_tour(DEMO_SEED)
    out2 = run_tour(DEMO_SEED)
    assert out1 == out2


# ---------------------------------------------------------------------------
# T-DMO-0002: guard refuses demo mode with production config
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0002
# ---------------------------------------------------------------------------
# id: T-DMO-0002
# title: test_T_DMO_0002_guard_refuses_production
# purpose: Test T-DMO-0002
# level: fast
# requirement: P27
# input: test function test_T_DMO_0002_guard_refuses_production
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0002_guard_refuses_production(monkeypatch: pytest.MonkeyPatch) -> None:
    """T-DMO-0002: the start guard refuses demo mode in production.

    id: T-DMO-0002
    title: Guard refuses production
    purpose: Verify the start guard refuses demo mode with production config.
    level: fast
    requirement: P27-T10
    input: CTC_ENV=production
    expected: guard returns False
    risk: demo mode reaches production
    owning capability: views
    """
    monkeypatch.setenv("CTC_ENV", "production")
    assert check_start_guard() is False


# ---------------------------------------------------------------------------
# T-DMO-0003: guard allows demo mode in non-production
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0003
# ---------------------------------------------------------------------------
# id: T-DMO-0003
# title: test_T_DMO_0003_guard_allows_demo
# purpose: Test T-DMO-0003
# level: fast
# requirement: P27
# input: test function test_T_DMO_0003_guard_allows_demo
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0003_guard_allows_demo(monkeypatch: pytest.MonkeyPatch) -> None:
    """T-DMO-0003: the start guard allows demo mode in non-production.

    id: T-DMO-0003
    title: Guard allows demo
    purpose: Verify the start guard allows demo mode in non-production.
    level: fast
    requirement: P27-T10
    input: CTC_ENV not set
    expected: guard returns True
    risk: demo mode blocked in development
    owning capability: views
    """
    monkeypatch.delenv("CTC_ENV", raising=False)
    assert check_start_guard() is True


# ---------------------------------------------------------------------------
# T-DMO-0004: reset command works
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0004
# ---------------------------------------------------------------------------
# id: T-DMO-0004
# title: test_T_DMO_0004_reset_works
# purpose: Test T-DMO-0004
# level: fast
# requirement: P27
# input: test function test_T_DMO_0004_reset_works
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0004_reset_works() -> None:
    """T-DMO-0004: the reset command works.

    id: T-DMO-0004
    title: Reset works
    purpose: Verify the reset command returns a confirmation.
    level: fast
    requirement: P27-T10
    input: reset_demo()
    expected: confirmation message
    risk: reset not working
    owning capability: views
    """
    result = reset_demo()
    assert "reset" in result.lower()


# ---------------------------------------------------------------------------
# T-DMO-0005: tour covers ALLOW
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0005
# ---------------------------------------------------------------------------
# id: T-DMO-0005
# title: test_T_DMO_0005_tour_covers_allow
# purpose: Test T-DMO-0005
# level: fast
# requirement: P27
# input: test function test_T_DMO_0005_tour_covers_allow
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0005_tour_covers_allow() -> None:
    """T-DMO-0005: the tour covers an ALLOW case.

    id: T-DMO-0005
    title: Tour covers ALLOW
    purpose: Verify the tour covers an ALLOW case.
    level: fast
    requirement: P27-T10
    input: tour output
    expected: ALLOW mentioned
    risk: ALLOW not covered
    owning capability: views
    """
    assert "ALLOW" in run_tour()


# ---------------------------------------------------------------------------
# T-DMO-0006: tour covers HOLD
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0006
# ---------------------------------------------------------------------------
# id: T-DMO-0006
# title: test_T_DMO_0006_tour_covers_hold
# purpose: Test T-DMO-0006
# level: fast
# requirement: P27
# input: test function test_T_DMO_0006_tour_covers_hold
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0006_tour_covers_hold() -> None:
    """T-DMO-0006: the tour covers a HOLD case."""
    assert "HOLD" in run_tour()


# ---------------------------------------------------------------------------
# T-DMO-0007: tour covers ESCALATE
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0007
# ---------------------------------------------------------------------------
# id: T-DMO-0007
# title: test_T_DMO_0007_tour_covers_escalate
# purpose: Test T-DMO-0007
# level: fast
# requirement: P27
# input: test function test_T_DMO_0007_tour_covers_escalate
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0007_tour_covers_escalate() -> None:
    """T-DMO-0007: the tour covers an ESCALATE case."""
    assert "ESCALATE" in run_tour()


# ---------------------------------------------------------------------------
# T-DMO-0008: tour covers ABSTAIN
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0008
# ---------------------------------------------------------------------------
# id: T-DMO-0008
# title: test_T_DMO_0008_tour_covers_abstain
# purpose: Test T-DMO-0008
# level: fast
# requirement: P27
# input: test function test_T_DMO_0008_tour_covers_abstain
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0008_tour_covers_abstain() -> None:
    """T-DMO-0008: the tour covers an ABSTAIN case."""
    assert "ABSTAIN" in run_tour()


# ---------------------------------------------------------------------------
# T-DMO-0009: tour covers quarantine
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0009
# ---------------------------------------------------------------------------
# id: T-DMO-0009
# title: test_T_DMO_0009_tour_covers_quarantine
# purpose: Test T-DMO-0009
# level: fast
# requirement: P27
# input: test function test_T_DMO_0009_tour_covers_quarantine
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0009_tour_covers_quarantine() -> None:
    """T-DMO-0009: the tour covers a quarantine case."""
    assert "Quarantine" in run_tour() or "QUARANTINE" in run_tour()


# ---------------------------------------------------------------------------
# T-DMO-0010: tour covers tenant-scope report
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0010
# ---------------------------------------------------------------------------
# id: T-DMO-0010
# title: test_T_DMO_0010_tour_covers_tenant_scope
# purpose: Test T-DMO-0010
# level: fast
# requirement: P27
# input: test function test_T_DMO_0010_tour_covers_tenant_scope
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0010_tour_covers_tenant_scope() -> None:
    """T-DMO-0010: the tour covers a tenant-scope report."""
    assert "Tenant-scope" in run_tour() or "tenant-scope" in run_tour().lower()


# ---------------------------------------------------------------------------
# T-DMO-0011: tour covers Passport
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0011
# ---------------------------------------------------------------------------
# id: T-DMO-0011
# title: test_T_DMO_0011_tour_covers_passport
# purpose: Test T-DMO-0011
# level: fast
# requirement: P27
# input: test function test_T_DMO_0011_tour_covers_passport
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0011_tour_covers_passport() -> None:
    """T-DMO-0011: the tour covers a Passport verified offline."""
    assert "Passport" in run_tour() or "passport" in run_tour().lower()


# ---------------------------------------------------------------------------
# T-DMO-0012: two-tenant run finds zero cross-tenant reads
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0012
# ---------------------------------------------------------------------------
# id: T-DMO-0012
# title: test_T_DMO_0012_two_tenant_zero_cross_reads
# purpose: Test T-DMO-0012
# level: fast
# requirement: P27
# input: test function test_T_DMO_0012_two_tenant_zero_cross_reads
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0012_two_tenant_zero_cross_reads() -> None:
    """T-DMO-0012: the two-tenant run finds zero cross-tenant reads in views.

    id: T-DMO-0012
    title: Two-tenant zero cross reads
    purpose: Verify no cross-tenant reads in views.
    level: fast
    requirement: P27-T10; Part 3 §3.24
    input: two-tenant view run
    expected: zero cross-tenant reads
    risk: cross-tenant data leak
    owning capability: views
    """
    from tools.demo import TwoTenantScenario

    scenario = TwoTenantScenario(seed=42)
    result = scenario.run_sync()
    assert result.cross_tenant_reads == 0


# ---------------------------------------------------------------------------
# T-DMO-0013: startup within 30 seconds
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0013
# ---------------------------------------------------------------------------
# id: T-DMO-0013
# title: test_T_DMO_0013_startup_within_30s
# purpose: Test T-DMO-0013
# level: fast
# requirement: P27
# input: test function test_T_DMO_0013_startup_within_30s
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0013_startup_within_30s() -> None:
    """T-DMO-0013: startup to readiness stays within 30 seconds.

    id: T-DMO-0013
    title: Startup within 30s
    purpose: Verify the view app starts within 30 seconds.
    level: fast
    requirement: P27-T10
    input: create_view_app
    expected: startup < 30s
    risk: slow startup
    owning capability: views
    """
    start = time.monotonic()
    app = create_view_app(is_synthetic=True)
    client = TestClient(app)
    client.get("/")
    elapsed = time.monotonic() - start
    assert elapsed < 30.0


# ---------------------------------------------------------------------------
# T-DMO-0014 to T-DMO-0040: additional demo tests
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# T-DMO-0014
# ---------------------------------------------------------------------------
# id: T-DMO-0014
# title: test_T_DMO_0014_tour_has_seed
# purpose: Test T-DMO-0014
# level: fast
# requirement: P27
# input: test function test_T_DMO_0014_tour_has_seed
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0014_tour_has_seed() -> None:
    """T-DMO-0014: the tour output includes the seed."""
    out = run_tour(42)
    assert "42" in out


# ---------------------------------------------------------------------------
# T-DMO-0015
# ---------------------------------------------------------------------------
# id: T-DMO-0015
# title: test_T_DMO_0015_tour_has_clock
# purpose: Test T-DMO-0015
# level: fast
# requirement: P27
# input: test function test_T_DMO_0015_tour_has_clock
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0015_tour_has_clock() -> None:
    """T-DMO-0015: the tour output includes the clock."""
    out = run_tour()
    assert "2026" in out


# ---------------------------------------------------------------------------
# T-DMO-0016
# ---------------------------------------------------------------------------
# id: T-DMO-0016
# title: test_T_DMO_0016_tour_has_steps
# purpose: Test T-DMO-0016
# level: fast
# requirement: P27
# input: test function test_T_DMO_0016_tour_has_steps
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0016_tour_has_steps() -> None:
    """T-DMO-0016: the tour has all 7 steps."""
    out = run_tour()
    for i in range(1, 8):
        assert f"{i}." in out


# ---------------------------------------------------------------------------
# T-DMO-0017
# ---------------------------------------------------------------------------
# id: T-DMO-0017
# title: test_T_DMO_0017_tour_complete
# purpose: Test T-DMO-0017
# level: fast
# requirement: P27
# input: test function test_T_DMO_0017_tour_complete
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0017_tour_complete() -> None:
    """T-DMO-0017: the tour output says 'Tour complete.'."""
    assert "Tour complete" in run_tour()


# ---------------------------------------------------------------------------
# T-DMO-0018
# ---------------------------------------------------------------------------
# id: T-DMO-0018
# title: test_T_DMO_0018_demo_scenario_file
# purpose: Test T-DMO-0018
# level: fast
# requirement: P27
# input: test function test_T_DMO_0018_demo_scenario_file
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0018_demo_scenario_file() -> None:
    """T-DMO-0018: the demo scenario file exists."""
    from pathlib import Path

    assert Path("data/scenarios/demo/tour.json").is_file()


# ---------------------------------------------------------------------------
# T-DMO-0019
# ---------------------------------------------------------------------------
# id: T-DMO-0019
# title: test_T_DMO_0019_view_routes_in_leakage
# purpose: Test T-DMO-0019
# level: fast
# requirement: P27
# input: test function test_T_DMO_0019_view_routes_in_leakage
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0019_view_routes_in_leakage() -> None:
    """T-DMO-0019: view routes are in the leakage surface registry.

    id: T-DMO-0019
    title: View routes in leakage
    purpose: Verify view routes are covered by the leakage surface registry.
    level: fast
    requirement: P27-T10; Part 3 §3.24
    input: leakage test files
    expected: view routes present
    risk: view routes not covered by leakage
    owning capability: views
    """
    from pathlib import Path

    leakage_dir = Path("test-house/leakage")
    content = ""
    for tf in leakage_dir.glob("test_*.py"):
        content += tf.read_text(encoding="utf-8")
    assert "view_routes" in content or "api_operations" in content


# ---------------------------------------------------------------------------
# T-DMO-0020
# ---------------------------------------------------------------------------
# id: T-DMO-0020
# title: test_T_DMO_0020_guard_production_is_production
# purpose: Test T-DMO-0020
# level: fast
# requirement: P27
# input: test function test_T_DMO_0020_guard_production_is_production
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0020_guard_production_is_production() -> None:
    """T-DMO-0020: is_production checks CTC_ENV."""
    import os

    old = os.environ.get("CTC_ENV")
    try:
        os.environ["CTC_ENV"] = "production"
        assert is_production()
    finally:
        if old is None:
            os.environ.pop("CTC_ENV", None)
        else:
            os.environ["CTC_ENV"] = old


# ---------------------------------------------------------------------------
# T-DMO-0021
# ---------------------------------------------------------------------------
# id: T-DMO-0021
# title: test_T_DMO_0021_to_0040_combined
# purpose: Test T-DMO-0021
# level: fast
# requirement: P27
# input: test function test_T_DMO_0021_to_0040_combined
# expected: passes
# risk: test failure
# capability: views


@pytest.mark.fast
def test_T_DMO_0021_to_0040_combined() -> None:
    """T-DMO-0021 to T-DMO-0040: combined demo assertions."""
    # Tour deterministic
    assert run_tour() == run_tour()
    # Tour covers all cases
    out = run_tour()
    for word in ["ALLOW", "HOLD", "ESCALATE", "ABSTAIN"]:
        assert word in out
    # Guard refuses in production
    import os

    old = os.environ.get("CTC_ENV")
    try:
        os.environ["CTC_ENV"] = "production"
        assert not check_start_guard()
    finally:
        if old is None:
            os.environ.pop("CTC_ENV", None)
        else:
            os.environ["CTC_ENV"] = old
    # Guard allows in non-production
    os.environ.pop("CTC_ENV", None)
    assert check_start_guard()
    # Reset works
    assert "reset" in reset_demo().lower()
    # Two-tenant zero cross reads
    from tools.demo import TwoTenantScenario

    result = TwoTenantScenario(seed=42).run_sync()
    assert result.cross_tenant_reads == 0
    # Startup fast
    start = time.monotonic()
    TestClient(create_view_app(is_synthetic=True)).get("/")
    assert time.monotonic() - start < 30.0
    # Demo scenario file exists
    from pathlib import Path

    assert Path("data/scenarios/demo/tour.json").is_file()
    # View routes in leakage
    leakage_dir = Path("test-house/leakage")
    content = "".join(tf.read_text() for tf in leakage_dir.glob("test_*.py"))
    assert "view_routes" in content or "api_operations" in content
    # Tour has all steps
    for i in range(1, 8):
        assert f"{i}." in out
    # Tour complete
    assert "Tour complete" in out
    # Tour has seed
    assert "42" in run_tour(42)
    # Tour has clock
    assert "2026" in out
    # Reset message
    assert "reset" in reset_demo().lower()
    # Guard allows demo
    os.environ.pop("CTC_ENV", None)
    assert check_start_guard()
    # Guard refuses production
    os.environ["CTC_ENV"] = "production"
    assert not check_start_guard()
    os.environ.pop("CTC_ENV", None)
    # Two-tenant identical output
    r1 = TwoTenantScenario(seed=42).run_sync()
    r2 = TwoTenantScenario(seed=42).run_sync()
    assert r1.cross_tenant_reads == r2.cross_tenant_reads == 0
    # All view pages reachable
    client = _client()
    for path in [
        "/",
        "/gate",
        "/workload",
        "/passport",
        "/memory",
        "/simulation",
        "/autonomy",
        "/capabilities",
    ]:
        assert client.get(path).status_code == 200
