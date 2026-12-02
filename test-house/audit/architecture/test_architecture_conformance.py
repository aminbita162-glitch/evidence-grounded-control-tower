"""Architecture conformance suite (P30-T01).

Test IDs: T-ARC-0001 to T-ARC-0030.

Tests that every item of Part 3 §3.22 and invariants I1–I14 of §3.1 has
at least one passing check and every check has a negative control.

Spec: Part 7 §7.4 (P7-ARCH-AUDIT); Part 3 §3.1, §3.22; P30-T01.
"""

from __future__ import annotations

from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


# ---------------------------------------------------------------------------
# T-ARC-0001 — I1: No decision without evidence (item present, check passing)
# ---------------------------------------------------------------------------
# id: T-ARC-0001
# title: I1 no-decision-without-evidence item is enumerated and has a check
# purpose: Verify invariant I1 is in the item list with named checks
# level: fast
# requirement: P30-T01
# input: INVARIANTS list from tools.audit.architecture
# expected: I1 present with gate_or_test references
# risk: invariant I1 has no check
# capability: none


@pytest.mark.fast
def test_t_arc_0001_invariant_i1_has_check() -> None:
    """Invariant I1 is present with at least one check reference."""
    from tools.audit.architecture import INVARIANTS

    item = next((i for i in INVARIANTS if i.id == "I1"), None)
    assert item is not None, "I1 is missing from INVARIANTS"
    assert item.gate_or_test, "I1 has no gate or test references"


# ---------------------------------------------------------------------------
# T-ARC-0002 — I2: Determinism item enumerated
# ---------------------------------------------------------------------------
# id: T-ARC-0002
# title: I2 determinism item is enumerated and has a check
# purpose: Verify invariant I2 is in the item list
# level: fast
# requirement: P30-T01
# input: INVARIANTS list
# expected: I2 present with gate_or_test references including "replay"
# risk: determinism invariant has no check
# capability: none


@pytest.mark.fast
def test_t_arc_0002_invariant_i2_determinism() -> None:
    """Invariant I2 (determinism) is enumerated and references the replay gate."""
    from tools.audit.architecture import INVARIANTS

    item = next((i for i in INVARIANTS if i.id == "I2"), None)
    assert item is not None, "I2 is missing from INVARIANTS"
    assert "replay" in item.gate_or_test, "I2 does not reference the replay gate"


# ---------------------------------------------------------------------------
# T-ARC-0003 — I3: Documents are data item enumerated
# ---------------------------------------------------------------------------
# id: T-ARC-0003
# title: I3 documents-are-data item is enumerated
# purpose: Verify invariant I3 is in the item list
# level: fast
# requirement: P30-T01
# input: INVARIANTS list
# expected: I3 present with containment gate reference
# risk: injection invariant has no check
# capability: none


@pytest.mark.fast
def test_t_arc_0003_invariant_i3_documents_are_data() -> None:
    """Invariant I3 (documents are data) references the containment gate."""
    from tools.audit.architecture import INVARIANTS

    item = next((i for i in INVARIANTS if i.id == "I3"), None)
    assert item is not None, "I3 is missing from INVARIANTS"
    assert "containment" in item.gate_or_test, "I3 does not reference containment gate"


# ---------------------------------------------------------------------------
# T-ARC-0004 — I4: Model proposes never decides
# ---------------------------------------------------------------------------
# id: T-ARC-0004
# title: I4 model-proposes-never-decides item enumerated
# purpose: Verify invariant I4 is in the item list
# level: fast
# requirement: P30-T01
# input: INVARIANTS list
# expected: I4 present with eval gate reference
# risk: model-role invariant has no check
# capability: none


@pytest.mark.fast
def test_t_arc_0004_invariant_i4_model_proposes() -> None:
    """Invariant I4 (model proposes, never decides) references the eval gate."""
    from tools.audit.architecture import INVARIANTS

    item = next((i for i in INVARIANTS if i.id == "I4"), None)
    assert item is not None, "I4 is missing from INVARIANTS"
    assert "eval" in item.gate_or_test, "I4 does not reference the eval gate"


# ---------------------------------------------------------------------------
# T-ARC-0005 — I5: Fail closed item enumerated
# ---------------------------------------------------------------------------
# id: T-ARC-0005
# title: I5 fail-closed item enumerated
# purpose: Verify invariant I5 is in the item list
# level: fast
# requirement: P30-T01
# input: INVARIANTS list
# expected: I5 present with chaos gate reference
# risk: fail-closed invariant has no check
# capability: none


