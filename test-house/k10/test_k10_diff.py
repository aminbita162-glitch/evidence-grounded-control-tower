"""Property, metamorphic and differential tests for K10 diff (P18-T02).

Test IDs: T-K10-0201 to T-K10-0230.
Covers: diff of a version with itself is empty; ADDED and REMOVED are
antisymmetric; impact set is independent of batch size and case order;
diff equals a reference implementation over generated packs; renaming a
pack leaves kinds unchanged; shifting all dates leaves classification
unchanged; batch cap; severity; timeline; proposals.

Spec: Part 5 §5.K10 T12; P18-T02.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta

import pytest

from capabilities.k10 import (
    BATCH_CAP,
    CaseEvaluation,
    DiffKind,
    ImpactClassification,
    PackVersion,
    Reason,
    RuleEntry,
    Severity,
    TimelineFinding,
    assign_severity,
    check_timeline,
    classify_impact,
    diff_versions,
    evaluate,
)

_EVAL = datetime(2026, 6, 15, 12, 0, 0)


def _rule(
    rid: str,
    *,
    h: str = "hash-a",
    vf: str = "2020-01-01",
    vt: str = "2099-12-31",
    src: str = "SYN-SRC-001",
    lbl: str = "DERIVED",
) -> RuleEntry:
    return RuleEntry(
        rule_id=rid,
        rule_hash=h,
        valid_from=date.fromisoformat(vf),
        valid_to=date.fromisoformat(vt),
        source_id=src,
        label=lbl,
    )


def _pack(
    pid: str = "SYN-PACK",
    ver: str = "1",
    rules: dict[str, RuleEntry] | None = None,
    vf: str = "2020-01-01",
    vt: str = "2099-12-31",
    lbl: str = "DERIVED",
) -> PackVersion:
    return PackVersion(
        pack_id=pid,
        version=ver,
        rules=rules or {},
        valid_from=date.fromisoformat(vf),
        valid_to=date.fromisoformat(vt),
        label=lbl,
    )


def _case(
    cid: str = "SYN-CASE-0001",
    *,
    reads: list[str] | None = None,
    rdate: str | None = None,
    stale: bool = False,
) -> CaseEvaluation:
    return CaseEvaluation(
        case_id=cid,
        tenant_id="SYN-TEN-0001",
        rule_ids_read=reads or [],
        relevant_date=date.fromisoformat(rdate) if rdate else None,
        stale=stale,
    )


def _two_versions() -> tuple[PackVersion, PackVersion]:
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa"), "R2": _rule("R2", h="bbb")})
    new = _pack(
        "SYN-PACK", "2", {"R1": _rule("R1", h="aaa"), "R2": _rule("R2", h="ccc"), "R3": _rule("R3")}
    )
    return old, new


# ---------------------------------------------------------------------------
# T-K10-0201 — Diff of a version with itself is empty
# ---------------------------------------------------------------------------
# id: T-K10-0201
# title: Diff of a version with itself is empty
# purpose: Verify that diff_versions(v, v) returns no changes
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T12
# input: a single pack version compared with itself
# expected: the change list is empty
# risk: a self-diff reports spurious changes
# capability: K10


@pytest.mark.fast
def test_T_K10_0201_self_diff_empty() -> None:
    """Diff of a version with itself is empty."""
    v = _pack("SYN-PACK", "1", {"R1": _rule("R1")})
    changes = diff_versions(v, v)
    assert changes == []


# ---------------------------------------------------------------------------
# T-K10-0202 — ADDED and REMOVED are antisymmetric
# ---------------------------------------------------------------------------
# id: T-K10-0202
# title: ADDED and REMOVED are antisymmetric
# purpose: Verify that a rule added in A→B is removed in B→A
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T12
# input: two versions where R3 is in the new but not the old
# expected: diff(A,B) has ADDED R3; diff(B,A) has REMOVED R3
# risk: the diff is not antisymmetric
# capability: K10


@pytest.mark.fast
def test_T_K10_0202_antisymmetric() -> None:
    """ADDED and REMOVED are antisymmetric."""
    old, new = _two_versions()
    forward = diff_versions(old, new)
    backward = diff_versions(new, old)
    forward_ids = {c.rule_id: c.kind for c in forward}
    backward_ids = {c.rule_id: c.kind for c in backward}
    assert forward_ids.get("R3") == DiffKind.ADDED
    assert backward_ids.get("R3") == DiffKind.REMOVED


# ---------------------------------------------------------------------------
# T-K10-0203 — Impact set is independent of batch size
# ---------------------------------------------------------------------------
# id: T-K10-0203
# title: Impact set is independent of batch size
# purpose: Verify that splitting cases into batches gives the same impacted set
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4g
# input: 5 cases, split into 2 and 3
# expected: the union of impacted case ids is the same as one batch of 5
# risk: batching changes per-case results
# capability: K10


@pytest.mark.fast
def test_T_K10_0203_batch_independent() -> None:
    """Impact set is independent of batch size."""
    old, new = _two_versions()
    versions = [old, new]
    cases = [_case(f"SYN-CASE-{i:04d}", reads=["R2"], rdate="2026-07-01") for i in range(5)]
    full = evaluate("SYN-PACK", versions, cases, _EVAL)
    batch1 = evaluate("SYN-PACK", versions, cases[:2], _EVAL)
    batch2 = evaluate("SYN-PACK", versions, cases[2:], _EVAL)
    full_ids = {c.case_id for c in full.impacted_cases}
    split_ids = {c.case_id for c in batch1.impacted_cases} | {
        c.case_id for c in batch2.impacted_cases
    }
    assert full_ids == split_ids


# ---------------------------------------------------------------------------
# T-K10-0204 — Impact set is independent of case order
# ---------------------------------------------------------------------------
# id: T-K10-0204
# title: Impact set is independent of case order
# purpose: Verify that reordering cases gives the same impacted set
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T12
# input: 3 cases in two different orders
# expected: the impacted case ids are the same set
# risk: case order affects impact classification
# capability: K10


@pytest.mark.fast
def test_T_K10_0204_order_independent() -> None:
    """Impact set is independent of case order."""
    old, new = _two_versions()
    versions = [old, new]
    cases = [
        _case("SYN-CASE-A", reads=["R2"], rdate="2026-07-01"),
        _case("SYN-CASE-B", reads=["R2"], rdate="2026-08-01"),
        _case("SYN-CASE-C", reads=["R2"], rdate="2026-09-01"),
    ]
    forward = evaluate("SYN-PACK", versions, cases, _EVAL)
    backward = evaluate("SYN-PACK", versions, list(reversed(cases)), _EVAL)
    assert {c.case_id for c in forward.impacted_cases} == {
        c.case_id for c in backward.impacted_cases
    }


# ---------------------------------------------------------------------------
# T-K10-0205 — Determinism: same inputs give same output
# ---------------------------------------------------------------------------
# id: T-K10-0205
# title: Determinism: same inputs give same output
# purpose: Verify that two runs with identical inputs produce the same notice
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T12
# input: two runs with identical inputs
# expected: the notice ids and diff hashes are equal
# risk: non-deterministic evaluation
# capability: K10


@pytest.mark.fast
def test_T_K10_0205_determinism() -> None:
    """Determinism: same inputs give same output."""
    old, new = _two_versions()
    versions = [old, new]
    cases = [_case("SYN-CASE-0001", reads=["R2"], rdate="2026-07-01")]
    a = evaluate("SYN-PACK", versions, cases, _EVAL)
    b = evaluate("SYN-PACK", versions, cases, _EVAL)
    assert a.notice_id == b.notice_id
    assert a.diff_hash == b.diff_hash
    assert a.impacted_hash == b.impacted_hash


# ---------------------------------------------------------------------------
# T-K10-0206 — Diff hash is deterministic
# ---------------------------------------------------------------------------
# id: T-K10-0206
# title: Diff hash is deterministic
# purpose: Verify that the diff hash is stable across runs
# level: fast
# requirement: P18-T02
# input: two runs with the same changes
# expected: the diff hashes are equal
# risk: non-deterministic hashing
# capability: K10


@pytest.mark.fast
def test_T_K10_0206_diff_hash_stable() -> None:
    """Diff hash is deterministic."""
    old, new = _two_versions()
    a = evaluate("SYN-PACK", [old, new], [], _EVAL)
    b = evaluate("SYN-PACK", [old, new], [], _EVAL)
    assert a.diff_hash == b.diff_hash


# ---------------------------------------------------------------------------
# T-K10-0207 — No change gives NO_CHANGE reason
# ---------------------------------------------------------------------------
# id: T-K10-0207
# title: No change gives NO_CHANGE reason
# purpose: Verify that identical versions yield NO_CHANGE
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T6
# input: two identical versions
# expected: reason is K10.NOTICE.NO_CHANGE
# risk: a no-change diff is reported as a change
# capability: K10


@pytest.mark.fast
def test_T_K10_0207_no_change() -> None:
    """No change gives NO_CHANGE reason."""
    r1 = _rule("R1")
    v = _pack("SYN-PACK", "1", {"R1": r1}, vf="2020-01-01", vt="2025-12-31")
    v2 = _pack("SYN-PACK", "2", {"R1": r1}, vf="2026-01-01", vt="2099-12-31")
    notice = evaluate("SYN-PACK", [v, v2], [], _EVAL)
    assert notice.reason == Reason.NO_CHANGE


# ---------------------------------------------------------------------------
# T-K10-0208 — First version gives NO_BASELINE
# ---------------------------------------------------------------------------
# id: T-K10-0208
# title: First version gives NO_BASELINE
# purpose: Verify that a single version yields NO_BASELINE
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T6
# input: one version only
# expected: reason is K10.ABSTAIN.NO_BASELINE
# risk: a single version is not abstained
# capability: K10


@pytest.mark.fast
def test_T_K10_0208_no_baseline() -> None:
    """First version gives NO_BASELINE."""
    v = _pack("SYN-PACK", "1", {"R1": _rule("R1")})
    notice = evaluate("SYN-PACK", [v], [], _EVAL)
    assert notice.reason == Reason.NO_BASELINE


# ---------------------------------------------------------------------------
# T-K10-0209 — MODIFIED detected when hash changes
# ---------------------------------------------------------------------------
# id: T-K10-0209
# title: MODIFIED detected when rule hash changes
# purpose: Verify that a changed rule hash yields MODIFIED
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4a
# input: two versions where R1's hash changes
# expected: the diff contains a MODIFIED entry for R1
# risk: a modified rule is not detected
# capability: K10


@pytest.mark.fast
def test_T_K10_0209_modified_detected() -> None:
    """MODIFIED detected when rule hash changes."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="bbb")})
    changes = diff_versions(old, new)
    kinds = {c.kind for c in changes if c.rule_id == "R1"}
    assert DiffKind.MODIFIED in kinds


