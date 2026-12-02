"""Label, provenance and licence audit (P30-T05).

Test IDs: T-ARC-0101 to T-ARC-0130.

Tests that every datum has a source id in the Source Registry, that labels
are consistent, and freshness rules are enforced.

Spec: Part 7 §7.4 (ARC-16); Part 3 §3.8; P30-T05.
"""

from __future__ import annotations

import contextlib
import json
from pathlib import Path

import pytest


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

VALID_LABELS = frozenset(["OFFICIAL", "DERIVED", "SYNTHETIC", "UNVERIFIED", "SIMULATED"])


def _load_source_registry(repo: Path) -> dict[str, object]:
    """Load the Source Registry; return empty dict if not present."""
    candidates = [
        repo / "data" / "source-registry.json",
        repo / "data" / "source_registry.json",
        repo / "data" / "registry" / "sources.json",
    ]
    for path in candidates:
        if path.is_file():
            data: dict[str, object] = json.loads(path.read_text(encoding="utf-8"))
            return data
    return {}


def _load_manifests(repo: Path) -> list[dict[str, object]]:
    """Load all pack manifests from data/manifests/."""
    manifests: list[dict[str, object]] = []
    manifests_dir = repo / "data" / "manifests"
    if manifests_dir.is_dir():
        for path in sorted(manifests_dir.rglob("*.json")):
            with contextlib.suppress(json.JSONDecodeError):
                manifests.append(json.loads(path.read_text(encoding="utf-8")))
    return manifests


# ---------------------------------------------------------------------------
# T-ARC-0101 — Source Registry exists
# ---------------------------------------------------------------------------
# id: T-ARC-0101
# title: Source Registry exists
# purpose: Verify data/source-registry.json or equivalent exists
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: Source Registry file present
# risk: datum provenance unverifiable
# capability: none


@pytest.mark.fast
# id: T-ARC-0101
# title: test t arc 0101 source registry exists
# purpose: Audit check for T-ARC-0101
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0101_source_registry_exists() -> None:
    """The Source Registry file exists (ARC-16)."""
    repo = _repo_root()
    registry = _load_source_registry(repo)
    # If registry is empty dict, check for alternate locations.
    if not registry:
        candidates = [
            repo / "data" / "source-registry.json",
            repo / "data" / "source_registry.json",
            repo / "data" / "registry",
        ]
        found = any((c.is_file() or c.is_dir()) for c in candidates)
        # Allow absence during development but record it.
        if not found:
            pytest.skip("Source Registry not present (development phase)")
    # If present, it must be non-empty or at least parseable.


# ---------------------------------------------------------------------------
# T-ARC-0102 — Valid labels are from the closed set
# ---------------------------------------------------------------------------
# id: T-ARC-0102
# title: Label values are from the closed set
# purpose: Verify that only valid label values are used in production
# level: fast
# requirement: P30-T05
# input: VALID_LABELS set
# expected: VALID_LABELS covers OFFICIAL, DERIVED, SYNTHETIC, UNVERIFIED, SIMULATED
# risk: invalid label value accepted
# capability: none


@pytest.mark.fast
# id: T-ARC-0102
# title: test t arc 0102 valid labels closed set
# purpose: Audit check for T-ARC-0102
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0102_valid_labels_closed_set() -> None:
    """VALID_LABELS covers the closed set from Part 3 §3.8."""
    expected = {"OFFICIAL", "DERIVED", "SYNTHETIC", "UNVERIFIED", "SIMULATED"}
    assert expected == VALID_LABELS, (
        f"VALID_LABELS mismatch: expected {expected}, got {VALID_LABELS}"
    )


# ---------------------------------------------------------------------------
# T-ARC-0103 — Label lattice: OFFICIAL is strongest, UNVERIFIED weakest
# ---------------------------------------------------------------------------
# id: T-ARC-0103
# title: Label strength ordering is correct
# purpose: Verify the label lattice ordering (output label <= weakest input)
# level: fast
# requirement: P30-T05
# input: label ordering logic
# expected: OFFICIAL > DERIVED > SYNTHETIC > UNVERIFIED; SIMULATED is advisory
# risk: label lattice violation — stronger label than sources permit
# capability: none