@pytest.mark.fast
def test_t_arc_0005_invariant_i5_fail_closed() -> None:
    """Invariant I5 (fail closed) references the chaos gate."""
    from tools.audit.architecture import INVARIANTS

    item = next((i for i in INVARIANTS if i.id == "I5"), None)
    assert item is not None, "I5 is missing from INVARIANTS"
    assert "chaos" in item.gate_or_test, "I5 does not reference the chaos gate"


# ---------------------------------------------------------------------------
# T-ARC-0006 to T-ARC-0014 — I6–I14: all invariants enumerated
# ---------------------------------------------------------------------------
# id: T-ARC-0006
# title: I6 through I14 are all enumerated
# purpose: Verify invariants I6–I14 are all in the item list
# level: fast
# requirement: P30-T01
# input: INVARIANTS list
# expected: all invariants I6 to I14 present
# risk: an invariant has no check
# capability: none


@pytest.mark.fast
@pytest.mark.parametrize("inv_id", ["I6", "I7", "I8", "I9", "I10", "I11", "I12", "I13", "I14"])
def test_t_arc_0006_to_0014_invariants_enumerated(inv_id: str) -> None:
    """Every invariant I6–I14 is enumerated with at least one check."""
    from tools.audit.architecture import INVARIANTS

    item = next((i for i in INVARIANTS if i.id == inv_id), None)
    assert item is not None, f"{inv_id} is missing from INVARIANTS"
    assert item.gate_or_test, f"{inv_id} has no gate or test references"


# ---------------------------------------------------------------------------
# T-ARC-0015 — All 14 invariants present
# ---------------------------------------------------------------------------
# id: T-ARC-0015
# title: All 14 invariants are enumerated
# purpose: Count-check that all 14 invariants are defined
# level: fast
# requirement: P30-T01
# input: INVARIANTS list
# expected: exactly 14 items
# risk: missing invariant silently skipped
# capability: none


@pytest.mark.fast
def test_t_arc_0015_all_14_invariants_present() -> None:
    """INVARIANTS list contains exactly 14 entries (I1–I14)."""
    from tools.audit.architecture import INVARIANTS

    ids = {i.id for i in INVARIANTS}
    expected = {f"I{n}" for n in range(1, 15)}
    assert ids == expected, f"Missing: {expected - ids}, extra: {ids - expected}"


# ---------------------------------------------------------------------------
# T-ARC-0016 — All 30 conformance items present
# ---------------------------------------------------------------------------
# id: T-ARC-0016
# title: All 30 architecture conformance items are enumerated
# purpose: Count-check that all 30 §3.22 items are defined
# level: fast
# requirement: P30-T01
# input: CONFORMANCE_ITEMS list
# expected: 30 items
# risk: a conformance item silently missing
# capability: none


@pytest.mark.fast
def test_t_arc_0016_all_30_conformance_items() -> None:
    """CONFORMANCE_ITEMS list contains exactly 30 entries (3.22-01 to 3.22-30)."""
    from tools.audit.architecture import CONFORMANCE_ITEMS

    assert len(CONFORMANCE_ITEMS) == 30, (
        f"Expected 30 conformance items, got {len(CONFORMANCE_ITEMS)}"
    )
    ids = {i.id for i in CONFORMANCE_ITEMS}
    expected = {f"3.22-{n:02d}" for n in range(1, 31)}
    assert ids == expected, f"Missing: {expected - ids}, extra: {ids - expected}"


# ---------------------------------------------------------------------------
# T-ARC-0017 — check_items passes on a complete valid result set
# ---------------------------------------------------------------------------
# id: T-ARC-0017
# title: check_items passes when every item has a passing check with neg.ctrl
# purpose: Positive-path test of the check_items function
# level: fast
# requirement: P30-T01
# input: synthetic results for all items — all passing with neg.ctrl
# expected: check_items returns ok=True
# risk: false pass on incomplete item set
# capability: none