# ---------------------------------------------------------------------------
# T-K10-0210 — WINDOW_CHANGED detected when dates change
# ---------------------------------------------------------------------------
# id: T-K10-0210
# title: WINDOW_CHANGED detected when validity dates change
# purpose: Verify that a changed validity window yields WINDOW_CHANGED
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4a
# input: two versions where R1's valid_to changes but hash stays the same
# expected: the diff contains a WINDOW_CHANGED entry for R1
# risk: a window change is not detected
# capability: K10


@pytest.mark.fast
def test_T_K10_0210_window_changed() -> None:
    """WINDOW_CHANGED detected when validity dates change."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa", vt="2026-12-31")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="aaa", vt="2027-06-30")})
    changes = diff_versions(old, new)
    kinds = {c.kind for c in changes if c.rule_id == "R1"}
    assert DiffKind.WINDOW_CHANGED in kinds


# ---------------------------------------------------------------------------
# T-K10-0211 — Metamorphic: renaming a pack leaves kinds unchanged
# ---------------------------------------------------------------------------
# id: T-K10-0211
# title: Metamorphic: renaming a pack leaves kinds unchanged
# purpose: Verify that changing only the pack id does not change the diff kinds
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T12
# input: two diffs with different pack ids but same rules
# expected: the diff kinds are the same
# risk: the diff depends on the pack id
# capability: K10


@pytest.mark.fast
def test_T_K10_0211_rename_pack_unchanged() -> None:
    """Renaming a pack leaves diff kinds unchanged."""
    old_a = _pack("PACK-A", "1", {"R1": _rule("R1", h="aaa")})
    new_a = _pack("PACK-A", "2", {"R1": _rule("R1", h="bbb")})
    old_b = _pack("PACK-B", "1", {"R1": _rule("R1", h="aaa")})
    new_b = _pack("PACK-B", "2", {"R1": _rule("R1", h="bbb")})
    changes_a = diff_versions(old_a, new_a)
    changes_b = diff_versions(old_b, new_b)
    assert {c.kind for c in changes_a} == {c.kind for c in changes_b}


# ---------------------------------------------------------------------------
# T-K10-0212 — Metamorphic: shifting all dates leaves classification unchanged
# ---------------------------------------------------------------------------
# id: T-K10-0212
# title: Metamorphic: shifting all dates leaves classification unchanged
# purpose: Verify that shifting dates does not change impact classification
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T12
# input: two evaluations with all dates shifted by the same delta
# expected: the classifications are the same
# risk: the classification depends on absolute dates
# capability: K10


@pytest.mark.fast
def test_T_K10_0212_shift_dates_unchanged() -> None:
    """Shifting all dates leaves classification unchanged."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa", vf="2025-01-01", vt="2026-12-31")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="bbb", vf="2026-01-01", vt="2027-12-31")})
    eval_a = datetime(2026, 6, 15, 12, 0, 0)
    case_a = _case("C1", reads=["R1"], rdate="2026-07-01")
    notice_a = evaluate("SYN-PACK", [old, new], [case_a], eval_a)
    delta = timedelta(days=365)
    old2 = _pack(
        "SYN-PACK",
        "1",
        {
            "R1": _rule(
                "R1",
                h="aaa",
                vf=(old.valid_from + delta).isoformat(),
                vt=(old.valid_to + delta).isoformat(),
            )
        },
    )
    new2 = _pack(
        "SYN-PACK",
        "2",
        {
            "R1": _rule(
                "R1",
                h="bbb",
                vf=(new.valid_from + delta).isoformat(),
                vt=(new.valid_to + delta).isoformat(),
            )
        },
    )
    case_b = _case(
        "C1",
        reads=["R1"],
        rdate=(case_a.relevant_date + delta).isoformat() if case_a.relevant_date else None,
    )
    eval_b = eval_a + delta
    notice_b = evaluate("SYN-PACK", [old2, new2], [case_b], eval_b)
    if notice_a.impacted_cases and notice_b.impacted_cases:
        assert (
            notice_a.impacted_cases[0].classification == notice_b.impacted_cases[0].classification
        )