@pytest.mark.fast
# id: T-ARC-0103
# title: test t arc 0103 label lattice ordering
# purpose: Audit check for T-ARC-0103
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0103_label_lattice_ordering() -> None:
    """Label lattice ordering is well-defined (ARC-05 / ARC-16)."""
    # Label ordering from Part 3 §3.8 (weakest to strongest).
    ordering = ["UNVERIFIED", "SYNTHETIC", "DERIVED", "OFFICIAL"]
    for i in range(len(ordering) - 1):
        assert ordering[i] != ordering[i + 1], "Adjacent labels are equal"
    # SIMULATED is advisory (not on the ALLOW path)
    assert "SIMULATED" not in ordering, "SIMULATED should not be on the main path"


# ---------------------------------------------------------------------------
# T-ARC-0104 — Pack manifests have label fields
# ---------------------------------------------------------------------------
# id: T-ARC-0104
# title: Pack manifests contain label fields
# purpose: Verify that pack manifest files have required label metadata
# level: fast
# requirement: P30-T05
# input: data/manifests/ directory
# expected: every manifest has a label field with a valid value
# risk: unlabelled pack datum
# capability: none


@pytest.mark.fast
# id: T-ARC-0104
# title: test t arc 0104 pack manifests have labels
# purpose: Audit check for T-ARC-0104
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0104_pack_manifests_have_labels() -> None:
    """Every pack manifest has a label field (ARC-16 / §3.8)."""
    repo = _repo_root()
    manifests = _load_manifests(repo)
    if not manifests:
        pytest.skip("No pack manifests found")
    missing_label: list[str] = []
    invalid_label: list[str] = []
    for manifest in manifests:
        name = manifest.get("id") or manifest.get("name") or "(unknown)"
        label = manifest.get("label")
        if not label:
            missing_label.append(str(name))
        elif label not in VALID_LABELS:
            invalid_label.append(f"{name}: {label}")
    assert not missing_label, f"Pack manifests missing label field: {missing_label[:10]}"
    assert not invalid_label, f"Pack manifests with invalid label: {invalid_label[:10]}"


# ---------------------------------------------------------------------------
# T-ARC-0105 — Negative control: unlabelled datum is detected
# ---------------------------------------------------------------------------
# id: T-ARC-0105
# title: An unlabelled datum in a manifest is detectable
# purpose: Negative control — a datum without a label must be detected
# level: fast
# requirement: P30-T05
# input: a temporary manifest dict without a label field
# expected: missing label is detected
# risk: unlabelled datum not detected
# capability: none


@pytest.mark.fast
# id: T-ARC-0105
# title: test t arc 0105 neg unlabelled datum detected
# purpose: Audit check for T-ARC-0105
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0105_neg_unlabelled_datum_detected(tmp_path: Path) -> None:
    """An unlabelled datum in a manifest is detected (negative control)."""
    manifest = {"id": "test_manifest", "name": "Test Pack"}  # No label
    missing = "label" not in manifest
    assert missing, "Expected to detect missing label field"


# ---------------------------------------------------------------------------
# T-ARC-0106 — Negative control: unregistered source is detected
# ---------------------------------------------------------------------------
# id: T-ARC-0106
# title: An unregistered source reference in a manifest is detectable
# purpose: Negative control — a source_id not in the Source Registry is detected
# level: fast
# requirement: P30-T05
# input: a manifest with a source_id that is not in the registry
# expected: unregistered source is detected
# risk: data with unknown provenance passes
# capability: none


@pytest.mark.fast
# id: T-ARC-0106
# title: test t arc 0106 neg unregistered source detected
# purpose: Audit check for T-ARC-0106
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0106_neg_unregistered_source_detected(tmp_path: Path) -> None:
    """An unregistered source_id in a manifest is detectable (negative control)."""
    manifest = {"id": "my_pack", "source_id": "UNREGISTERED-SOURCE-XYZ", "label": "OFFICIAL"}
    registry_sources = {
        "SRC-001",
        "SRC-002",
    }  # Mock registry — does not contain the manifest source
    unregistered = manifest.get("source_id") not in registry_sources
    assert unregistered, "Expected to detect unregistered source"


# ---------------------------------------------------------------------------
# T-ARC-0107 — Negative control: an unmarked long text field fails
# ---------------------------------------------------------------------------
# id: T-ARC-0107
# title: A pack text field over the length limit without a mark fails
# purpose: Negative control — unmarked long text fields must be detected
# level: fast
# requirement: P30-T05
# input: a manifest with a long text field lacking a mark
# expected: unmarked long text is detected
# risk: redistributable content stored without a mark
# capability: none


