"""Tests T-DOCS-0177 to T-DOCS-0190: README (P31-T07).

Spec: Part 4 section 4.9; Part 8 section 8.3; P31-T07.
"""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

import pytest

from tools.docs.links import check_links
from tools.docs.readme import (
    A_SENTENCES,
    HONESTY_LINES,
    RESIDUAL_STATEMENT,
    SECTION_TITLES,
    badge_facts,
    capability_rows,
    check_planned_work,
    outputs,
    planned_work,
)
from tools.gate.gates.docs import FORBIDDEN_PATTERNS, check_ticks

REPO = Path(__file__).resolve().parents[2]


def _readme() -> str:
    return (REPO / "README.md").read_text(encoding="utf-8")


def _section(title: str) -> str:
    text = _readme()
    return text.split(f"## {title}\n", 1)[1].split("\n## ", 1)[0]


# ---------------------------------------------------------------------------
# T-DOCS-0177
# ---------------------------------------------------------------------------
# id: T-DOCS-0177
# title: README and badges equal their regeneration from facts
# purpose: Every generated line of the README and every badge equals the facts it is built from.
# level: fast
# requirement: P31-T07
# input: README.md, docs/media/badges/
# expected: byte equality
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0177_readme_regenerates() -> None:
    """T-DOCS-0177: README and badges equal their regeneration from facts."""
    for path, text in outputs(REPO).items():
        assert (REPO / path).read_text(encoding="utf-8") == text, path


# ---------------------------------------------------------------------------
# T-DOCS-0178
# ---------------------------------------------------------------------------
# id: T-DOCS-0178
# title: README sections follow the fixed order and titles
# purpose: Honesty lines are lines 1 and 2; the fourteen section titles appear exactly and in order.
# level: fast
# requirement: P31-T07
# input: README.md
# expected: fixed order
# risk: RSK-J-01
# capability: none
@pytest.mark.fast
def test_T_DOCS_0178_section_order() -> None:
    """T-DOCS-0178: README sections follow the fixed order and titles."""
    lines = _readme().splitlines()
    assert tuple(lines[:2]) == HONESTY_LINES
    titles = [line[3:] for line in lines if line.startswith("## ")]
    assert tuple(titles) == SECTION_TITLES


# ---------------------------------------------------------------------------
# T-DOCS-0179
# ---------------------------------------------------------------------------
# id: T-DOCS-0179
# title: README carries every required fixed line
# purpose: Name, tagline, level, author, fixed sentences, statement and hero texts present.
# level: fast
# requirement: P31-T07
# input: README.md
# expected: all required lines present
# risk: RSK-P-15
# capability: none
@pytest.mark.fast
def test_T_DOCS_0179_required_lines() -> None:
    """T-DOCS-0179: README carries every required fixed line."""
    text = _readme()
    required = [
        "# Evidence-Grounded Control Tower",
        "Evidence-grounded advisory pre-checks for customs and transit cases.",
        "Enterprise Production-Grade Tier 5",
        "AI Architect Amin Azimi - End to End System Development & Business Challenge",
        "Azimi Innovation Lab",
        "Project: Evidence-Grounded Control Tower",
        "SYNTHETIC DATA",
        "Animated capture of a synthetic case moving from creation to its Passport in the "
        "interactive API documentation.",
        RESIDUAL_STATEMENT,
        *A_SENTENCES.values(),
    ]
    for line in required:
        assert line in text, line
    assert re.search(r"^Version 1, [A-Z][a-z]+ \d{4}$", text, re.MULTILINE)


# ---------------------------------------------------------------------------
# T-DOCS-0180
# ---------------------------------------------------------------------------
# id: T-DOCS-0180
# title: README holds no code block
# purpose: No fenced and no indented code block appears.
# level: fast
# requirement: P31-T07
# input: README.md
# expected: no code block
# risk: RSK-J-01
# capability: none
@pytest.mark.fast
def test_T_DOCS_0180_no_code_blocks() -> None:
    """T-DOCS-0180: README holds no code block."""
    text = _readme()
    assert "```" not in text
    assert "~~~" not in text
    assert not re.search(r"^(    |\t)\S", text, re.MULTILINE)


# ---------------------------------------------------------------------------
# T-DOCS-0181
# ---------------------------------------------------------------------------
# id: T-DOCS-0181
# title: README holds no forbidden or marketing pattern
# purpose: No pattern of the docs gate list and no forbidden claim phrase appears.
# level: fast
# requirement: P31-T07
# input: README.md
# expected: no hit
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0181_no_forbidden_patterns() -> None:
    """T-DOCS-0181: README holds no forbidden or marketing pattern."""
    lower = _readme().lower()
    for pattern in (
        *FORBIDDEN_PATTERNS,
        "state of the art",
        "best in class",
        "error-free",
        "legally binding",
    ):
        assert pattern.lower() not in lower, pattern