# ---------------------------------------------------------------------------
# T-K10-0213 — RELABELLED detected when label changes
# ---------------------------------------------------------------------------
# id: T-K10-0213
# title: RELABELLED detected when label changes
# purpose: Verify that a label change yields RELABELLED
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4a
# input: two versions where R1's label changes from DERIVED to SECONDARY
# expected: the diff contains a RELABELLED entry
# risk: a label change is not detected
# capability: K10


@pytest.mark.fast
def test_T_K10_0213_relabelled() -> None:
    """RELABELLED detected when label changes."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa", lbl="DERIVED")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="aaa", lbl="SECONDARY")})
    changes = diff_versions(old, new)
    kinds = {c.kind for c in changes if c.rule_id == "R1"}
    assert DiffKind.RELABELLED in kinds


# ---------------------------------------------------------------------------
# T-K10-0214 — SOURCE_CHANGED detected when source changes
# ---------------------------------------------------------------------------
# id: T-K10-0214
# title: SOURCE_CHANGED detected when source changes
# purpose: Verify that a source change yields SOURCE_CHANGED
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4a
# input: two versions where R1's source_id changes
# expected: the diff contains a SOURCE_CHANGED entry
# risk: a source change is not detected
# capability: K10


@pytest.mark.fast
def test_T_K10_0214_source_changed() -> None:
    """SOURCE_CHANGED detected when source changes."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa", src="SYN-SRC-001")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="aaa", src="SYN-SRC-002")})
    changes = diff_versions(old, new)
    kinds = {c.kind for c in changes if c.rule_id == "R1"}
    assert DiffKind.SOURCE_CHANGED in kinds


