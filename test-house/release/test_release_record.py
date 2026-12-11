"""Release record and owner decision packet tests (P32-T06).

Test IDs: T-REL-0033 to T-REL-0048.
Covers: the release record is reproducible, every statement maps to a generated
fact and no exact date appears; the owner decision packet equals the registers,
every entry has a consequence and a safe default, and no entry recommends
shipping or claims compliance.

Spec: P32-T06; <<<P7-RELEASE>>>.
"""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

import pytest

import tools.release.record as record
from tools.release import project_version, release_month
from tools.release.registers import (
    load_decisions,
    load_verifications,
    render_registers,
    scenario_statuses,
)

ROOT = Path(__file__).resolve().parents[2]
RELEASE = ROOT / "docs" / "release"


def _text(name: str) -> str:
    return (RELEASE / name).read_text(encoding="utf-8")


def _facts(name: str) -> dict[str, object]:
    data = json.loads(_text(name))
    assert isinstance(data, dict)
    return data


def _record_text() -> str:
    return (ROOT / record.record_path(ROOT)).read_text(encoding="utf-8")


def _packet_ids() -> set[str]:
    return {e["id"] for e in record.packet_entries(ROOT)}


# ---------------------------------------------------------------------------
# T-REL-0033 — The release record is reproducible
# ---------------------------------------------------------------------------
# id: T-REL-0033
# title: The release record is reproducible
# purpose: the committed record equals a fresh rendering from committed facts
# level: fast
# requirement: P32-T06
# input: docs/release/*.json, registers, run parameters
# expected: rendered text equals the committed RELEASE file
# risk: a hand-edited release record
# capability: none


@pytest.mark.fast
def test_t_rel_0033_record_reproducible() -> None:
    """The record regenerates byte for byte."""
    assert record.render_record(ROOT) == _record_text()


# ---------------------------------------------------------------------------
# T-REL-0034 — The record names the version, month and artifact hashes
# ---------------------------------------------------------------------------
# id: T-REL-0034
# title: The record names the version, month and artifact hashes
# purpose: version, release month and every checksum come from the facts
# level: fast
# requirement: P32-T06
# input: the record and docs/release/artifacts.json
# expected: the record file name, heading and artifact rows match the facts
# risk: the record lists artifacts that were not built
# capability: none


@pytest.mark.fast
def test_t_rel_0034_version_month_artifacts() -> None:
    """Version, month and checksums match the facts."""
    text = _record_text()
    version = project_version(ROOT)
    assert record.record_path(ROOT).name == f"RELEASE-{version}.md"
    assert f"Version {version}, {release_month(ROOT)}." in text
    artifacts = _facts("artifacts.json")
    assert artifacts["version"] == version
    for item in artifacts["checksums"]:  # type: ignore[attr-defined]
        assert f"| {item['name']} | `{item['sha256']}` |" in text


# ---------------------------------------------------------------------------
# T-REL-0035 — No exact date appears in the record or the packet
# ---------------------------------------------------------------------------
# id: T-REL-0035
# title: No exact date appears in the record or the packet
# purpose: dates are month-level only (Part 1 §11.2)
# level: fast
# requirement: P32-T06
# input: RELEASE file and owner-decisions.md
# expected: no YYYY-MM-DD and no day-month-year form
# risk: an exact date leaks into the release documents
# capability: none


@pytest.mark.fast
def test_t_rel_0035_no_exact_date() -> None:
    """Both documents carry months only."""
    months = "January|February|March|April|May|June|July|August|September|October|November|December"
    for text in (_record_text(), _text("owner-decisions.md")):
        assert not re.search(r"\b\d{4}-\d{2}-\d{2}\b", text)
        assert not re.search(rf"\b\d{{1,2}} (?:{months}) \d{{4}}\b", text)


# ---------------------------------------------------------------------------
# T-REL-0036 — The gate table equals the gate results
# ---------------------------------------------------------------------------
# id: T-REL-0036
# title: The gate table equals the gate results
# purpose: every row of the record's gate table comes from gate-table.json
# level: fast
# requirement: P32-T06
# input: the record and docs/release/gate-table.json
# expected: one row per gate with its exit code; every gate exited 0
# risk: the record shows gates that did not run
# capability: none