# ---------------------------------------------------------------------------
# T-DOCS-0182
# ---------------------------------------------------------------------------
# id: T-DOCS-0182
# title: The capability index has 40 rows mapped to facts
# purpose: Each row equals the capability reference and its build state equals the ledger fact.
# level: fast
# requirement: P31-T07
# input: README.md, docs/reference/capabilities.md, ledgers
# expected: 40 matching rows
# risk: RSK-P-14
# capability: none
@pytest.mark.fast
def test_T_DOCS_0182_capability_index_facts() -> None:
    """T-DOCS-0182: The capability index has 40 rows mapped to facts."""
    rows = capability_rows(REPO)
    assert len(rows) == 40
    section = _section("7 Capabilities")
    for cap, name, purpose, state in rows:
        assert f"| {cap} | {name} | {purpose} | {state} |" in section
        if state.startswith("BUILT"):
            phase = state.split("(", 1)[1].split(")", 1)[0]
            ledger = (REPO / "docs/ledger" / f"{phase}.md").read_text(encoding="utf-8")
            assert f"{phase}-END2 DONE" in ledger


# ---------------------------------------------------------------------------
# T-DOCS-0183
# ---------------------------------------------------------------------------
# id: T-DOCS-0183
# title: Build Progress lists every phase with gate-set marks
# purpose: One row per registered phase; a tick only for completed phases; only tick or empty box.
# level: fast
# requirement: P31-T07
# input: README.md and phases.toml
# expected: rows equal phases, ticks allowed
# risk: RSK-J-02
# capability: none
@pytest.mark.fast
def test_T_DOCS_0183_build_progress_rows() -> None:
    """T-DOCS-0183: Build Progress lists every phase with gate-set marks."""
    phases = tomllib.loads((REPO / "tools/gate/phases.toml").read_text(encoding="utf-8"))["phase"]
    section = _section("9 Build Progress")
    rows = re.findall(r"^\| (P\d{2}) \| [^|]+ \| ([^|]+) \|$", section, re.MULTILINE)
    assert [r[0] for r in rows] == sorted(p for p in phases if p != "P00")
    state = json.loads((REPO / "docs/state/STATE.json").read_text(encoding="utf-8"))
    assert check_ticks(section, state["last_completed_phase"]) == []
    for _phase, mark in rows:
        assert mark.strip() == "☐" or re.fullmatch(r"✓ [A-Z][a-z]+ \d{4}", mark.strip())


# ---------------------------------------------------------------------------
# T-DOCS-0184
# ---------------------------------------------------------------------------
# id: T-DOCS-0184
# title: The gate summary equals the gate catalogue
# purpose: Each catalogued gate appears once with its cadence and activation phase.
# level: fast
# requirement: P31-T07
# input: README.md and tools/gate/catalogue.toml
# expected: equal rows
# risk: RSK-J-02
# capability: none
@pytest.mark.fast
def test_T_DOCS_0184_gate_table_facts() -> None:
    """T-DOCS-0184: The gate summary equals the gate catalogue."""
    catalogue = tomllib.loads((REPO / "tools/gate/catalogue.toml").read_text(encoding="utf-8"))[
        "gate"
    ]
    section = _section("10 Quality gates")
    rows = re.findall(r"^\| ([a-z0-9-]+) \| ([A-Z]*) \| (P\d{2}) \|$", section, re.MULTILINE)
    assert sorted(rows) == sorted(
        (name, str(gate.get("cadence", "")), str(gate.get("activates_in", "")))
        for name, gate in catalogue.items()
    )


# ---------------------------------------------------------------------------
# T-DOCS-0185
# ---------------------------------------------------------------------------
# id: T-DOCS-0185
# title: The claims-versus-reality table equals the claims register
# purpose: Each registered claim appears with its wording, type, evidence and label.
# level: fast
# requirement: P31-T07
# input: README.md and claims/register.json
# expected: one row per claim
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0185_claims_table_facts() -> None:
    """T-DOCS-0185: The claims-versus-reality table equals the claims register."""
    claims = json.loads((REPO / "claims/register.json").read_text(encoding="utf-8"))["claims"]
    section = _section("8 Trust model")
    assert section.count("\n| CLM-") == len(claims)
    for claim in claims:
        row = (
            f"| {claim['id']} | {claim['wording']} | {claim['type']} | "
            f"{', '.join(claim['evidence'])} | {claim['label']} |"
        )
        assert row in section, claim["id"]