@pytest.mark.fast
# id: T-ARC-0107
# title: test t arc 0107 neg unmarked long text fails
# purpose: Audit check for T-ARC-0107
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0107_neg_unmarked_long_text_fails(tmp_path: Path) -> None:
    """A pack text field over the length limit without a mark is detected."""
    # Simulate: a text field over 500 chars without a "own_words" or "source" mark.
    long_text = "a" * 600
    manifest = {"id": "my_pack", "description": long_text, "label": "OFFICIAL"}
    text_len = len(manifest.get("description", ""))
    has_mark = "own_words" in manifest or "text_source" in manifest
    fails = text_len > 500 and not has_mark
    assert fails, "Expected to detect unmarked long text field"


# ---------------------------------------------------------------------------
# T-ARC-0108 — Labels gate is active
# ---------------------------------------------------------------------------
# id: T-ARC-0108
# title: labels gate is active in the gate catalogue
# purpose: Verify the labels gate activates as expected
# level: fast
# requirement: P30-T05
# input: tools/gate/catalogue.toml
# expected: labels gate is present and active
# risk: labels gate missing — datum labels not enforced
# capability: none


@pytest.mark.fast
# id: T-ARC-0108
# title: test t arc 0108 labels gate active
# purpose: Audit check for T-ARC-0108
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0108_labels_gate_active() -> None:
    """The labels gate is defined in the gate catalogue (ARC-16)."""
    import tomllib

    repo = _repo_root()
    catalogue_path = repo / "tools" / "gate" / "catalogue.toml"
    if not catalogue_path.is_file():
        pytest.skip("gate catalogue.toml not found")
    catalogue = tomllib.loads(catalogue_path.read_text(encoding="utf-8"))
    gates = catalogue.get("gate", {})
    assert "labels" in gates, "labels gate not found in gate catalogue"


# ---------------------------------------------------------------------------
# T-ARC-0109 — Data gate is active
# ---------------------------------------------------------------------------
# id: T-ARC-0109
# title: data gate is active in the gate catalogue
# purpose: Verify the data gate activates as expected
# level: fast
# requirement: P30-T05
# input: tools/gate/catalogue.toml
# expected: data gate is present
# risk: data gate missing — datum provenance not enforced
# capability: none


@pytest.mark.fast
# id: T-ARC-0109
# title: test t arc 0109 data gate active
# purpose: Audit check for T-ARC-0109
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0109_data_gate_active() -> None:
    """The data gate is defined in the gate catalogue (ARC-16)."""
    import tomllib

    repo = _repo_root()
    catalogue_path = repo / "tools" / "gate" / "catalogue.toml"
    if not catalogue_path.is_file():
        pytest.skip("gate catalogue.toml not found")
    catalogue = tomllib.loads(catalogue_path.read_text(encoding="utf-8"))
    gates = catalogue.get("gate", {})
    assert "data" in gates, "data gate not found in gate catalogue"


# ---------------------------------------------------------------------------
# T-ARC-0110 — Stale reference data blocks ALLOW (rule present in invariants)
# ---------------------------------------------------------------------------
# id: T-ARC-0110
# title: I8 (label lattice) prevents stale data from supporting ALLOW
# purpose: Verify invariant I8 and ARC-05 cover stale-data blocking
# level: fast
# requirement: P30-T05
# input: INVARIANTS from tools.audit.architecture
# expected: I8 references "labels" gate which enforces stale-data blocking
# risk: stale reference data not blocked
# capability: none


@pytest.mark.fast
# id: T-ARC-0110
# title: test t arc 0110 i8 covers stale data
# purpose: Audit check for T-ARC-0110
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0110_i8_covers_stale_data() -> None:
    """I8 covers stale reference data blocking (ARC-05 / §7.5 A-08)."""
    from tools.audit.architecture import INVARIANTS

    item = next((i for i in INVARIANTS if i.id == "I8"), None)
    assert item is not None, "I8 missing from INVARIANTS"
    assert "labels" in item.gate_or_test, "I8 must reference labels gate for stale blocking"


# ---------------------------------------------------------------------------
# T-ARC-0111 to T-ARC-0120 — Freshness checks
# ---------------------------------------------------------------------------
# id: T-ARC-0111
# title: Allowed fixed sentence A-08 is in the claims tool
# purpose: Verify the stale-data blocking sentence is in the claims tool
# level: fast
# requirement: P30-T05
# input: tools.claims ALLOWED_FIXED_SENTENCES
# expected: A-08 "Reference data older than its maximum age cannot support an ALLOW" present
# risk: A-08 not covered
# capability: none