@pytest.mark.fast
def test_t_rel_0036_gate_table() -> None:
    """Gate rows match the generated table."""
    text = _record_text()
    table = _facts("gate-table.json")
    assert table["set"] == "release" and table["all_exit_zero"] is True
    for row in table["gates"]:  # type: ignore[attr-defined]
        assert f"| {row['gate']} | {row['cadence']} | {row['activates_in']} | 0 |" in text


# ---------------------------------------------------------------------------
# T-REL-0037 — The audit status equals the audit pass
# ---------------------------------------------------------------------------
# id: T-REL-0037
# title: The audit status equals the audit pass
# purpose: tree hash, binding and comparison come from audit-pass.json
# level: fast
# requirement: P32-T06
# input: the record and docs/release/audit-pass.json
# expected: the tree hash and the holding binding are stated
# risk: the record states a binding that was not checked
# capability: none


@pytest.mark.fast
def test_t_rel_0037_audit_status() -> None:
    """The audit section reflects the audit pass."""
    audit = _facts("audit-pass.json")
    text = _record_text()
    assert f"Production tree hash `{audit['tree_hash']}`" in text
    assert audit["binding_ok"] is True and "stamps: holds" in text
    assert "no difference in findings" in text


# ---------------------------------------------------------------------------
# T-REL-0038 — The drill measurements are in the record
# ---------------------------------------------------------------------------
# id: T-REL-0038
# title: The drill measurements are in the record
# purpose: restore, exit and canary results from drills.json appear in the record
# level: fast
# requirement: P32-T06
# input: the record and docs/release/drills.json
# expected: the measured values and the canary decisions are present
# risk: drill results missing from the release record
# capability: none


@pytest.mark.fast
def test_t_rel_0038_drills_in_record() -> None:
    """Drill measurements and canary decisions are listed."""
    drills = _facts("drills.json")
    text = _record_text()
    restore = drills["restore"]
    assert isinstance(restore, dict)
    assert f"recovery time {restore['recovery_time_seconds']} s" in text
    assert f"Candidate `{drills['candidate']}`" in text
    assert "| canary promotion | PROMOTED (CANARY_PASSED)" in text


# ---------------------------------------------------------------------------
# T-REL-0039 — Known limits and parked phases come from their sources
# ---------------------------------------------------------------------------
# id: T-REL-0039
# title: Known limits and parked phases come from their sources
# purpose: the limits list equals the LIMIT rows; parked phases equal the run parameters
# level: fast
# requirement: P32-T06
# input: docs/planned-work.toml, run parameters, the record
# expected: every LIMIT row and every parked phase appears
# risk: the record hides a known limit
# capability: none


@pytest.mark.fast
def test_t_rel_0039_limits_and_parked() -> None:
    """Limits and parked phases are listed."""
    text = _record_text()
    rows = tomllib.loads((ROOT / "docs/planned-work.toml").read_text("utf-8"))["row"]
    for row in rows:
        if row["kind"] == "LIMIT":
            assert f"- {row['id']}: {row['sentence']}" in text
    assert "Made without the PARKED phases: P19, P20." in text


# ---------------------------------------------------------------------------
# T-REL-0040 — Every open verification item is in the record
# ---------------------------------------------------------------------------
# id: T-REL-0040
# title: Every open verification item is in the record
# purpose: open V-items and the labels they affect are listed
# level: fast
# requirement: P32-T06
# input: risk-management/registers/verifications.json and the record
# expected: one row per V-item that is not VERIFIED
# risk: a hidden open verification item
# capability: none


@pytest.mark.fast
def test_t_rel_0040_open_verifications_listed() -> None:
    """Every open V-item has a row."""
    text = _record_text()
    for row in load_verifications(ROOT):
        if row["status"] != "VERIFIED":
            assert f"| {row['id']} | {row['status']} |" in text


# ---------------------------------------------------------------------------
# T-REL-0041 — The owner decision packet is reproducible
# ---------------------------------------------------------------------------
# id: T-REL-0041
# title: The owner decision packet is reproducible
# purpose: the committed packet equals a fresh rendering
# level: fast
# requirement: P32-T06
# input: registers, release facts, run parameters
# expected: rendered text equals owner-decisions.md; check reports nothing
# risk: a hand-edited owner packet
# capability: none