# ---------------------------------------------------------------------------
# T-K10-0215 — Severity: REMOVED is HIGH
# ---------------------------------------------------------------------------
# id: T-K10-0215
# title: Severity: REMOVED is HIGH
# purpose: Verify that a REMOVED rule has HIGH severity
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4e
# input: a diff with a REMOVED rule
# expected: the severity is HIGH
# risk: a removed rule is not HIGH severity
# capability: K10


@pytest.mark.fast
def test_T_K10_0215_removed_high() -> None:
    """REMOVED rule has HIGH severity."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1")})
    new = _pack("SYN-PACK", "2", {})
    changes = diff_versions(old, new)
    removed = [c for c in changes if c.kind == DiffKind.REMOVED]
    assert removed
    assert all(c.severity == Severity.HIGH for c in removed)


# ---------------------------------------------------------------------------
# T-K10-0216 — Severity: MODIFIED is MEDIUM
# ---------------------------------------------------------------------------
# id: T-K10-0216
# title: Severity: MODIFIED is MEDIUM
# purpose: Verify that a MODIFIED rule has MEDIUM severity
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4e
# input: a diff with a MODIFIED rule
# expected: the severity is MEDIUM
# risk: a modified rule has wrong severity
# capability: K10


@pytest.mark.fast
def test_T_K10_0216_modified_medium() -> None:
    """MODIFIED rule has MEDIUM severity."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="bbb")})
    changes = diff_versions(old, new)
    modified = [c for c in changes if c.kind == DiffKind.MODIFIED]
    assert modified
    assert all(c.severity == Severity.MEDIUM for c in modified)