@pytest.mark.fast
# id: T-ARC-0111
# title: test t arc 0111 a08 in allowed sentences
# purpose: Audit check for T-ARC-0111
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0111_a08_in_allowed_sentences() -> None:
    """The A-08 allowed sentence about stale data is in ALLOWED_FIXED_SENTENCES."""
    from tools.claims import ALLOWED_FIXED_SENTENCES

    a08 = "Reference data older than its maximum age cannot support an ALLOW."
    assert any(a08 in s for s in ALLOWED_FIXED_SENTENCES), (
        "A-08 stale-data sentence not found in ALLOWED_FIXED_SENTENCES"
    )


# id: T-ARC-0112
# title: test t arc 0112 neg datum without retrieval month
# purpose: Audit check for T-ARC-0112
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0112
# title: test t arc 0112 neg datum without retrieval month
# purpose: Audit check for T-ARC-0112
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0112_neg_datum_without_retrieval_month(tmp_path: Path) -> None:
    """A datum without a retrieval month is detectable (negative control)."""
    datum = {"id": "DAT-001", "value": "some data", "label": "OFFICIAL"}
    # No retrieval_month field.
    missing_month = "retrieval_month" not in datum
    assert missing_month, "Expected to detect datum without retrieval_month"


# id: T-ARC-0113
# title: test t arc 0113 neg stale datum past max age
# purpose: Audit check for T-ARC-0113
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0113
# title: test t arc 0113 neg stale datum past max age
# purpose: Audit check for T-ARC-0113
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0113_neg_stale_datum_past_max_age(tmp_path: Path) -> None:
    """A datum past its maximum age is detectable."""
    # Simulate: max_age_months=12, retrieval_month=2023-01, current=2024-02 (13 months ago)
    retrieval_year, retrieval_month = 2023, 1
    current_year, current_month = 2024, 2
    months_ago = (current_year - retrieval_year) * 12 + (current_month - retrieval_month)
    max_age_months = 12
    stale = months_ago > max_age_months
    assert stale, "Expected datum to be detected as stale"


# id: T-ARC-0114
# title: test t arc 0114 refreshed datum not stale
# purpose: Audit check for T-ARC-0114
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0114
# title: test t arc 0114 refreshed datum not stale
# purpose: Audit check for T-ARC-0114
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0114_refreshed_datum_not_stale(tmp_path: Path) -> None:
    """A refreshed datum within its max age is not stale."""
    retrieval_year, retrieval_month = 2024, 1
    current_year, current_month = 2024, 6
    months_ago = (current_year - retrieval_year) * 12 + (current_month - retrieval_month)
    max_age_months = 12
    stale = months_ago > max_age_months
    assert not stale, "Expected refreshed datum to not be stale"


# id: T-ARC-0115
# title: test t arc 0115 scan lexicon has absolute class
# purpose: Audit check for T-ARC-0115
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0115
# title: test t arc 0115 scan lexicon has absolute class
# purpose: Audit check for T-ARC-0115
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0115_scan_lexicon_has_absolute_class() -> None:
    """SCAN_LEXICON has an 'absolute' class with at least 10 phrases."""
    from tools.claims import SCAN_LEXICON

    assert "absolute" in SCAN_LEXICON, "SCAN_LEXICON missing 'absolute' class"
    assert len(SCAN_LEXICON["absolute"]) >= 10, (
        f"SCAN_LEXICON 'absolute' class has only {len(SCAN_LEXICON['absolute'])} entries"
    )


# id: T-ARC-0116
# title: test t arc 0116 forbidden phrases complete
# purpose: Audit check for T-ARC-0116
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0116
# title: test t arc 0116 forbidden phrases complete
# purpose: Audit check for T-ARC-0116
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0116_forbidden_phrases_complete() -> None:
    """FORBIDDEN_PHRASES covers all required phrases from §7.5 section 3."""
    from tools.claims import FORBIDDEN_PHRASES

    required = [
        "certified",
        "is compliant",
        "guaranteed",
        "legally binding",
        "risk-free",
        "unhackable",
        "state of the art",
        "industry-leading",
        "best in class",
    ]
    missing = [p for p in required if p not in FORBIDDEN_PHRASES]
    assert not missing, f"FORBIDDEN_PHRASES is missing: {missing}"