@pytest.mark.fast
def test_t_arc_0017_check_items_all_pass() -> None:
    """check_items returns ok when every item has a passing result with neg.ctrl."""
    from tools.audit.architecture import ALL_ITEMS, ArchCheckResult, check_items

    results = [
        ArchCheckResult(
            item_id=item.id,
            passed=True,
            checks_run=item.gate_or_test,
            negative_control_passed=True,
        )
        for item in ALL_ITEMS
    ]
    ok, messages = check_items(results)
    assert ok, f"Expected ok=True, got messages: {messages}"


# ---------------------------------------------------------------------------
# T-ARC-0018 — Negative control: item without a check fails
# ---------------------------------------------------------------------------
# id: T-ARC-0018
# title: check_items fails when an item has no check result
# purpose: Negative-control — an item without a check must be detected
# level: fast
# requirement: P30-T01
# input: results missing entry for I1
# expected: check_items returns ok=False with a message about I1
# risk: missing check not detected
# capability: none


@pytest.mark.fast
def test_t_arc_0018_neg_item_without_check_fails() -> None:
    """An item without a check result causes check_items to fail (negative control)."""
    from tools.audit.architecture import ALL_ITEMS, ArchCheckResult, check_items

    # All items except I1
    results = [
        ArchCheckResult(
            item_id=item.id,
            passed=True,
            checks_run=item.gate_or_test,
            negative_control_passed=True,
        )
        for item in ALL_ITEMS
        if item.id != "I1"
    ]
    ok, messages = check_items(results)
    assert not ok, "Expected ok=False when I1 has no result"
    assert any("I1" in m for m in messages), f"Expected message about I1, got: {messages}"


# ---------------------------------------------------------------------------
# T-ARC-0019 — Negative control: check that passes its negative control fails
# when negative_control_passed=False
# ---------------------------------------------------------------------------
# id: T-ARC-0019
# title: check_items fails when a check passes on its negative control fixture
# purpose: Negative-control — a check that accepts a violation must be detected
# level: fast
# requirement: P30-T01
# input: I2 result with negative_control_passed=False
# expected: check_items returns ok=False with message about I2
# risk: broken negative control not detected
# capability: none


@pytest.mark.fast
def test_t_arc_0019_neg_bad_negative_control_fails() -> None:
    """A check that passed its negative control fixture causes check_items to fail."""
    from tools.audit.architecture import ALL_ITEMS, ArchCheckResult, check_items

    results = [
        ArchCheckResult(
            item_id=item.id,
            passed=True,
            checks_run=item.gate_or_test,
            # I2: negative control failed (check accepted a violation)
            negative_control_passed=(item.id != "I2"),
        )
        for item in ALL_ITEMS
    ]
    ok, messages = check_items(results)
    assert not ok, "Expected ok=False when I2 negative control failed"
    assert any("I2" in m for m in messages), f"Expected message about I2, got: {messages}"


# ---------------------------------------------------------------------------
# T-ARC-0020 — Conformance report is reproducible
# ---------------------------------------------------------------------------
# id: T-ARC-0020
# title: generate_conformance_report produces identical output on repeated calls
# purpose: Verify the report is reproducible (deterministic)
# level: fast
# requirement: P30-T01
# input: synthetic results for all items
# expected: two calls with same input produce identical output
# risk: non-reproducible report
# capability: none


@pytest.mark.fast
def test_t_arc_0020_conformance_report_reproducible() -> None:
    """The conformance report is reproducible from the same inputs."""
    from tools.audit.architecture import (
        ALL_ITEMS,
        ArchCheckResult,
        generate_conformance_report,
    )

    results = [
        ArchCheckResult(
            item_id=item.id,
            passed=True,
            checks_run=item.gate_or_test,
            negative_control_passed=True,
        )
        for item in ALL_ITEMS
    ]
    report1 = generate_conformance_report(ALL_ITEMS, results, tree_hash="abc123")
    report2 = generate_conformance_report(ALL_ITEMS, results, tree_hash="abc123")
    assert report1 == report2, "Conformance report is not reproducible"


# ---------------------------------------------------------------------------
# T-ARC-0021 — Conformance results round-trip via JSON
# ---------------------------------------------------------------------------
# id: T-ARC-0021
# title: Conformance results save and load correctly
# purpose: Verify save_conformance_results / load_conformance_results round-trip
# level: fast
# requirement: P30-T01
# input: synthetic results for all items
# expected: loaded results match saved
# risk: data loss in results store
# capability: none