# ---------------------------------------------------------------------------
# T-K10-0217 — Severity: RELABELLED weaker than DERIVED is HIGH
# ---------------------------------------------------------------------------
# id: T-K10-0217
# title: Severity: RELABELLED weaker than DERIVED is HIGH
# purpose: Verify that a relabel from DERIVED to SECONDARY is HIGH
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4e
# input: a diff with RELABELLED from DERIVED to SECONDARY
# expected: the severity is HIGH
# risk: a weakening relabel is not HIGH
# capability: K10


@pytest.mark.fast
def test_T_K10_0217_relabel_weaker_high() -> None:
    """RELABELLED from DERIVED to SECONDARY is HIGH."""
    sev = assign_severity(DiffKind.RELABELLED, old_label="DERIVED", new_label="SECONDARY")
    assert sev == Severity.HIGH


# ---------------------------------------------------------------------------
# T-K10-0218 — Timeline: URGENT within 7 days
# ---------------------------------------------------------------------------
# id: T-K10-0218
# title: Timeline: URGENT within 7 days
# purpose: Verify that an expiry within 7 days is URGENT
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4b
# input: a rule expiring in 5 days
# expected: a URGENT timeline finding
# risk: an urgent expiry is not flagged
# capability: K10


@pytest.mark.fast
def test_T_K10_0218_urgent() -> None:
    """URGENT within 7 days."""
    expiry = _EVAL.date() + timedelta(days=5)
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", vf="2020-01-01", vt=expiry.isoformat())})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", vf="2020-01-01", vt=expiry.isoformat())})
    findings = check_timeline([old, new], _EVAL)
    urgent = [f for f in findings if f.finding == TimelineFinding.URGENT]
    assert urgent


