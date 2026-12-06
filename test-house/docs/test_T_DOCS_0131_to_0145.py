"""Tests T-DOCS-0131 to T-DOCS-0145: operations documents and runbooks (P31-T03).

Spec: Part 7 section 7.2 item 10; P31-T03.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

from tools.canary import OBJECTIVES
from tools.docs.examples import Example, check_examples, collect_examples, run_example
from tools.docs.stack import PROCEDURES, run_procedure

REPO = Path(__file__).resolve().parents[2]
RUNBOOK_DIR = REPO / "docs" / "runbook"
OPERATIONS = REPO / "docs" / "operations" / "README.md"

#: Runbook list of Part 7 section 7.2 item 10.
RUNBOOKS = {
    "RB-01": "Start and stop",
    "RB-02": "Deployment and rollback",
    "RB-03": "Key rotation",
    "RB-04": "Crypto-erasure",
    "RB-05": "Restore",
    "RB-06": "Exit to a second host",
    "RB-07": "Freeze and lift",
    "RB-08": "Canary and objectives",
    "RB-09": "Incident checklist",
    "RB-10": "Limits and budgets",
}
SECTIONS = ["## Trigger", "## Owner action", "## Steps", "## Verification", "## Ledger record"]


def _runbooks() -> dict[str, Path]:
    found: dict[str, Path] = {}
    for path in sorted(RUNBOOK_DIR.glob("RB-*.md")):
        found[path.name[:5]] = path
    return found


def _write(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "doc.md"
    path.write_text(body, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# T-DOCS-0131
# ---------------------------------------------------------------------------
# id: T-DOCS-0131
# title: The ten runbooks of the risk section exist
# purpose: Every runbook RB-01 to RB-10 has its own document.
# level: fast
# requirement: P31-T03
# input: docs/runbook/
# expected: exactly RB-01 to RB-10 with their titles
# risk: RSK-J-08
# capability: none
@pytest.mark.fast
def test_T_DOCS_0131_ten_runbooks_present() -> None:
    """T-DOCS-0131: The ten runbooks of the risk section exist."""
    found = _runbooks()
    assert sorted(found) == sorted(RUNBOOKS)
    for rb_id, title in RUNBOOKS.items():
        first = found[rb_id].read_text(encoding="utf-8").splitlines()[0]
        assert first == f"# {rb_id} {title}"


# ---------------------------------------------------------------------------
# T-DOCS-0132
# ---------------------------------------------------------------------------
# id: T-DOCS-0132
# title: Every runbook follows the template order
# purpose: Trigger, owner action, steps, verification and ledger record appear in order.
# level: fast
# requirement: P31-T03
# input: each runbook
# expected: the five sections in template order
# risk: RSK-J-08
# capability: none
@pytest.mark.fast
def test_T_DOCS_0132_template_sections_in_order() -> None:
    """T-DOCS-0132: Every runbook follows the template order."""
    for path in _runbooks().values():
        text = path.read_text(encoding="utf-8")
        positions = [text.find(section + "\n") for section in SECTIONS]
        assert all(p >= 0 for p in positions), path.name
        assert positions == sorted(positions), path.name


# ---------------------------------------------------------------------------
# T-DOCS-0133
# ---------------------------------------------------------------------------
# id: T-DOCS-0133
# title: Every runbook carries an executable rehearsal
# purpose: Each procedure has at least one command the docs gate runs.
# level: fast
# requirement: P31-T03
# input: each runbook
# expected: one or more example blocks per runbook
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0133_each_runbook_has_rehearsal() -> None:
    """T-DOCS-0133: Every runbook carries an executable rehearsal."""
    for path in _runbooks().values():
        assert collect_examples(path), path.name


# ---------------------------------------------------------------------------
# T-DOCS-0134
# ---------------------------------------------------------------------------
# id: T-DOCS-0134
# title: Each documented procedure runs to its documented result
# purpose: The printed output of every runbook command equals the documented output.
# level: fast
# requirement: P31-T03
# input: all runbooks and the operations document
# expected: no difference
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0134_procedures_reach_documented_result() -> None:
    """T-DOCS-0134: Each documented procedure runs to its documented result."""
    paths = [*sorted(RUNBOOK_DIR.glob("RB-*.md")), OPERATIONS]
    count, errors = check_examples(paths)
    assert count >= len(RUNBOOKS)
    assert errors == []


# ---------------------------------------------------------------------------
# T-DOCS-0135
# ---------------------------------------------------------------------------
# id: T-DOCS-0135
# title: A stale command fails
# purpose: A command naming a procedure that no longer exists is reported.
# level: fast
# requirement: P31-T03
# input: an example with an unknown procedure
# expected: a stale command error
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0135_stale_command_fails(tmp_path: Path) -> None:
    """T-DOCS-0135: A stale command fails."""
    path = _write(tmp_path, "```text\n$ python -m tools.docs.stack rb-00-removed\nok\n```\n")
    _count, errors = check_examples([path])
    assert len(errors) == 1
    assert "stale command" in errors[0]


# ---------------------------------------------------------------------------
# T-DOCS-0136
# ---------------------------------------------------------------------------
# id: T-DOCS-0136
# title: A changed documented result fails
# purpose: A documented output that differs from the real output is reported.
# level: fast
# requirement: P31-T03
# input: RB-07 with an edited output line
# expected: an output difference error
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0136_changed_output_fails(tmp_path: Path) -> None:
    """T-DOCS-0136: A changed documented result fails."""
    body = (
        "```text\n$ python -m tools.docs.stack rb-07-freeze-lift\n"
        "command while frozen: accepted\ncommand after lift: accepted\n```\n"
    )
    _count, errors = check_examples([_write(tmp_path, body)])
    assert len(errors) == 1
    assert "output differs" in errors[0]


# ---------------------------------------------------------------------------
# T-DOCS-0137
# ---------------------------------------------------------------------------
# id: T-DOCS-0137
# title: A command the gate cannot run fails
# purpose: Only demo-stack commands may appear in example blocks.
# level: fast
# requirement: P31-T03
# input: an example with another command
# expected: a not executable error
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0137_foreign_command_fails() -> None:
    """T-DOCS-0137: A command the gate cannot run fails."""
    example = Example(path=Path("doc.md"), line=1, command="rm -rf build", expected=())
    errors = run_example(example)
    assert len(errors) == 1
    assert "not executable" in errors[0]


# ---------------------------------------------------------------------------
# T-DOCS-0138
# ---------------------------------------------------------------------------
# id: T-DOCS-0138
# title: The operations document indexes every runbook
# purpose: Each runbook is linked from docs/operations and every link resolves.
# level: fast
# requirement: P31-T03
# input: docs/operations/README.md
# expected: ten resolving runbook links
# risk: residual risks hidden from readers
# capability: none
@pytest.mark.fast
def test_T_DOCS_0138_operations_index_links() -> None:
    """T-DOCS-0138: The operations document indexes every runbook."""
    text = OPERATIONS.read_text(encoding="utf-8")
    links = re.findall(r"\]\((\.\./runbook/RB-[^)]+)\)", text)
    assert len(links) == len(RUNBOOKS)
    for link in links:
        assert (OPERATIONS.parent / link).resolve().is_file(), link


# ---------------------------------------------------------------------------
# T-DOCS-0139
# ---------------------------------------------------------------------------
# id: T-DOCS-0139
# title: The incident checklist covers the four named cases
# purpose: RB-09 covers exposure, key compromise, provider outage and stale data.
# level: fast
# requirement: P31-T03
# input: RB-09
# expected: all four cases present
# risk: RSK-P-07
# capability: none
@pytest.mark.fast
def test_T_DOCS_0139_incident_cases_covered() -> None:
    """T-DOCS-0139: The incident checklist covers the four named cases."""
    text = _runbooks()["RB-09"].read_text(encoding="utf-8")
    for case in (
        "Suspected cross-tenant exposure",
        "Key compromise",
        "Model provider outage",
        "Stale reference data",
    ):
        assert case in text, case


# ---------------------------------------------------------------------------
# T-DOCS-0140
# ---------------------------------------------------------------------------
# id: T-DOCS-0140
# title: The command line prints what the gate compares
# purpose: The documented command run as a process prints the same lines as the in-process run.
# level: fast
# requirement: P31-T03
# input: python -m tools.docs.stack rb-07-freeze-lift
# expected: exit 0 and equal lines
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0140_cli_matches_in_process() -> None:
    """T-DOCS-0140: The command line prints what the gate compares."""
    result = subprocess.run(
        [sys.executable, "-m", "tools.docs.stack", "rb-07-freeze-lift"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert result.returncode == 0
    assert result.stdout.splitlines() == run_procedure("rb-07-freeze-lift")


# ---------------------------------------------------------------------------
# T-DOCS-0141
# ---------------------------------------------------------------------------
# id: T-DOCS-0141
# title: An unknown procedure exits 2
# purpose: The command line refuses a name that is not registered.
# level: fast
# requirement: P31-T03
# input: python -m tools.docs.stack rb-99
# expected: exit 2
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0141_unknown_procedure_exit_two() -> None:
    """T-DOCS-0141: An unknown procedure exits 2."""
    result = subprocess.run(
        [sys.executable, "-m", "tools.docs.stack", "rb-99"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert result.returncode == 2
    assert "unknown procedure" in result.stderr


# ---------------------------------------------------------------------------
# T-DOCS-0142
# ---------------------------------------------------------------------------
# id: T-DOCS-0142
# title: Every runbook procedure is deterministic
# purpose: Two runs of each procedure print equal lines.
# level: fast
# requirement: P31-T03
# input: every rb- procedure twice
# expected: equal output
# risk: stale examples
# capability: none
@pytest.mark.fast
def test_T_DOCS_0142_procedures_deterministic() -> None:
    """T-DOCS-0142: Every runbook procedure is deterministic."""
    for name in sorted(PROCEDURES):
        if name.startswith("rb-"):
            assert run_procedure(name) == run_procedure(name), name


# ---------------------------------------------------------------------------
# T-DOCS-0143
# ---------------------------------------------------------------------------
# id: T-DOCS-0143
# title: Every runbook procedure is documented in its runbook
# purpose: Each rb- procedure appears in exactly one runbook.
# level: fast
# requirement: P31-T03
# input: runbooks and the procedure registry
# expected: a one-to-one mapping
# risk: residual risks hidden from readers
# capability: none
@pytest.mark.fast
def test_T_DOCS_0143_each_procedure_documented_once() -> None:
    """T-DOCS-0143: Every runbook procedure is documented in its runbook."""
    used: dict[str, int] = {}
    for path in _runbooks().values():
        for example in collect_examples(path):
            name = example.command.rsplit(" ", 1)[-1]
            used[name] = used.get(name, 0) + 1
    rb_names = sorted(n for n in PROCEDURES if n.startswith("rb-"))
    assert sorted(used) == rb_names
    assert set(used.values()) == {1}


# ---------------------------------------------------------------------------
# T-DOCS-0144
# ---------------------------------------------------------------------------
# id: T-DOCS-0144
# title: The objectives table equals the declared objectives
# purpose: The operations document states the objectives declared as data.
# level: fast
# requirement: P31-T03
# input: docs/operations and OBJECTIVES
# expected: each target value present
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0144_objectives_equal_data() -> None:
    """T-DOCS-0144: The objectives table equals the declared objectives."""
    text = OPERATIONS.read_text(encoding="utf-8")
    for objective in OBJECTIVES:
        assert f"| {objective['target']}" in text, objective["name"]


# ---------------------------------------------------------------------------
# T-DOCS-0145
# ---------------------------------------------------------------------------
# id: T-DOCS-0145
# title: Operations documents hold no placeholder and no exact date
# purpose: The documents are complete and dates are month-level.
# level: fast
# requirement: P31-T03
# input: runbooks and operations
# expected: no placeholder marker and no day-level date
# risk: RSK-J-01
# capability: none
@pytest.mark.fast
def test_T_DOCS_0145_no_placeholder_or_exact_date() -> None:
    """T-DOCS-0145: Operations documents hold no placeholder and no exact date."""
    for path in [*RUNBOOK_DIR.glob("*.md"), OPERATIONS]:
        text = path.read_text(encoding="utf-8")
        for marker in ("TODO", "FIXME", "TBD", "<!--", "placeholder"):
            assert marker not in text, (path.name, marker)
        assert re.search(r"\b\d{4}-\d{2}-\d{2}\b", text) is None, path.name