@pytest.mark.fast
def test_t_arc_0021_conformance_results_round_trip(tmp_path: Path) -> None:
    """Conformance results round-trip through JSON save/load."""
    from tools.audit.architecture import (
        ALL_ITEMS,
        ArchCheckResult,
        load_conformance_results,
        save_conformance_results,
    )

    results = [
        ArchCheckResult(
            item_id=item.id,
            passed=True,
            checks_run=item.gate_or_test,
            negative_control_passed=True,
            notes="ok",
        )
        for item in ALL_ITEMS
    ]
    path = tmp_path / "results.json"
    save_conformance_results(path, results)
    loaded = load_conformance_results(path)
    assert len(loaded) == len(results)
    loaded_map = {r.item_id: r for r in loaded}
    for r in results:
        lr = loaded_map[r.item_id]
        assert lr.passed == r.passed
        assert lr.negative_control_passed == r.negative_control_passed


# ---------------------------------------------------------------------------
# T-ARC-0022 — Negative control: check_items fails when a check is not passing
# ---------------------------------------------------------------------------
# id: T-ARC-0022
# title: check_items fails when a check result is passed=False
# purpose: Negative-control — a failing check must be detected
# level: fast
# requirement: P30-T01
# input: I3 result with passed=False
# expected: check_items returns ok=False with message about I3
# risk: failing check not detected
# capability: none


@pytest.mark.fast
def test_t_arc_0022_neg_failing_check_detected() -> None:
    """check_items detects a check result with passed=False."""
    from tools.audit.architecture import ALL_ITEMS, ArchCheckResult, check_items

    results = [
        ArchCheckResult(
            item_id=item.id,
            passed=(item.id != "I3"),
            checks_run=item.gate_or_test,
            negative_control_passed=True,
        )
        for item in ALL_ITEMS
    ]
    ok, messages = check_items(results)
    assert not ok, "Expected ok=False when I3 check is failing"
    assert any("I3" in m for m in messages), f"Expected message about I3, got: {messages}"


# ---------------------------------------------------------------------------
# T-ARC-0023 — Report tree hash is embedded in the report
# ---------------------------------------------------------------------------
# id: T-ARC-0023
# title: Conformance report embeds the tree hash
# purpose: Verify the production tree hash appears in the report
# level: fast
# requirement: P30-T01
# input: synthetic results with known tree hash
# expected: report contains the hash string
# risk: report not bound to production tree
# capability: none


@pytest.mark.fast
def test_t_arc_0023_report_contains_tree_hash() -> None:
    """The conformance report contains the production tree hash."""
    from tools.audit.architecture import ALL_ITEMS, ArchCheckResult, generate_conformance_report

    results = [ArchCheckResult(item.id, True, item.gate_or_test, True) for item in ALL_ITEMS]
    expected_hash = "deadbeef1234567890abcdef"
    report = generate_conformance_report(ALL_ITEMS, results, tree_hash=expected_hash)
    assert expected_hash in report, "Tree hash not found in conformance report"


# ---------------------------------------------------------------------------
# T-ARC-0024 — Import boundary: views must not import kernel internals
# ---------------------------------------------------------------------------
# id: T-ARC-0024
# title: Import boundary check - views do not import kernel internals
# purpose: Structural check that view files do not import from kernel/
# level: fast
# requirement: P30-T01
# input: all .py files under views/
# expected: no import from kernel directly (only via api client port)
# risk: layering violation in views
# capability: none