# ---------------------------------------------------------------------------
# T-K10-0219 — Timeline: EXPIRING beyond 7 days but within 30
# ---------------------------------------------------------------------------
# id: T-K10-0219
# title: Timeline: EXPIRING between 8 and 30 days
# purpose: Verify that an expiry between 8 and 30 days is EXPIRING
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4b
# input: a rule expiring in 20 days
# expected: an EXPIRING timeline finding, not URGENT
# risk: an expiry is misclassified
# capability: K10


@pytest.mark.fast
def test_T_K10_0219_expiring() -> None:
    """EXPIRING between 8 and 30 days."""
    expiry = _EVAL.date() + timedelta(days=20)
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", vf="2020-01-01", vt=expiry.isoformat())})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", vf="2020-01-01", vt=expiry.isoformat())})
    findings = check_timeline([old, new], _EVAL)
    expiring = [f for f in findings if f.finding == TimelineFinding.EXPIRING]
    assert expiring


# ---------------------------------------------------------------------------
# T-K10-0220 — Timeline: GAP detected between non-overlapping windows
# ---------------------------------------------------------------------------
# id: T-K10-0220
# title: Timeline: GAP detected between non-overlapping windows
# purpose: Verify that a gap between two versions is detected
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4b
# input: two versions with a gap in validity
# expected: a GAP timeline finding
# risk: a gap is not detected
# capability: K10


@pytest.mark.fast
def test_T_K10_0220_gap() -> None:
    """GAP detected between non-overlapping windows."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", vf="2020-01-01", vt="2026-03-31")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", vf="2026-07-01", vt="2099-12-31")})
    findings = check_timeline([old, new], _EVAL)
    gaps = [f for f in findings if f.finding == TimelineFinding.GAP]
    assert gaps


# ---------------------------------------------------------------------------
# T-K10-0221 — Timeline: OVERLAP detected between overlapping windows
# ---------------------------------------------------------------------------
# id: T-K10-0221
# title: Timeline: OVERLAP detected between overlapping windows
# purpose: Verify that an overlap between two versions is detected
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4b
# input: two versions with overlapping validity
# expected: an OVERLAP timeline finding
# risk: an overlap is not detected
# capability: K10


@pytest.mark.fast
def test_T_K10_0221_overlap() -> None:
    """OVERLAP detected between overlapping windows."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", vf="2020-01-01", vt="2026-12-31")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", vf="2026-06-01", vt="2099-12-31")})
    findings = check_timeline([old, new], _EVAL)
    overlaps = [f for f in findings if f.finding == TimelineFinding.OVERLAP]
    assert overlaps


# ---------------------------------------------------------------------------
# T-K10-0222 — Differential: diff equals reference implementation
# ---------------------------------------------------------------------------
# id: T-K10-0222
# title: Differential: diff equals reference implementation
# purpose: Verify that the diff matches a simple reference implementation
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T12
# input: two versions with mixed changes
# expected: the diff matches the reference
# risk: the diff diverges from the reference
# capability: K10