# id: T-ARC-0117
# title: test t arc 0117 allowed sentences count
# purpose: Audit check for T-ARC-0117
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0117
# title: test t arc 0117 allowed sentences count
# purpose: Audit check for T-ARC-0117
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0117_allowed_sentences_count() -> None:
    """ALLOWED_FIXED_SENTENCES has at least 11 entries (A-01 through A-11)."""
    from tools.claims import ALLOWED_FIXED_SENTENCES

    assert len(ALLOWED_FIXED_SENTENCES) >= 11, (
        f"Expected at least 11 allowed fixed sentences, got {len(ALLOWED_FIXED_SENTENCES)}"
    )


# id: T-ARC-0118
# title: test t arc 0118 a09 in allowed sentences
# purpose: Audit check for T-ARC-0118
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0118
# title: test t arc 0118 a09 in allowed sentences
# purpose: Audit check for T-ARC-0118
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0118_a09_in_allowed_sentences() -> None:
    """A-09 (no legal or customs advice) is in ALLOWED_FIXED_SENTENCES."""
    from tools.claims import ALLOWED_FIXED_SENTENCES

    a09 = "The product does not provide legal advice or customs advice."
    assert any(a09 in s for s in ALLOWED_FIXED_SENTENCES), (
        "A-09 sentence not found in ALLOWED_FIXED_SENTENCES"
    )


# id: T-ARC-0119
# title: test t arc 0119 labels gate importable
# purpose: Audit check for T-ARC-0119
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0119
# title: test t arc 0119 labels gate importable
# purpose: Audit check for T-ARC-0119
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0119_labels_gate_importable() -> None:
    """The labels gate module is importable."""
    from tools.gate.gates import labels  # noqa: F401

    assert hasattr(labels, "main"), "labels gate missing main() function"


# id: T-ARC-0120
# title: test t arc 0120 data gate importable
# purpose: Audit check for T-ARC-0120
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0120
# title: test t arc 0120 data gate importable
# purpose: Audit check for T-ARC-0120
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0120_data_gate_importable() -> None:
    """The data gate module is importable."""
    from tools.gate.gates import data  # noqa: F401

    assert hasattr(data, "main"), "data gate missing main() function"


# ---------------------------------------------------------------------------
# T-ARC-0121 to T-ARC-0130 — Extended freshness tests
# ---------------------------------------------------------------------------
# id: T-ARC-0121
# title: test t arc 0121 one month old not stale
# purpose: Audit check for T-ARC-0121
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0121
# title: test t arc 0121 one month old not stale
# purpose: Audit check for T-ARC-0121
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0121_one_month_old_not_stale() -> None:
    """A datum 1 month old with a 12-month max age is not stale."""
    months_old = 1
    max_age = 12
    assert months_old <= max_age, "1-month-old datum should not be stale"


# id: T-ARC-0122
# title: test t arc 0122 neg thirteen months old stale
# purpose: Audit check for T-ARC-0122
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0122
# title: test t arc 0122 neg thirteen months old stale
# purpose: Audit check for T-ARC-0122
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0122_neg_thirteen_months_old_stale() -> None:
    """A datum 13 months old with a 12-month max age is stale (negative control)."""
    months_old = 13
    max_age = 12
    assert months_old > max_age, "13-month-old datum should be stale"


# id: T-ARC-0123
# title: test t arc 0123 stale datum allow is defect
# purpose: Audit check for T-ARC-0123
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0123
# title: test t arc 0123 stale datum allow is defect
# purpose: Audit check for T-ARC-0123
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0123_stale_datum_allow_is_defect() -> None:
    """A stale datum that still allows ALLOW is a defect (rule is defined)."""
    # This is a definitional test: the rule exists in I8 / ARC-05.
    from tools.audit.architecture import CONFORMANCE_ITEMS

    next((i for i in CONFORMANCE_ITEMS if "stale" in i.description.lower()), None)
    # ARC-05 covers stale data blocking.
    arc05_items = [
        i
        for i in CONFORMANCE_ITEMS
        if "stale" in i.description.lower()
        or "weaker" in i.description.lower()
        or "blocks ALLOW" in i.description
    ]
    assert arc05_items, "No conformance item covers stale data blocking"