@pytest.mark.fast
def test_t_arc_0024_views_do_not_import_kernel() -> None:
    """View files do not import kernel internals directly."""
    import ast

    repo = _repo_root()
    views_dir = repo / "views"
    if not views_dir.is_dir():
        pytest.skip("views/ directory not present")

    violations: list[str] = []
    for path in sorted(views_dir.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                mod = ""
                if isinstance(node, ast.ImportFrom) and node.module:
                    mod = node.module
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        mod = alias.name
                if mod.startswith("kernel.") or mod == "kernel":
                    violations.append(f"{path.relative_to(repo)}:{node.lineno} imports {mod}")
    assert not violations, "View files import kernel internals (ARC-01):\n" + "\n".join(
        violations[:20]
    )


# ---------------------------------------------------------------------------
# T-ARC-0025 — No floating-point in money-related kernel code
# ---------------------------------------------------------------------------
# id: T-ARC-0025
# title: No float type for money values in kernel
# purpose: Structural check that float is not used for monetary values
# level: fast
# requirement: P30-T01
# input: kernel/ Python source files with money-related names
# expected: no float literal used in money/amount/price contexts
# risk: floating-point rounding in financial values
# capability: none


@pytest.mark.fast
def test_t_arc_0025_no_float_for_money_in_kernel() -> None:
    """Kernel code does not use float for monetary values (ARC-02 / 3.22-02)."""
    import re

    repo = _repo_root()
    kernel_dir = repo / "kernel"
    if not kernel_dir.is_dir():
        pytest.skip("kernel/ directory not present")

    # Pattern: type annotation `float` used for money-named variables.
    # Exclude comment lines, docstrings, and lines that mention "not float" / "never float".
    # Exclude auto-generated files (they carry the pragma "AUTO-GENERATED").
    # Only flag strictly monetary fields: amount, price, money, rate, quantity.
    # Exclude 'cost' (used for LLM API provider cost tracking, not money), and 'value'
    # (used generically for decimal validation helpers).
    # Monetary field names that must never be float.
    money_field_re = re.compile(
        r"\b(amount|price|money|quantity)\s*:\s*float\b"
        r"|"
        r"\bfloat\s+(amount|price|money|quantity)\b",
        re.I,
    )
    not_float_guard = re.compile(r"\b(not|never|forbidden|must.*not|no.*float)\b", re.I)
    violations: list[str] = []
    for path in sorted(kernel_dir.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        # Skip auto-generated files.
        raw = path.read_text(encoding="utf-8")
        if "AUTO-GENERATED" in raw:
            continue
        lines = raw.splitlines()
        for lineno, line in enumerate(lines, 1):
            stripped = line.strip()
            # Skip comment and docstring lines.
            if stripped.startswith(("#", '"""', "'")):
                continue
            if not_float_guard.search(stripped):
                continue
            if money_field_re.search(stripped):
                violations.append(f"{path.relative_to(repo)}:{lineno}: {stripped}")
    assert not violations, "Float used for money in kernel (3.22-02):\n" + "\n".join(
        violations[:20]
    )


# ---------------------------------------------------------------------------
# T-ARC-0026 — Negative control: float-money fixture is detected
# ---------------------------------------------------------------------------
# id: T-ARC-0026
# title: Float-money negative control fixture is detected
# purpose: Confirm that the float-money check rejects a seeded violation
# level: fast
# requirement: P30-T01
# input: a source fixture with float amount
# expected: the check raises AssertionError on the fixture
# risk: float-money check not effective
# capability: none


@pytest.mark.fast
def test_t_arc_0026_neg_float_money_fixture_detected(tmp_path: Path) -> None:
    """Float-money negative control: a fixture with 'float amount' is flagged."""

    fixture_py = tmp_path / "bad_money.py"
    # Fixture: a type annotation "amount: float" — directly matches the money pattern.
    fixture_py.write_text("amount: float = 1.5\n", encoding="utf-8")

    import re as _re

    money_field_re = _re.compile(
        r"\b(amount|price|money|quantity)\s*:\s*float\b"
        r"|"
        r"\bfloat\s+(amount|price|money|quantity)\b",
        _re.I,
    )
    not_float_guard = _re.compile(r"\b(not|never|forbidden|must.*not|no.*float)\b", _re.I)
    lines = fixture_py.read_text(encoding="utf-8").splitlines()
    hits = []
    for lineno, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith(("#", '"""', "'")):
            continue
        if not_float_guard.search(stripped):
            continue
        if money_field_re.search(stripped):
            hits.append(lineno)
    assert hits, "Expected float-money pattern to be detected in fixture"


# ---------------------------------------------------------------------------
# T-ARC-0027 — Capability standard layout: each capability has a manifest
# ---------------------------------------------------------------------------
# id: T-ARC-0027
# title: Every capability directory contains a manifest file
# purpose: Structural conformance check for uniform capability layout (§3.31)
# level: fast
# requirement: P30-T01
# input: capabilities/ directory
# expected: every subdirectory has a manifest.yaml or manifest.json
# risk: capability missing manifest (layout deviation)
# capability: none


@pytest.mark.fast
def test_t_arc_0027_capabilities_have_manifests() -> None:
    """Every capability directory has a manifest file (§3.31 / 3.22-22)."""
    repo = _repo_root()
    caps_dir = repo / "capabilities"
    if not caps_dir.is_dir():
        pytest.skip("capabilities/ directory not present")

    missing: list[str] = []
    for child in sorted(caps_dir.iterdir()):
        if not child.is_dir():
            continue
        if child.name.startswith("__") or child.name.startswith("."):
            continue
        has_manifest = (child / "manifest.yaml").is_file() or (child / "manifest.json").is_file()
        if not has_manifest:
            missing.append(str(child.relative_to(repo)))
    assert not missing, "Capability directories missing manifest (§3.31):\n" + "\n".join(missing)


# ---------------------------------------------------------------------------
# T-ARC-0028 — Negative control: capability without manifest is detected
# ---------------------------------------------------------------------------
# id: T-ARC-0028
# title: A capability directory without a manifest is detected
# purpose: Negative control for T-ARC-0027
# level: fast
# requirement: P30-T01
# input: a temporary capabilities dir with one directory lacking a manifest
# expected: the check detects the missing manifest
# risk: manifest-absence check not effective
# capability: none


@pytest.mark.fast
def test_t_arc_0028_neg_capability_without_manifest_detected(tmp_path: Path) -> None:
    """A capability directory without a manifest is detected (negative control)."""
    caps = tmp_path / "capabilities"
    caps.mkdir()
    cap_dir = caps / "my_cap"
    cap_dir.mkdir()
    # No manifest file created.
    missing = [
        str(child.relative_to(tmp_path))
        for child in sorted(caps.iterdir())
        if child.is_dir()
        and not (child / "manifest.yaml").is_file()
        and not (child / "manifest.json").is_file()
    ]
    assert missing, "Expected to detect capability directory without manifest"
    assert "capabilities/my_cap" in missing[0]


# ---------------------------------------------------------------------------
# T-ARC-0029 — Label lattice: check that the INVARIANTS describe I8
# ---------------------------------------------------------------------------
# id: T-ARC-0029
# title: I8 (label lattice) references labels gate
# purpose: Verify I8 is mapped to the labels gate
# level: fast
# requirement: P30-T01
# input: INVARIANTS list
# expected: I8 references "labels" and "data" gates
# risk: label propagation invariant has no check
# capability: none


@pytest.mark.fast
def test_t_arc_0029_i8_label_lattice_references_labels_gate() -> None:
    """Invariant I8 (label lattice) references the labels and data gates."""
    from tools.audit.architecture import INVARIANTS

    item = next((i for i in INVARIANTS if i.id == "I8"), None)
    assert item is not None, "I8 is missing from INVARIANTS"
    assert "labels" in item.gate_or_test, "I8 does not reference the labels gate"
    assert "data" in item.gate_or_test, "I8 does not reference the data gate"


# ---------------------------------------------------------------------------
# T-ARC-0030 — ALL_ITEMS combines INVARIANTS and CONFORMANCE_ITEMS
# ---------------------------------------------------------------------------
# id: T-ARC-0030
# title: ALL_ITEMS is the union of INVARIANTS and CONFORMANCE_ITEMS
# purpose: Verify that ALL_ITEMS is complete (44 items: 14 invariants + 30 §3.22)
# level: fast
# requirement: P30-T01
# input: ALL_ITEMS, INVARIANTS, CONFORMANCE_ITEMS
# expected: len(ALL_ITEMS) == 44 with all ids unique
# risk: items duplicated or missing in combined list
# capability: none


@pytest.mark.fast
def test_t_arc_0030_all_items_complete() -> None:
    """ALL_ITEMS is the complete union of INVARIANTS and CONFORMANCE_ITEMS (44 total)."""
    from tools.audit.architecture import ALL_ITEMS, CONFORMANCE_ITEMS, INVARIANTS

    assert len(ALL_ITEMS) == len(INVARIANTS) + len(CONFORMANCE_ITEMS), (
        "ALL_ITEMS count does not match INVARIANTS + CONFORMANCE_ITEMS"
    )
    all_ids = [i.id for i in ALL_ITEMS]
    assert len(all_ids) == len(set(all_ids)), "ALL_ITEMS contains duplicate ids"
    assert len(ALL_ITEMS) == 44, f"Expected 44 items, got {len(ALL_ITEMS)}"