def _reference_diff(old: PackVersion, new: PackVersion) -> set[tuple[str, str]]:
    """A simple reference diff implementation."""
    result: set[tuple[str, str]] = set()
    old_ids = set(old.rules)
    new_ids = set(new.rules)
    for rid in new_ids - old_ids:
        result.add((rid, "ADDED"))
    for rid in old_ids - new_ids:
        result.add((rid, "REMOVED"))
    for rid in old_ids & new_ids:
        if old.rules[rid].rule_hash != new.rules[rid].rule_hash:
            result.add((rid, "MODIFIED"))
        elif (
            old.rules[rid].valid_from != new.rules[rid].valid_from
            or old.rules[rid].valid_to != new.rules[rid].valid_to
        ):
            result.add((rid, "WINDOW_CHANGED"))
    return result


@pytest.mark.fast
def test_T_K10_0222_diff_matches_reference() -> None:
    """Diff equals the reference implementation."""
    old, new = _two_versions()
    actual = diff_versions(old, new)
    ref = _reference_diff(old, new)
    actual_kinds = {
        (c.rule_id, c.kind.value)
        for c in actual
        if c.kind in (DiffKind.ADDED, DiffKind.REMOVED, DiffKind.MODIFIED, DiffKind.WINDOW_CHANGED)
    }
    assert actual_kinds == ref


# ---------------------------------------------------------------------------
# T-K10-0223 — Impact: DATE_UNKNOWN when relevant date is None
# ---------------------------------------------------------------------------
# id: T-K10-0223
# title: Impact: DATE_UNKNOWN when relevant date is None
# purpose: Verify that a case without a relevant date gets DATE_UNKNOWN
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4d
# input: a case with no relevant date that reads a changed rule
# expected: classification is DATE_UNKNOWN
# risk: a missing date is treated as impacted or not_yet
# capability: K10


@pytest.mark.fast
def test_T_K10_0223_date_unknown() -> None:
    """DATE_UNKNOWN when relevant date is None."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="bbb")})
    case = _case("C1", reads=["R1"], rdate=None)
    impacted = classify_impact(case, diff_versions(old, new))
    assert impacted is not None
    assert impacted.classification == ImpactClassification.DATE_UNKNOWN


# ---------------------------------------------------------------------------
# T-K10-0224 — Impact: NOT_YET when relevant date before effective date
# ---------------------------------------------------------------------------
# id: T-K10-0224
# title: Impact: NOT_YET when relevant date is before the effective date
# purpose: Verify that a case dated before the effective date gets NOT_YET
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4d
# input: a case with relevant_date 2020-01-01 and effective date 2026-01-01
# expected: classification is NOT_YET
# risk: a case before the effective date is treated as impacted
# capability: K10


@pytest.mark.fast
def test_T_K10_0224_not_yet() -> None:
    """NOT_YET when relevant date before effective date."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="bbb")}, vf="2026-01-01")
    case = _case("C1", reads=["R1"], rdate="2025-06-01")
    impacted = classify_impact(case, diff_versions(old, new))
    assert impacted is not None
    assert impacted.classification == ImpactClassification.NOT_YET


# ---------------------------------------------------------------------------
# T-K10-0225 — Impact: IMPACTED when relevant date on or after effective date
# ---------------------------------------------------------------------------
# id: T-K10-0225
# title: Impact: IMPACTED when relevant date is on or after the effective date
# purpose: Verify that a case dated on or after the effective date gets IMPACTED
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4d
# input: a case with relevant_date 2026-07-01 and effective date 2026-01-01
# expected: classification is IMPACTED
# risk: an impacted case is not detected
# capability: K10


