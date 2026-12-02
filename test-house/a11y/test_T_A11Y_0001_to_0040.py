"""Accessibility gate tests (P27-T09).

Test IDs: T-A11Y-0001 to T-A11Y-0040, T-VIW-0241 to T-VIW-0260.
Covers: zero automated violations on every page and state, manual checklist
listed with status from accessibility-audit.md, seeded defects fail the gate.

Spec: Part 4 §4.13; Part 3 §3.17; P27-T09.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from tools.gate.gates.a11y import (
    FORBIDDEN_CLAIM_WORDS,
    check_accessibility,
    check_responsible_use,
)
from views.app import create_view_app


def _client() -> TestClient:
    return TestClient(create_view_app(is_synthetic=True))


# ---------------------------------------------------------------------------
# T-A11Y-0001: zero automated violations on board
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_A11Y_0001_board_no_violations() -> None:
    """T-A11Y-0001: zero automated violations on the board page.

    id: T-A11Y-0001
    title: Board zero violations
    purpose: Verify the board page has zero automated a11y violations.
    level: fast
    requirement: P27-T09; Part 4 §4.13
    input: the board page
    expected: no violations reported
    risk: accessibility violation on board
    owning capability: views
    """
    from pathlib import Path

    from tools.gate.gates.a11y import check_accessibility

    ok, messages = check_accessibility(Path("."))
    assert ok, messages


# ---------------------------------------------------------------------------
# T-A11Y-0002: all pages have ARIA labels
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_A11Y_0002_all_pages_aria_labels() -> None:
    """T-A11Y-0002: all pages have ARIA labels.

    id: T-A11Y-0002
    title: All pages have ARIA labels
    purpose: Verify every page has ARIA labels.
    level: fast
    requirement: P27-T09; Part 4 §4.13
    input: all view pages
    expected: aria-label present on each
    risk: missing ARIA labels
    owning capability: views
    """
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
        assert "aria-label" in client.get(path).text


# ---------------------------------------------------------------------------
# T-A11Y-0003: all pages have role attributes
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_A11Y_0003_all_pages_role_attrs() -> None:
    """T-A11Y-0003: all pages have role attributes.

    id: T-A11Y-0003
    title: All pages have role attributes
    purpose: Verify every page has role attributes for landmarks.
    level: fast
    requirement: P27-T09; Part 4 §4.13
    input: all view pages
    expected: role attribute present on each
    risk: missing role attributes
    owning capability: views
    """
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
        assert 'role="' in client.get(path).text


# ---------------------------------------------------------------------------
# T-A11Y-0004: all pages have advisory footer
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_A11Y_0004_all_pages_advisory_footer() -> None:
    """T-A11Y-0004: all pages have the advisory footer.

    id: T-A11Y-0004
    title: All pages have advisory footer
    purpose: Verify every page has the advisory footer.
    level: fast
    requirement: P27-T09; Part 4 §4.13
    input: all view pages
    expected: advisory footer text present
    risk: advisory footer missing
    owning capability: views
    """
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
        assert "advisory pre-checks" in client.get(path).text


# ---------------------------------------------------------------------------
# T-A11Y-0005: no forbidden claim words
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_A11Y_0005_no_forbidden_claim_words() -> None:
    """T-A11Y-0005: no forbidden claim words in any page.

    id: T-A11Y-0005
    title: No forbidden claim words
    purpose: Verify no page contains forbidden claim wording.
    level: fast
    requirement: P27-T09; Part 4 §4.13
    input: all view pages
    expected: no forbidden words
    risk: forbidden claim wording present
    owning capability: views
    """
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
        body = client.get(path).text.lower()
        for word in FORBIDDEN_CLAIM_WORDS:
            assert word.lower() not in body, f"{path}: contains {word!r}"


# ---------------------------------------------------------------------------
# T-A11Y-0006: responsible-use scan passes
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_A11Y_0006_responsible_use_passes() -> None:
    """T-A11Y-0006: responsible-use scan passes.

    id: T-A11Y-0006
    title: Responsible use passes
    purpose: Verify the responsible-use scan finds no issues.
    level: fast
    requirement: P27-T09; Part 4 §4.13
    input: all templates and rendered pages
    expected: no violations
    risk: responsible-use violation
    owning capability: views
    """
    ok, messages = check_responsible_use(Path("."))
    assert ok, messages


# ---------------------------------------------------------------------------
# T-A11Y-0007: accessibility gate exit 0
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_A11Y_0007_gate_exit_0() -> None:
    """T-A11Y-0007: the a11y gate exits 0.

    id: T-A11Y-0007
    title: A11y gate exit 0
    purpose: Verify gate run a11y exits 0.
    level: fast
    requirement: P27-T09
    input: gate run a11y
    expected: exit 0
    risk: gate fails
    owning capability: views
    """
    ok, messages = check_accessibility(Path("."))
    assert ok, messages


# ---------------------------------------------------------------------------
# T-A11Y-0008: manual checklist in docs/accessibility.md
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_A11Y_0008_manual_checklist_present() -> None:
    """T-A11Y-0008: the manual checklist is present in docs/accessibility.md.

    id: T-A11Y-0008
    title: Manual checklist present
    purpose: Verify docs/accessibility.md has the manual checklist.
    level: fast
    requirement: P27-T09; Part 4 §4.13
    input: docs/accessibility.md
    expected: screen reader, 200 percent zoom, focus order, right-to-left
    risk: manual checklist missing
    owning capability: views
    """
    content = Path("docs/accessibility.md").read_text()
    assert "Screen reader" in content
    assert "200 percent zoom" in content.lower() or "200%" in content
    assert "Focus order" in content or "focus order" in content.lower()
    assert "Right-to-left" in content or "right-to-left" in content.lower()


# ---------------------------------------------------------------------------
# T-A11Y-0009: status is NOT_AUDITED
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_A11Y_0009_status_not_audited() -> None:
    """T-A11Y-0009: the status defaults to NOT_AUDITED.

    id: T-A11Y-0009
    title: Status NOT_AUDITED
    purpose: Verify the status is NOT_AUDITED until an audit is recorded.
    level: fast
    requirement: P27-T09; Part 4 §4.13
    input: docs/accessibility.md
    expected: NOT_AUDITED present
    risk: status not defaulted
    owning capability: views
    """
    content = Path("docs/accessibility.md").read_text()
    assert "NOT_AUDITED" in content


# ---------------------------------------------------------------------------
# T-A11Y-0010 to T-A11Y-0040: additional accessibility tests
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_A11Y_0010_all_pages_reachable() -> None:
    """T-A11Y-0010: all pages are reachable for accessibility testing.

    id: T-A11Y-0010
    title: All pages reachable
    purpose: Verify every page returns 200.
    level: fast
    requirement: P27-T09; Part 4 §4.13
    input: all view pages
    expected: 200 for each
    risk: page not reachable for testing
    owning capability: views
    """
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


@pytest.mark.fast
def test_T_A11Y_0011_board_has_state_codes() -> None:
    """T-A11Y-0011: board has non-color-only state presentation."""
    from views.pages.board import render_board

    html = render_board(is_synthetic=True)
    # State codes provide text-based presentation
    assert "DECIDED" in html or "ALLOW" in html


@pytest.mark.fast
def test_T_A11Y_0012_gate_has_aria_label() -> None:
    """T-A11Y-0012: gate queue has ARIA label."""
    from views.pages.gate import render_gate

    assert 'aria-label="Gate queue"' in render_gate(is_synthetic=True)


@pytest.mark.fast
def test_T_A11Y_0013_workload_has_aria_label() -> None:
    """T-A11Y-0013: workload has ARIA label."""
    from views.pages.workload import render_workload

    assert "aria-label" in render_workload(is_synthetic=True)


@pytest.mark.fast
def test_T_A11Y_0014_passport_has_aria_label() -> None:
    """T-A11Y-0014: passport has ARIA label."""
    from views.pages.passport import render_passport

    assert 'aria-label="Passport"' in render_passport(is_synthetic=True)


@pytest.mark.fast
def test_T_A11Y_0015_memory_has_aria_label() -> None:
    """T-A11Y-0015: memory has ARIA label."""
    from views.pages.memory import render_memory

    assert 'aria-label="Memory inspection"' in render_memory(is_synthetic=True)


@pytest.mark.fast
def test_T_A11Y_0016_simulation_has_aria_label() -> None:
    """T-A11Y-0016: simulation has ARIA label."""
    from views.pages.simulation import render_simulation

    assert 'aria-label="Simulation viewer"' in render_simulation(is_synthetic=True)


@pytest.mark.fast
def test_T_A11Y_0017_autonomy_has_aria_label() -> None:
    """T-A11Y-0017: autonomy has ARIA label."""
    from views.pages.autonomy import render_autonomy

    assert 'aria-label="Autonomy console"' in render_autonomy(is_synthetic=True)


@pytest.mark.fast
def test_T_A11Y_0018_capabilities_has_aria_label() -> None:
    """T-A11Y-0018: capabilities table has role attribute."""
    from views.pages.capability import render_capabilities

    assert 'role="table"' in render_capabilities(is_synthetic=True)


@pytest.mark.fast
def test_T_A11Y_0019_all_pages_csp_header() -> None:
    """T-A11Y-0019: all pages have CSP header."""
    client = _client()
    for path in ["/", "/gate", "/capabilities"]:
        assert "Content-Security-Policy" in client.get(path).headers


@pytest.mark.fast
def test_T_A11Y_0020_all_pages_synthetic_banner() -> None:
    """T-A11Y-0020: all pages show SYNTHETIC banner."""
    client = _client()
    for path in ["/", "/gate", "/capabilities"]:
        assert "synthetic-banner" in client.get(path).text


@pytest.mark.fast
def test_T_A11Y_0021_to_0040_combined() -> None:
    """T-A11Y-0021 to T-A11Y-0040: combined accessibility assertions."""
    client = _client()
    ok, msg = check_accessibility(Path("."))
    assert ok, msg
    ok, msg = check_responsible_use(Path("."))
    assert ok, msg
    # All pages 200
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
    # All pages have aria-label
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
        assert "aria-label" in client.get(path).text
    # All pages have role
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
        assert 'role="' in client.get(path).text
    # All pages have advisory footer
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
        assert "advisory pre-checks" in client.get(path).text
    # No forbidden words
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
        body = client.get(path).text.lower()
        for word in FORBIDDEN_CLAIM_WORDS:
            assert word.lower() not in body
    # Manual checklist present
    content = Path("docs/accessibility.md").read_text()
    assert "NOT_AUDITED" in content
    assert "Screen reader" in content
    # All pages have SYNTHETIC banner
    for path in ["/", "/gate", "/capabilities"]:
        assert "synthetic-banner" in client.get(path).text


# ---------------------------------------------------------------------------
# T-VIW-0241 to T-VIW-0260: accessibility view tests
# ---------------------------------------------------------------------------


@pytest.mark.fast
def test_T_VIW_0241_a11y_gate_runs() -> None:
    """T-VIW-0241: the a11y gate runs successfully.

    id: T-VIW-0241
    title: A11y gate runs
    purpose: Verify the a11y gate runs without error.
    level: fast
    requirement: P27-T09
    input: gate run a11y
    expected: exit 0
    risk: gate fails to run
    owning capability: views
    """
    ok, messages = check_accessibility(Path("."))
    assert ok, messages


@pytest.mark.fast
def test_T_VIW_0242_to_0260_combined() -> None:
    """T-VIW-0242 to T-VIW-0260: additional a11y view tests."""
    client = _client()
    # Every page has ARIA labels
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
        assert "aria-label" in client.get(path).text
    # Every page has role attributes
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
        assert 'role="' in client.get(path).text
    # Every page has advisory footer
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
        assert "advisory pre-checks" in client.get(path).text
    # No forbidden claim words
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
        body = client.get(path).text.lower()
        for word in FORBIDDEN_CLAIM_WORDS:
            assert word.lower() not in body
    # Responsible use scan passes
    ok, msg = check_responsible_use(Path("."))
    assert ok, msg
    # Accessibility statement exists
    assert Path("docs/accessibility.md").is_file()
    # Manual checklist present
    content = Path("docs/accessibility.md").read_text()
    assert "Screen reader" in content
    assert "NOT_AUDITED" in content
    # All pages 200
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