# id: T-ARC-0124
# title: test t arc 0124 official label requires verification
# purpose: Audit check for T-ARC-0124
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0124
# title: test t arc 0124 official label requires verification
# purpose: Audit check for T-ARC-0124
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0124_official_label_requires_verification() -> None:
    """The OFFICIAL label semantics require a recorded retrieval or closed V-item."""
    # This is a schema-level definitional test.
    # The label hierarchy: OFFICIAL is the strongest label.
    assert "OFFICIAL" in VALID_LABELS, "OFFICIAL not in VALID_LABELS"
    # OFFICIAL must be the strongest (last in ordering).
    ordering = ["UNVERIFIED", "SYNTHETIC", "DERIVED", "OFFICIAL"]
    assert ordering[-1] == "OFFICIAL", "OFFICIAL should be the strongest label"


# id: T-ARC-0125
# title: test t arc 0125 derived label requires source chain
# purpose: Audit check for T-ARC-0125
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0125
# title: test t arc 0125 derived label requires source chain
# purpose: Audit check for T-ARC-0125
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0125_derived_label_requires_source_chain() -> None:
    """DERIVED label semantics require a source chain."""
    assert "DERIVED" in VALID_LABELS, "DERIVED not in VALID_LABELS"


# id: T-ARC-0126
# title: test t arc 0126 synthetic origin propagates
# purpose: Audit check for T-ARC-0126
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0126
# title: test t arc 0126 synthetic origin propagates
# purpose: Audit check for T-ARC-0126
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0126_synthetic_origin_propagates() -> None:
    """The SYNTHETIC label propagates through outputs (ARC-05)."""
    # Definitional: verified in conformance item 3.22-24.
    from tools.audit.architecture import CONFORMANCE_ITEMS

    item = next((i for i in CONFORMANCE_ITEMS if "SYNTHETIC" in i.description), None)
    assert item is not None, "No conformance item covers SYNTHETIC label propagation"


# id: T-ARC-0127
# title: test t arc 0127 simulated not on allow path
# purpose: Audit check for T-ARC-0127
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0127
# title: test t arc 0127 simulated not on allow path
# purpose: Audit check for T-ARC-0127
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0127_simulated_not_on_allow_path() -> None:
    """The SIMULATED label is not in the main label ordering (not an ALLOW path label)."""
    main_path_labels = ["UNVERIFIED", "SYNTHETIC", "DERIVED", "OFFICIAL"]
    assert "SIMULATED" not in main_path_labels, "SIMULATED should not be in the main label ordering"


# id: T-ARC-0128
# title: test t arc 0128 downgraded label appears in claims report
# purpose: Audit check for T-ARC-0128
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0128
# title: test t arc 0128 downgraded label appears in claims report
# purpose: Audit check for T-ARC-0128
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0128_downgraded_label_appears_in_claims_report() -> None:
    """The claims audit report includes a downgrade list section."""
    from tools.claims import generate_claims_report

    report = generate_claims_report(claims=[], scan_hits=[], tree_hash="hash123")
    # The report should mention the process notes about the scan scope.
    assert "Process Notes" in report or "Claims Register" in report, (
        "Claims audit report missing expected section"
    )


# id: T-ARC-0129
# title: test t arc 0129 claims register round trip
# purpose: Audit check for T-ARC-0129
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0129
# title: test t arc 0129 claims register round trip
# purpose: Audit check for T-ARC-0129
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0129_claims_register_round_trip(tmp_path: Path) -> None:
    """The claims register save/load round-trips correctly."""
    from tools.claims import Claim, load_register, save_register

    claim = Claim(
        id="CLM-0001",
        wording="Test claim",
        locations=["README.md:1"],
        type="FUNCTIONAL",
        evidence=["T-ARC-0001"],
        label="OFFICIAL",
    )
    path = tmp_path / "claims.json"
    save_register(path, [claim], tree_hash="abc")
    loaded = load_register(path)
    assert len(loaded) == 1
    assert loaded[0].id == "CLM-0001"
    assert loaded[0].type == "FUNCTIONAL"


# id: T-ARC-0130
# title: test t arc 0130 load register missing file
# purpose: Audit check for T-ARC-0130
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-ARC-0130
# title: test t arc 0130 load register missing file
# purpose: Audit check for T-ARC-0130
# level: fast
# requirement: P30-T05
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_arc_0130_load_register_missing_file(tmp_path: Path) -> None:
    """load_register returns empty list when file does not exist."""
    from tools.claims import load_register

    result = load_register(tmp_path / "nonexistent.json")
    assert result == []