@pytest.mark.fast
def test_t_rel_0041_packet_reproducible() -> None:
    """The packet regenerates byte for byte and the check is clean."""
    assert record.render_packet(ROOT) == _text("owner-decisions.md")
    assert record.check(ROOT) == []


# ---------------------------------------------------------------------------
# T-REL-0042 — The packet equals the registers
# ---------------------------------------------------------------------------
# id: T-REL-0042
# title: The packet equals the registers
# purpose: every open D-item and V-item has exactly one entry; registers regenerate
# level: fast
# requirement: P32-T06
# input: decisions.json, verifications.json, directive or its stub
# expected: entry ids equal the open register ids; register files regenerate identically
# risk: an open owner item is missing from the packet
# capability: none


@pytest.mark.fast
def test_t_rel_0042_packet_equals_registers() -> None:
    """Open register rows and packet entries correspond one to one."""
    open_d = {str(r["id"]) for r in load_decisions(ROOT) if r["status"] != "APPROVED"}
    open_v = {str(r["id"]) for r in load_verifications(ROOT) if r["status"] != "VERIFIED"}
    ids = [e["id"] for e in record.packet_entries(ROOT)]
    assert len(ids) == len(set(ids))
    assert open_d | open_v <= set(ids)
    assert {i for i in ids if re.fullmatch(r"[DV]-\d+", i)} == open_d | open_v
    directive = (ROOT / "directive.txt").read_text(encoding="utf-8")
    if "<<<P8-REGISTERS>>>" in directive:
        for path, text in render_registers(directive).items():
            assert (ROOT / path).read_text(encoding="utf-8") == text
    elif "Maintenance Phases P" not in directive and "Final Completion Phases P" not in directive:
        # Neither the full directive, the owner's maintenance directive, nor
        # the final-completion directive: the only other permitted contents
        # are the P32 stub and the development directive archive written by
        # the P40-T07 closing act.
        assert (ROOT / "directive.txt").read_bytes() == (
            ROOT / "tools/gate/stub.txt"
        ).read_bytes() or directive.lstrip().startswith("# Development directive archive")


# ---------------------------------------------------------------------------
# T-REL-0043 — A missing open D-item fails the packet check
# ---------------------------------------------------------------------------
# id: T-REL-0043
# title: A missing open D-item fails the packet check
# purpose: a new open decision in the register makes the committed packet stale
# level: fast
# requirement: P32-T06
# input: the decision register with one seeded OPEN row
# expected: the entry appears in packet_entries and check reports a stale packet
# risk: an open decision is not shown to the owner
# capability: none


@pytest.mark.fast
def test_t_rel_0043_missing_decision_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    """A seeded open decision is reported."""
    rows = [*load_decisions(ROOT), {"id": "D-99", "title": "seeded", "status": "OPEN"}]
    monkeypatch.setattr(record, "load_decisions", lambda root: rows)
    assert "D-99" in {e["id"] for e in record.packet_entries(ROOT)}
    assert "stale generated file: docs/release/owner-decisions.md" in record.check(ROOT)


# ---------------------------------------------------------------------------
# T-REL-0044 — An unaccepted risk above the threshold is in the packet
# ---------------------------------------------------------------------------
# id: T-REL-0044
# title: An unaccepted risk above the threshold is in the packet
# purpose: every risk at or above the register threshold has an entry with its status
# level: fast
# requirement: P32-T06
# input: a seeded risk with score 12 and no acceptance record
# expected: an entry marked awaiting acceptance
# risk: an unaccepted risk is released unseen
# capability: none


@pytest.mark.fast
def test_t_rel_0044_unaccepted_risk(monkeypatch: pytest.MonkeyPatch) -> None:
    """A seeded unaccepted risk appears with its status."""
    seeded = [{"id": "RSK-X-01", "title": "seeded", "score": 12, "accepted": False}]
    monkeypatch.setattr(record, "risks_above_threshold", lambda root: seeded)
    entry = next(e for e in record.packet_entries(ROOT) if e["id"] == "RSK-X-01")
    assert "awaiting acceptance" in entry["kind"]