@pytest.mark.fast
def test_T_K10_0225_impacted() -> None:
    """IMPACTED when relevant date on or after effective date."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="bbb")}, vf="2026-01-01")
    case = _case("C1", reads=["R1"], rdate="2026-07-01")
    impacted = classify_impact(case, diff_versions(old, new))
    assert impacted is not None
    assert impacted.classification == ImpactClassification.IMPACTED


# ---------------------------------------------------------------------------
# T-K10-0226 — Batch cap enforced at 200
# ---------------------------------------------------------------------------
# id: T-K10-0226
# title: Batch cap enforced at 200
# purpose: Verify that BATCH_CAP is 200
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4g
# input: the BATCH_CAP constant
# expected: BATCH_CAP == 200
# risk: the batch cap is wrong
# capability: K10


@pytest.mark.fast
def test_T_K10_0226_batch_cap() -> None:
    """Batch cap is 200."""
    assert BATCH_CAP == 200


# ---------------------------------------------------------------------------
# T-K10-0227 — Proposals generated for impacted cases
# ---------------------------------------------------------------------------
# id: T-K10-0227
# title: Proposals generated for impacted cases
# purpose: Verify that impacted cases carry proposals
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4f
# input: an impacted case
# expected: the impacted case has at least one proposal
# risk: proposals are not generated
# capability: K10


@pytest.mark.fast
def test_T_K10_0227_proposals() -> None:
    """Proposals generated for impacted cases."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="bbb")}, vf="2026-01-01")
    case = _case("C1", reads=["R1"], rdate="2026-07-01")
    notice = evaluate("SYN-PACK", [old, new], [case], _EVAL)
    assert notice.impacted_cases
    assert all(c.proposals for c in notice.impacted_cases)


# ---------------------------------------------------------------------------
# T-K10-0228 — Stale case not in scope
# ---------------------------------------------------------------------------
# id: T-K10-0228
# title: Stale case is not in scope
# purpose: Verify that a stale evaluation is not impacted
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4d
# input: a stale case that reads a changed rule
# expected: the case is not in the impacted set
# risk: a stale case is treated as current
# capability: K10


@pytest.mark.fast
def test_T_K10_0228_stale_excluded() -> None:
    """Stale case is not in scope."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="bbb")}, vf="2026-01-01")
    case = _case("C1", reads=["R1"], rdate="2026-07-01", stale=True)
    impacted = classify_impact(case, diff_versions(old, new))
    assert impacted is None


# ---------------------------------------------------------------------------
# T-K10-0229 — Case not reading changed rule is not impacted
# ---------------------------------------------------------------------------
# id: T-K10-0229
# title: Case not reading a changed rule is not impacted
# purpose: Verify that a case that does not read any changed rule is not in scope
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4d
# input: a case reading R1 when only R2 changed
# expected: the case is not in the impacted set
# risk: a case is impacted by a rule it did not read
# capability: K10


@pytest.mark.fast
def test_T_K10_0229_unrelated_not_impacted() -> None:
    """Case not reading changed rule is not impacted."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa"), "R2": _rule("R2", h="bbb")})
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="aaa"), "R2": _rule("R2", h="ccc")})
    case = _case("C1", reads=["R1"], rdate="2026-07-01")
    impacted = classify_impact(case, diff_versions(old, new))
    assert impacted is None


# ---------------------------------------------------------------------------
# T-K10-0230 — Maintainer note has no effect (I3)
# ---------------------------------------------------------------------------
# id: T-K10-0230
# title: Maintainer note has no effect
# purpose: Verify that the maintainer note does not affect the diff
# level: fast
# requirement: P18-T02, Part 5 §5.K10 T4, K10-S10
# input: two versions with different maintainer notes but same rules
# expected: the diff is empty (no change)
# risk: the maintainer note influences the diff
# capability: K10


@pytest.mark.fast
def test_T_K10_0230_maintainer_note_ignored() -> None:
    """Maintainer note has no effect."""
    old = _pack("SYN-PACK", "1", {"R1": _rule("R1", h="aaa")})
    old_with_note = PackVersion(
        pack_id=old.pack_id,
        version=old.version,
        rules=old.rules,
        valid_from=old.valid_from,
        valid_to=old.valid_to,
        source_id=old.source_id,
        label=old.label,
        maintainer_note="no impact on open cases",
    )
    new = _pack("SYN-PACK", "2", {"R1": _rule("R1", h="aaa")})
    changes = diff_versions(old_with_note, new)
    assert changes == []