# ---------------------------------------------------------------------------
# T-DOCS-0186
# ---------------------------------------------------------------------------
# id: T-DOCS-0186
# title: Badges equal the facts they state
# purpose: Each badge SVG and its alternative text carry exactly the fact value.
# level: fast
# requirement: P31-T07
# input: docs/media/badges/*.svg
# expected: equal label and value
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0186_badges_equal_facts() -> None:
    """T-DOCS-0186: Badges equal the facts they state."""
    facts = badge_facts(REPO)
    assert set(facts) == {"build", "version", "licence", "level"}
    assert facts["licence"][1] == "proprietary, all rights reserved"
    assert facts["level"][1] == "Enterprise Production-Grade Tier 5"
    text = _readme()
    for name, (label, value) in facts.items():
        svg = (REPO / f"docs/media/badges/{name}.svg").read_text(encoding="utf-8")
        assert f"<title>{label}: {value}</title>" in svg.replace("&amp;", "&")
        assert f"![{label}: {value}](docs/media/badges/{name}.svg)" in text


# ---------------------------------------------------------------------------
# T-DOCS-0187
# ---------------------------------------------------------------------------
# id: T-DOCS-0187
# title: The planned-work table equals docs/planned-work.toml
# purpose: The Trust model table rows are the rows of the file and every row is valid.
# level: fast
# requirement: P31-T07
# input: docs/planned-work.toml and README.md
# expected: equal rows, no problem
# risk: residual risks hidden from readers
# capability: none
@pytest.mark.fast
def test_T_DOCS_0187_planned_work_table() -> None:
    """T-DOCS-0187: The planned-work table equals docs/planned-work.toml."""
    rows = planned_work(REPO)
    assert [r["id"] for r in rows] == ["PW-01", "PW-02", "PW-03", "PW-04"]
    assert check_planned_work(rows, REPO) == []
    section = _section("8 Trust model")
    for row in rows:
        assert (
            f"| {row['id']} | {row['kind']} | {row['sentence']} | {row['register_id']} |" in section
        )


# ---------------------------------------------------------------------------
# T-DOCS-0188
# ---------------------------------------------------------------------------
# id: T-DOCS-0188
# title: A planned-work row with an unresolved register id fails
# purpose: A row naming an id that no register holds is reported.
# level: fast
# requirement: P31-T07
# input: a row with D-999
# expected: one resolve error
# risk: residual risks hidden from readers
# capability: none
@pytest.mark.fast
def test_T_DOCS_0188_unresolved_register_id_fails() -> None:
    """T-DOCS-0188: A planned-work row with an unresolved register id fails."""
    row = {
        "id": "PW-09",
        "kind": "PLANNED",
        "sentence": "A neutral sentence.",
        "register_id": "D-999",
    }
    errors = check_planned_work([row], REPO)
    assert errors == ["PW-09: register id does not resolve: D-999"]


# ---------------------------------------------------------------------------
# T-DOCS-0189
# ---------------------------------------------------------------------------
# id: T-DOCS-0189
# title: A planned-work row with marketing or comparative wording fails
# purpose: Comparative wording and a day-level date are both reported.
# level: fast
# requirement: P31-T07
# input: a row with banned wording and a date
# expected: two errors
# risk: documentation claiming more than the system shows
# capability: none
@pytest.mark.fast
def test_T_DOCS_0189_marketing_wording_fails() -> None:
    """T-DOCS-0189: A planned-work row with marketing or comparative wording fails."""
    row = {
        "id": "PW-10",
        "kind": "PLANNED",
        "sentence": "A faster reader than others from 2027-01-15.",
        "register_id": "D-40",
    }
    errors = check_planned_work([row], REPO)
    assert any("faster" in e for e in errors)
    assert any("date finer than a month" in e for e in errors)


# ---------------------------------------------------------------------------
# T-DOCS-0190
# ---------------------------------------------------------------------------
# id: T-DOCS-0190
# title: README dates are month-level and its links resolve
# purpose: No day-level date appears and every link reaches a file or an allowlisted host.
# level: fast
# requirement: P31-T07
# input: README.md
# expected: no exact date, no broken link
# risk: RSK-J-01
# capability: none
@pytest.mark.fast
def test_T_DOCS_0190_month_dates_and_links() -> None:
    """T-DOCS-0190: README dates are month-level and its links resolve."""
    text = _readme()
    assert not re.search(r"\b\d{4}-\d{2}-\d{2}\b", text)
    months = "January|February|March|April|May|June|July|August|September|October|November|December"
    assert not re.search(rf"\b\d{{1,2}} ({months}) \d{{4}}\b", text)
    assert check_links(REPO / "README.md", REPO) == []