# ---------------------------------------------------------------------------
# T-REL-0045 — Every unreviewed DEC capability is in the packet
# ---------------------------------------------------------------------------
# id: T-REL-0045
# title: Every unreviewed DEC capability is in the packet
# purpose: DEC capabilities with UNREVIEWED or CHANGED_SINCE_REVIEW scenarios are listed
# level: fast
# requirement: P32-T06
# input: the scenario review status of every DEC capability
# expected: one entry per such capability with the safe default on the review claim
# risk: an unreviewed capability is presented as reviewed
# capability: none


@pytest.mark.fast
def test_t_rel_0045_unreviewed_dec_listed() -> None:
    """Unreviewed DEC capabilities have entries."""
    pending = {c for c, s in scenario_statuses(ROOT).items() if s != "REVIEWED"}
    entries = {e["id"]: e for e in record.packet_entries(ROOT)}
    for capability in pending - {
        c for c, s in scenario_statuses(ROOT).items() if s == "NO_SCENARIOS"
    }:
        assert "independently reviewed" in entries[capability]["default"]


# ---------------------------------------------------------------------------
# T-REL-0046 — Every entry has a consequence and a safe default
# ---------------------------------------------------------------------------
# id: T-REL-0046
# title: Every entry has a consequence and a safe default
# purpose: the owner sees what happens and what applies by default
# level: fast
# requirement: P32-T06
# input: packet_entries
# expected: non-empty consequence, default and record link for every entry
# risk: an owner item without a stated default
# capability: none


@pytest.mark.fast
def test_t_rel_0046_consequence_and_default() -> None:
    """Every entry carries consequence, default and link."""
    for entry in record.packet_entries(ROOT):
        assert entry["consequence"].strip() and entry["default"].strip() and entry["link"]


# ---------------------------------------------------------------------------
# T-REL-0047 — No entry recommends shipping or claims compliance
# ---------------------------------------------------------------------------
# id: T-REL-0047
# title: No entry recommends shipping or claims compliance
# purpose: the packet states facts and defaults only
# level: fast
# requirement: P32-T06
# input: the packet text and a seeded entry with a recommendation
# expected: the real packet is clean; the seeded wording is reported
# risk: the packet pushes the owner towards a release
# capability: none


@pytest.mark.fast
def test_t_rel_0047_no_recommendation(monkeypatch: pytest.MonkeyPatch) -> None:
    """Recommendation or compliance wording is rejected."""
    lowered = _text("owner-decisions.md").lower()
    assert not any(word in lowered for word in ("recommend", "compliant", "certified"))
    original = record.packet_entries

    def seeded(root: Path) -> list[dict[str, str]]:
        entries = original(root)
        entries[0] = {**entries[0], "consequence": "We recommend to ship."}
        return entries

    monkeypatch.setattr(record, "packet_entries", seeded)
    assert any("forbidden wording 'recommend'" in e for e in record.check(ROOT))


# ---------------------------------------------------------------------------
# T-REL-0048 — The owner-only authorizations are listed
# ---------------------------------------------------------------------------
# id: T-REL-0048
# title: The owner-only authorizations are listed
# purpose: release tag and deployment appear with the tag parameter of the run
# level: fast
# requirement: P32-T06
# input: the packet entries and docs/decisions/run-parameters.md
# expected: TAG names the recorded tag parameter; DEPLOY defaults to nothing deployed
# risk: the agent tags or deploys without the owner
# capability: none


@pytest.mark.fast
def test_t_rel_0048_owner_authorizations() -> None:
    """TAG and DEPLOY entries reflect the run parameters."""
    entries = {e["id"]: e for e in record.packet_entries(ROOT)}
    params = (ROOT / "docs/decisions/run-parameters.md").read_text(encoding="utf-8")
    tag = "authorized" if "\ntag: authorized" in f"\n{params}" else "not authorized"
    assert f"tag {tag}" in entries["TAG"]["subject"]
    assert entries["DEPLOY"]["default"] == "Nothing is deployed."
    assert {"TAG", "DEPLOY"} <= _packet_ids()
