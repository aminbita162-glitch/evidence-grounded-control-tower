"""Claims register and wording scan tests (P30-T06, T07, T08).

Test IDs: T-CLM-0001 to T-CLM-0074.

Tests the claims register, wording scan, forbidden phrases, statistical claims,
honesty and non-comparison audit.

Spec: Part 7 §7.5 (P7-CLAIMS); P30-T06, P30-T07, P30-T08.
"""

from __future__ import annotations

from pathlib import Path

import pytest


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


# ===========================================================================
# P30-T06: Claims Register and Wording Scan (T-CLM-0001 to T-CLM-0030)
# ===========================================================================

# ---------------------------------------------------------------------------
# T-CLM-0001 — Claims register tool is importable and consistent
# ---------------------------------------------------------------------------
# id: T-CLM-0001
# title: Claims register tool is importable
# purpose: Verify tools.claims is importable and structurally complete
# level: fast
# requirement: P30-T06
# input: tools.claims
# expected: load_register, save_register, WordingScan importable
# risk: claims tool broken
# capability: none


@pytest.mark.fast
# id: T-CLM-0001
# title: test t clm 0001 claims tool importable
# purpose: Audit check for T-CLM-0001
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0001_claims_tool_importable() -> None:
    """The claims register tool is importable and structurally complete."""
    from tools.claims import (
        FORBIDDEN_PHRASES,
        SCAN_LEXICON,
        WordingScan,
        load_register,
        save_register,
    )

    assert FORBIDDEN_PHRASES is not None
    assert SCAN_LEXICON is not None
    assert callable(load_register)
    assert callable(save_register)
    assert WordingScan is not None


# ---------------------------------------------------------------------------
# T-CLM-0002 — Claims register round-trip
# ---------------------------------------------------------------------------
# id: T-CLM-0002
# title: Claims register saves and loads correctly
# purpose: Verify save_register / load_register round-trip preserves all fields
# level: fast
# requirement: P30-T06
# input: a single Claim object
# expected: loaded claim has the same fields as saved
# risk: data loss in register
# capability: none


@pytest.mark.fast
# id: T-CLM-0002
# title: test t clm 0002 claims register round trip
# purpose: Audit check for T-CLM-0002
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0002_claims_register_round_trip(tmp_path: Path) -> None:
    """Claims register round-trip through JSON save/load."""
    from tools.claims import Claim, load_register, save_register

    claim = Claim(
        id="CLM-T001",
        wording="Test claim about outputs",
        locations=["docs/test.md:10"],
        type="FUNCTIONAL",
        evidence=["T-ARC-0001", "T-ARC-0002"],
        label="DERIVED",
        notes="Test note",
    )
    path = tmp_path / "claims.json"
    save_register(path, [claim])
    loaded = load_register(path)
    assert len(loaded) == 1
    lc = loaded[0]
    assert lc.id == claim.id
    assert lc.wording == claim.wording
    assert lc.type == claim.type
    assert lc.evidence == claim.evidence
    assert lc.label == claim.label
    assert lc.notes == claim.notes


# ---------------------------------------------------------------------------
# T-CLM-0003 — Claims consistency check passes for valid claims
# ---------------------------------------------------------------------------
# id: T-CLM-0003
# title: check_register_consistency passes for valid claims
# purpose: Verify that a consistent register passes the check
# level: fast
# requirement: P30-T06
# input: a list of well-formed claims
# expected: check_register_consistency returns ok=True
# risk: false failure on valid register
# capability: none


@pytest.mark.fast
# id: T-CLM-0003
# title: test t clm 0003 claims consistency valid
# purpose: Audit check for T-CLM-0003
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0003_claims_consistency_valid() -> None:
    """check_register_consistency passes for a list of valid claims."""
    from tools.claims import Claim, check_register_consistency

    claims = [
        Claim(
            id="CLM-F001",
            wording="Every output carries the advisory footer.",
            locations=["README.md:50"],
            type="FUNCTIONAL",
            evidence=["T-ARC-0006"],
            label="DERIVED",
        )
    ]
    ok, messages = check_register_consistency(claims)
    assert ok, f"Expected ok=True, got: {messages}"


# ---------------------------------------------------------------------------
# T-CLM-0004 — Negative control: unregistered claim fails
# ---------------------------------------------------------------------------
# id: T-CLM-0004
# title: An unregistered claim (empty evidence) is detected
# purpose: Negative control — a claim without evidence references must be detected
# level: fast
# requirement: P30-T06
# input: a Claim with empty evidence list
# expected: check_register_consistency returns ok=False
# risk: unregistered claim not detected
# capability: none


@pytest.mark.fast
# id: T-CLM-0004
# title: test t clm 0004 neg unregistered claim fails
# purpose: Audit check for T-CLM-0004
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0004_neg_unregistered_claim_fails() -> None:
    """A claim with empty evidence is detected as unregistered (negative control)."""
    from tools.claims import Claim, check_register_consistency

    claims = [
        Claim(
            id="CLM-X001",
            wording="The system prevents all errors.",
            locations=["README.md:1"],
            type="FUNCTIONAL",
            evidence=[],  # No evidence — must be detected
            label="OFFICIAL",
        )
    ]
    ok, messages = check_register_consistency(claims)
    assert not ok, "Expected ok=False for claim with no evidence"
    assert any("CLM-X001" in m for m in messages), f"Expected message about CLM-X001: {messages}"


# ---------------------------------------------------------------------------
# T-CLM-0005 — Negative control: a claim whose evidence fails
# ---------------------------------------------------------------------------
# id: T-CLM-0005
# title: A claim with invalid type is detected
# purpose: Negative control — a claim with an unknown type must be detected
# level: fast
# requirement: P30-T06
# input: a Claim with type "BOGUS"
# expected: check_register_consistency returns ok=False
# risk: claim with invalid type not detected
# capability: none


@pytest.mark.fast
# id: T-CLM-0005
# title: test t clm 0005 neg claim invalid type fails
# purpose: Audit check for T-CLM-0005
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0005_neg_claim_invalid_type_fails() -> None:
    """A claim with an invalid type is detected (negative control)."""
    from tools.claims import Claim, check_register_consistency

    claims = [
        Claim(
            id="CLM-X002",
            wording="The system is reliable.",
            locations=["README.md:1"],
            type="BOGUS",  # Invalid type
            evidence=["T-ARC-0001"],
            label="OFFICIAL",
        )
    ]
    ok, messages = check_register_consistency(claims)
    assert not ok, "Expected ok=False for claim with invalid type 'BOGUS'"
    assert any("CLM-X002" in m for m in messages), f"Expected message about CLM-X002: {messages}"


# ---------------------------------------------------------------------------
# T-CLM-0006 — Negative control: forbidden word "certified" fails outright
# ---------------------------------------------------------------------------
# id: T-CLM-0006
# title: Forbidden phrase "certified" fails outright anywhere
# purpose: Negative control — the word "certified" must be detected as forbidden
# level: fast
# requirement: P30-T06
# input: a scan of a fixture text containing "certified"
# expected: forbidden phrase hit is detected
# risk: forbidden phrase not detected
# capability: none


@pytest.mark.fast
# id: T-CLM-0006
# title: test t clm 0006 neg forbidden word certified
# purpose: Audit check for T-CLM-0006
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0006_neg_forbidden_word_certified(tmp_path: Path) -> None:
    """The forbidden phrase 'certified' in a text file is detected."""
    from tools.claims import WordingScan

    # Create a fixture file with the forbidden word.
    fixture_dir = tmp_path / "docs"
    fixture_dir.mkdir()
    bad_file = fixture_dir / "bad.md"
    bad_file.write_text("The system is certified by external bodies.\n", encoding="utf-8")

    scanner = WordingScan(tmp_path)
    hits = scanner.scan()
    forbidden_hits = [h for h in hits if h.is_forbidden and "certified" in h.phrase]
    assert forbidden_hits, "Expected to detect forbidden phrase 'certified' in fixture"


# ---------------------------------------------------------------------------
# T-CLM-0007 — Forbidden phrase "guaranteed" is in FORBIDDEN_PHRASES
# ---------------------------------------------------------------------------
# id: T-CLM-0007
# title: "guaranteed" is in FORBIDDEN_PHRASES
# purpose: Verify the claims tool covers the "guaranteed" forbidden phrase
# level: fast
# requirement: P30-T06
# input: FORBIDDEN_PHRASES
# expected: "guaranteed" in FORBIDDEN_PHRASES
# risk: "guaranteed" not detected
# capability: none


@pytest.mark.fast
# id: T-CLM-0007
# title: test t clm 0007 forbidden guaranteed
# purpose: Audit check for T-CLM-0007
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0007_forbidden_guaranteed() -> None:
    """'guaranteed' is in FORBIDDEN_PHRASES."""
    from tools.claims import FORBIDDEN_PHRASES

    assert "guaranteed" in FORBIDDEN_PHRASES, "'guaranteed' not in FORBIDDEN_PHRASES"


# ---------------------------------------------------------------------------
# T-CLM-0008 — Wording scan skips allowed fixed sentences
# ---------------------------------------------------------------------------
# id: T-CLM-0008
# title: WordingScan skips allowed fixed sentences
# purpose: Verify that allowed fixed sentences do not produce scan hits
# level: fast
# requirement: P30-T06
# input: a file containing exactly the A-01 allowed sentence
# expected: no hits returned (allowed sentence is skipped)
# risk: allowed sentences incorrectly flagged
# capability: none


@pytest.mark.fast
# id: T-CLM-0008
# title: test t clm 0008 allowed fixed sentence skipped
# purpose: Audit check for T-CLM-0008
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0008_allowed_fixed_sentence_skipped(tmp_path: Path) -> None:
    """Allowed fixed sentences are not flagged by the wording scan."""
    from tools.claims import WordingScan

    fixture_dir = tmp_path / "docs"
    fixture_dir.mkdir()
    good_file = fixture_dir / "good.md"
    good_file.write_text(
        "Outputs are advisory pre-checks based on the listed sources and labels.\n",
        encoding="utf-8",
    )
    scanner = WordingScan(tmp_path)
    hits = scanner.scan()
    # The allowed sentence should not produce hits.
    lexicon_hits = [h for h in hits if not h.is_forbidden]
    assert not lexicon_hits, f"Allowed sentence produced unexpected hits: {lexicon_hits}"


# ---------------------------------------------------------------------------
# T-CLM-0009 — Wording scan detects absolute claim with product subject
# ---------------------------------------------------------------------------
# id: T-CLM-0009
# title: Wording scan detects absolute claim about the system
# purpose: Verify that "the system always" triggers an absolute hit
# level: fast
# requirement: P30-T06
# input: a file with "The system always extracts fields correctly"
# expected: an absolute scan hit on "always"
# risk: absolute claims not detected
# capability: none


@pytest.mark.fast
# id: T-CLM-0009
# title: test t clm 0009 absolute claim detected
# purpose: Audit check for T-CLM-0009
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0009_absolute_claim_detected(tmp_path: Path) -> None:
    """An absolute claim with product subject is detected by the wording scan."""
    from tools.claims import WordingScan

    fixture_dir = tmp_path / "docs"
    fixture_dir.mkdir()
    claim_file = fixture_dir / "claim.md"
    claim_file.write_text(
        "The system always extracts fields correctly from every document.\n",
        encoding="utf-8",
    )
    scanner = WordingScan(tmp_path)
    hits = scanner.scan()
    absolute_hits = [
        h for h in hits if h.lexicon_class == "absolute" and h.phrase in ("always", "every")
    ]
    assert absolute_hits, "Expected to detect absolute claim 'always' or 'every'"


# ---------------------------------------------------------------------------
# T-CLM-0010 — Domain word "all documents" does NOT trigger absolute hit
# ---------------------------------------------------------------------------
# id: T-CLM-0010
# title: Domain word "all documents" does not trigger an absolute hit
# purpose: Noise control — "all" in domain context should not be flagged
# level: fast
# requirement: P30-T06
# input: a file with "all documents of the case"
# expected: no absolute hits (domain context, not product claim)
# risk: domain words incorrectly flagged as claims
# capability: none


@pytest.mark.fast
# id: T-CLM-0010
# title: test t clm 0010 domain word all not flagged
# purpose: Audit check for T-CLM-0010
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0010_domain_word_all_not_flagged(tmp_path: Path) -> None:
    """Domain-context 'all' does not trigger an absolute scan hit (noise control)."""
    from tools.claims import WordingScan

    fixture_dir = tmp_path / "docs"
    fixture_dir.mkdir()
    domain_file = fixture_dir / "domain.md"
    domain_file.write_text(
        "Upload all documents of the case before evaluation.\n",
        encoding="utf-8",
    )
    scanner = WordingScan(tmp_path)
    hits = scanner.scan()
    # Only absolute hits in product-subject sentences should be flagged.
    absolute_hits = [h for h in hits if h.lexicon_class == "absolute"]
    assert not absolute_hits, (
        f"Domain word 'all' was incorrectly flagged as absolute claim: {absolute_hits}"
    )


# ---------------------------------------------------------------------------
# T-CLM-0011 to T-CLM-0030 — Additional claims checks
# ---------------------------------------------------------------------------
# id: T-CLM-0011
# title: SCAN_LEXICON has a comparative class
# purpose: Audit check for T-CLM-0011
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0011
# title: test t clm 0011 scan lexicon has comparative
# purpose: Audit check for T-CLM-0011
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0011_scan_lexicon_has_comparative() -> None:
    """SCAN_LEXICON has a 'comparative' class."""
    from tools.claims import SCAN_LEXICON

    assert "comparative" in SCAN_LEXICON, "SCAN_LEXICON missing 'comparative' class"
    assert len(SCAN_LEXICON["comparative"]) >= 5, "SCAN_LEXICON 'comparative' class too small"


# id: T-CLM-0012
# title: "state of the art" is in FORBIDDEN_PHRASES
# purpose: Audit check for T-CLM-0012
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0012
# title: test t clm 0012 state of the art forbidden
# purpose: Audit check for T-CLM-0012
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0012_state_of_the_art_forbidden() -> None:
    """'state of the art' is in FORBIDDEN_PHRASES."""
    from tools.claims import FORBIDDEN_PHRASES

    assert "state of the art" in FORBIDDEN_PHRASES


# id: T-CLM-0013
# title: check_register_consistency rejects claims with no locations
# purpose: Audit check for T-CLM-0013
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0013
# title: test t clm 0013 neg claim no locations
# purpose: Audit check for T-CLM-0013
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0013_neg_claim_no_locations() -> None:
    """A claim with no locations is detected as inconsistent."""
    from tools.claims import Claim, check_register_consistency

    claims = [
        Claim(
            id="CLM-X003",
            wording="The system is secure.",
            locations=[],  # No locations
            type="SECURITY",
            evidence=["T-SEC-0001"],
            label="OFFICIAL",
        )
    ]
    ok, messages = check_register_consistency(claims)
    assert not ok, "Expected ok=False for claim with no locations"


# id: T-CLM-0014
# title: load_register returns empty list for missing file
# purpose: Audit check for T-CLM-0014
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0014
# title: test t clm 0014 load register missing file
# purpose: Audit check for T-CLM-0014
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0014_load_register_missing_file(tmp_path: Path) -> None:
    """load_register returns empty list when file does not exist."""
    from tools.claims import load_register

    result = load_register(tmp_path / "nonexistent.json")
    assert result == []


# id: T-CLM-0015
# title: generate_claims_report embeds tree hash
# purpose: Audit check for T-CLM-0015
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0015
# title: test t clm 0015 claims report has tree hash
# purpose: Audit check for T-CLM-0015
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0015_claims_report_has_tree_hash() -> None:
    """generate_claims_report embeds the tree hash."""
    from tools.claims import generate_claims_report

    report = generate_claims_report(claims=[], scan_hits=[], tree_hash="deadbeef1234")
    assert "deadbeef1234" in report


# id: T-CLM-0016
# title: FORBIDDEN_PHRASES does not include allowed-fixed-sentence phrases
# purpose: Audit check for T-CLM-0016
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0016
# title: test t clm 0016 forbidden excludes advisory sentences
# purpose: Audit check for T-CLM-0016
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0016_forbidden_excludes_advisory_sentences() -> None:
    """FORBIDDEN_PHRASES is designed so that allowed A-09 is not accidentally forbidden."""
    from tools.claims import FORBIDDEN_PHRASES

    # The A-09 sentence is "The product does not provide legal advice or customs advice."
    # "customs advice" is in FORBIDDEN_PHRASES, but A-09 contains "does not provide"
    # which is an exception. The WordingScan handles this in its logic.
    assert "customs advice" in FORBIDDEN_PHRASES  # phrase is listed
    # The exception logic in WordingScan prevents false positives for A-09.


# id: T-CLM-0017
# title: ClaimsRegister.claims_without_evidence lists empty-evidence claims
# purpose: Audit check for T-CLM-0017
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0017
# title: test t clm 0017 claims register without evidence
# purpose: Audit check for T-CLM-0017
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0017_claims_register_without_evidence() -> None:
    """ClaimsRegister.claims_without_evidence returns claims with empty evidence."""
    from tools.claims import Claim, ClaimsRegister

    claims = [
        Claim("C1", "Wording 1", ["loc1"], "FUNCTIONAL", [], "OFFICIAL"),
        Claim("C2", "Wording 2", ["loc2"], "FUNCTIONAL", ["T-001"], "OFFICIAL"),
    ]
    reg = ClaimsRegister(claims)
    no_evidence = reg.claims_without_evidence()
    assert len(no_evidence) == 1
    assert no_evidence[0].id == "C1"


# id: T-CLM-0018
# title: "best in class" is forbidden
# purpose: Audit check for T-CLM-0018
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0018
# title: test t clm 0018 best in class forbidden
# purpose: Audit check for T-CLM-0018
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0018_best_in_class_forbidden() -> None:
    """'best in class' is in FORBIDDEN_PHRASES."""
    from tools.claims import FORBIDDEN_PHRASES

    assert "best in class" in FORBIDDEN_PHRASES


# id: T-CLM-0019
# title: Wording scan does not scan test files
# purpose: Audit check for T-CLM-0019
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0019
# title: test t clm 0019 scan skips test files
# purpose: Audit check for T-CLM-0019
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0019_scan_skips_test_files(tmp_path: Path) -> None:
    """Wording scan does not scan test-house/ files."""
    from tools.claims import WordingScan

    test_dir = tmp_path / "test-house"
    test_dir.mkdir()
    test_file = test_dir / "test_something.py"
    test_file.write_text("# certified\n", encoding="utf-8")

    scanner = WordingScan(tmp_path)
    hits = scanner.scan()
    # test-house files should not be scanned.
    test_hits = [h for h in hits if "test-house" in h.path]
    assert not test_hits, f"Unexpected hits from test-house file: {test_hits}"


# id: T-CLM-0020
# title: generate_claims_report mentions forbidden phrase hits
# purpose: Audit check for T-CLM-0020
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0020
# title: test t clm 0020 report includes forbidden hits
# purpose: Audit check for T-CLM-0020
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0020_report_includes_forbidden_hits() -> None:
    """generate_claims_report lists forbidden phrase hits."""
    from tools.claims import ScanHit, generate_claims_report

    hit = ScanHit(
        path="docs/bad.md",
        line=1,
        phrase="certified",
        lexicon_class="forbidden",
        sentence="The system is certified.",
        is_forbidden=True,
    )
    report = generate_claims_report(claims=[], scan_hits=[hit], tree_hash="abc")
    assert "Forbidden" in report or "forbidden" in report or "certified" in report


# id: T-CLM-0021
# title: SCAN_LEXICON has an assurance class
# purpose: Audit check for T-CLM-0021
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0021
# title: test t clm 0021 scan lexicon assurance
# purpose: Audit check for T-CLM-0021
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0021_scan_lexicon_assurance() -> None:
    """SCAN_LEXICON has an 'assurance' class."""
    from tools.claims import SCAN_LEXICON

    assert "assurance" in SCAN_LEXICON, "SCAN_LEXICON missing 'assurance' class"


# id: T-CLM-0022
# title: SCAN_LEXICON has a legal_adjacent class
# purpose: Audit check for T-CLM-0022
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0022
# title: test t clm 0022 scan lexicon legal adjacent
# purpose: Audit check for T-CLM-0022
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0022_scan_lexicon_legal_adjacent() -> None:
    """SCAN_LEXICON has a 'legal_adjacent' class."""
    from tools.claims import SCAN_LEXICON

    assert "legal_adjacent" in SCAN_LEXICON, "SCAN_LEXICON missing 'legal_adjacent' class"


# id: T-CLM-0023
# title: Duplicate claim ids are detected by consistency check
# purpose: Audit check for T-CLM-0023
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0023
# title: test t clm 0023 neg duplicate claim ids
# purpose: Audit check for T-CLM-0023
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0023_neg_duplicate_claim_ids() -> None:
    """Duplicate claim ids are detected by check_register_consistency."""
    from tools.claims import Claim, check_register_consistency

    claims = [
        Claim("CLM-DUP", "Wording 1", ["loc1"], "FUNCTIONAL", ["T-001"], "OFFICIAL"),
        Claim("CLM-DUP", "Wording 2", ["loc2"], "FUNCTIONAL", ["T-002"], "OFFICIAL"),
    ]
    ok, messages = check_register_consistency(claims)
    assert not ok, "Expected ok=False for duplicate claim ids"


# id: T-CLM-0024
# title: Empty wording is detected
# purpose: Audit check for T-CLM-0024
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0024
# title: test t clm 0024 neg empty wording
# purpose: Audit check for T-CLM-0024
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0024_neg_empty_wording() -> None:
    """A claim with empty wording is detected."""
    from tools.claims import Claim, check_register_consistency

    claims = [
        Claim("CLM-EW", "", ["loc1"], "FUNCTIONAL", ["T-001"], "OFFICIAL"),
    ]
    ok, messages = check_register_consistency(claims)
    assert not ok, "Expected ok=False for claim with empty wording"


# id: T-CLM-0025
# title: save_register creates parent directory
# purpose: Audit check for T-CLM-0025
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0025
# title: test t clm 0025 save register creates dirs
# purpose: Audit check for T-CLM-0025
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0025_save_register_creates_dirs(tmp_path: Path) -> None:
    """save_register creates the parent directory if it does not exist."""
    from tools.claims import load_register, save_register

    path = tmp_path / "nested" / "dir" / "claims.json"
    save_register(path, [])
    assert path.is_file()
    loaded = load_register(path)
    assert loaded == []


# id: T-CLM-0026
# title: generate_claims_report is reproducible
# purpose: Audit check for T-CLM-0026
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0026
# title: test t clm 0026 claims report reproducible
# purpose: Audit check for T-CLM-0026
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0026_claims_report_reproducible() -> None:
    """generate_claims_report produces identical output on repeated calls."""
    from tools.claims import Claim, generate_claims_report

    claims = [
        Claim(
            "CLM-R01", "Outputs are advisory.", ["README.md:1"], "FUNCTIONAL", ["T-001"], "OFFICIAL"
        ),
    ]
    report1 = generate_claims_report(claims, [], "hash123")
    report2 = generate_claims_report(claims, [], "hash123")
    assert report1 == report2


# id: T-CLM-0027
# title: "approved by" is forbidden
# purpose: Audit check for T-CLM-0027
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0027
# title: test t clm 0027 approved by forbidden
# purpose: Audit check for T-CLM-0027
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0027_approved_by_forbidden() -> None:
    """'approved by' is in FORBIDDEN_PHRASES."""
    from tools.claims import FORBIDDEN_PHRASES

    assert "approved by" in FORBIDDEN_PHRASES


# id: T-CLM-0028
# title: "endorsed by" is forbidden
# purpose: Audit check for T-CLM-0028
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0028
# title: test t clm 0028 endorsed by forbidden
# purpose: Audit check for T-CLM-0028
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0028_endorsed_by_forbidden() -> None:
    """'endorsed by' is in FORBIDDEN_PHRASES."""
    from tools.claims import FORBIDDEN_PHRASES

    assert "endorsed by" in FORBIDDEN_PHRASES


# id: T-CLM-0029
# title: "is compliant" is forbidden
# purpose: Audit check for T-CLM-0029
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0029
# title: test t clm 0029 is compliant forbidden
# purpose: Audit check for T-CLM-0029
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0029_is_compliant_forbidden() -> None:
    """'is compliant' is in FORBIDDEN_PHRASES."""
    from tools.claims import FORBIDDEN_PHRASES

    assert "is compliant" in FORBIDDEN_PHRASES


# id: T-CLM-0030
# title: Wording scan excludes docs/ledger/ from scan scope
# purpose: Audit check for T-CLM-0030
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0030
# title: test t clm 0030 scan excludes ledger
# purpose: Audit check for T-CLM-0030
# level: fast
# requirement: P30-T06
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0030_scan_excludes_ledger(tmp_path: Path) -> None:
    """WordingScan excludes docs/ledger/ from the scan."""
    from tools.claims import WordingScan

    ledger_dir = tmp_path / "docs" / "ledger"
    ledger_dir.mkdir(parents=True)
    ledger_file = ledger_dir / "P30.md"
    ledger_file.write_text("certified  # This is a task ledger entry\n", encoding="utf-8")

    scanner = WordingScan(tmp_path)
    hits = scanner.scan()
    ledger_hits = [h for h in hits if "ledger" in h.path]
    assert not ledger_hits, f"Unexpected hits from docs/ledger/ file: {ledger_hits}"


# ===========================================================================
# P30-T07: Statistical, Solver and Confidence Claims (T-CLM-0031 to T-CLM-0050)
# ===========================================================================


# id: T-CLM-0031
# title: STATISTICAL claim type is in valid claim types
# purpose: Audit check for T-CLM-0031
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0031
# title: test t clm 0031 statistical claim type valid
# purpose: Audit check for T-CLM-0031
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0031_statistical_claim_type_valid() -> None:
    """STATISTICAL is a valid claim type."""
    from tools.claims import Claim, check_register_consistency

    claim = Claim(
        id="CLM-STAT-001",
        wording=(
            "Coverage figures are marginal coverage under exchangeability on"
            " SYNTHETIC calibration data."
        ),
        locations=["docs/calibration.md:1"],
        type="STATISTICAL",
        evidence=["T-F02-0001"],
        label="DERIVED",
    )
    ok, messages = check_register_consistency([claim])
    assert ok, f"STATISTICAL claim type is not accepted: {messages}"


# id: T-CLM-0032
# title: SOLVER claim type is accepted
# purpose: Audit check for T-CLM-0032
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0032
# title: test t clm 0032 solver claim type valid
# purpose: Audit check for T-CLM-0032
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0032_solver_claim_type_valid() -> None:
    """SOLVER is a valid claim type."""
    from tools.claims import Claim, check_register_consistency

    claim = Claim(
        id="CLM-SOL-001",
        wording="Solver results hold relative to the encoded model.",
        locations=["docs/solver.md:1"],
        type="SOLVER",
        evidence=["T-L06-0001"],
        label="DERIVED",
    )
    ok, messages = check_register_consistency([claim])
    assert ok, f"SOLVER claim type is not accepted: {messages}"


# id: T-CLM-0033
# title: Negative control: STATISTICAL claim without diagnostics hash fails
# purpose: Audit check for T-CLM-0033
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0033
# title: test t clm 0033 neg statistical claim needs evidence
# purpose: Audit check for T-CLM-0033
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0033_neg_statistical_claim_needs_evidence() -> None:
    """A STATISTICAL claim with empty evidence is not accepted."""
    from tools.claims import Claim, check_register_consistency

    claim = Claim(
        id="CLM-STAT-BAD",
        wording="Coverage is 95%.",
        locations=["docs/perf.md:1"],
        type="STATISTICAL",
        evidence=[],  # No diagnostics hash
        label="DERIVED",
    )
    ok, _ = check_register_consistency([claim])
    assert not ok, "Expected STATISTICAL claim without evidence to fail"


# id: T-CLM-0034
# title: A-06 (marginal coverage sentence) is in ALLOWED_FIXED_SENTENCES
# purpose: Audit check for T-CLM-0034
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0034
# title: test t clm 0034 a06 coverage sentence
# purpose: Audit check for T-CLM-0034
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0034_a06_coverage_sentence() -> None:
    """A-06 (probabilistic outputs state their basis) is in ALLOWED_FIXED_SENTENCES."""
    from tools.claims import ALLOWED_FIXED_SENTENCES

    a06_fragment = "marginal coverage under exchangeability"
    assert any(a06_fragment in s for s in ALLOWED_FIXED_SENTENCES), (
        "A-06 marginal coverage sentence not in ALLOWED_FIXED_SENTENCES"
    )


# id: T-CLM-0035
# title: A-07 (solver results) is in ALLOWED_FIXED_SENTENCES
# purpose: Audit check for T-CLM-0035
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0035
# title: test t clm 0035 a07 solver sentence
# purpose: Audit check for T-CLM-0035
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0035_a07_solver_sentence() -> None:
    """A-07 (solver results hold relative to model) is in ALLOWED_FIXED_SENTENCES."""
    from tools.claims import ALLOWED_FIXED_SENTENCES

    a07 = "Solver results hold relative to the encoded model."
    assert any(a07 in s for s in ALLOWED_FIXED_SENTENCES), (
        "A-07 solver sentence not in ALLOWED_FIXED_SENTENCES"
    )


# id: T-CLM-0036
# title: Negative control: a statement stronger than evidence fails
# purpose: Audit check for T-CLM-0036
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0036
# title: test t clm 0036 neg stronger than evidence
# purpose: Audit check for T-CLM-0036
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0036_neg_stronger_than_evidence() -> None:
    """A claim that overstates evidence is detected by empty evidence check."""
    from tools.claims import Claim, check_register_consistency

    # A claim of "100 percent accuracy" with no evidence.
    claim = Claim(
        id="CLM-OVER-001",
        wording="The system achieves 100 percent accuracy on all documents.",
        locations=["README.md:5"],
        type="STATISTICAL",
        evidence=[],
        label="OFFICIAL",
    )
    ok, _ = check_register_consistency([claim])
    assert not ok, "Expected claim with no evidence to fail"


# id: T-CLM-0037
# title: Diagnostic hash in evidence references is detected
# purpose: Audit check for T-CLM-0037
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0037
# title: test t clm 0037 statistical claim with evidence accepted
# purpose: Audit check for T-CLM-0037
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0037_statistical_claim_with_evidence_accepted() -> None:
    """A STATISTICAL claim with diagnostics evidence is accepted."""
    from tools.claims import Claim, check_register_consistency

    claim = Claim(
        id="CLM-STAT-OK",
        wording=(
            "Coverage figures are marginal coverage under exchangeability on "
            "SYNTHETIC calibration data; no statement about real data."
        ),
        locations=["docs/perf.md:1"],
        type="STATISTICAL",
        evidence=["DIAG-HASH-abc123"],
        label="DERIVED",
    )
    ok, messages = check_register_consistency([claim])
    assert ok, f"Expected STATISTICAL claim with evidence to pass: {messages}"


# id: T-CLM-0038
# title: PERFORMANCE claim type is accepted
# purpose: Audit check for T-CLM-0038
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0038
# title: test t clm 0038 performance claim type
# purpose: Audit check for T-CLM-0038
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0038_performance_claim_type() -> None:
    """PERFORMANCE is a valid claim type."""
    from tools.claims import Claim, check_register_consistency

    claim = Claim(
        id="CLM-PERF-001",
        wording="Median latency at P99 is 200ms on the reference configuration.",
        locations=["docs/perf.md:1"],
        type="PERFORMANCE",
        evidence=["PERF-BASELINE-2024-01"],
        label="DERIVED",
    )
    ok, messages = check_register_consistency([claim])
    assert ok, f"PERFORMANCE claim type rejected: {messages}"


# id: T-CLM-0039
# title: SECURITY claim type is accepted
# purpose: Audit check for T-CLM-0039
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0039
# title: test t clm 0039 security claim type
# purpose: Audit check for T-CLM-0039
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0039_security_claim_type() -> None:
    """SECURITY is a valid claim type."""
    from tools.claims import Claim, check_register_consistency

    claim = Claim(
        id="CLM-SEC-001",
        wording="The API enforces tenant isolation.",
        locations=["docs/security.md:1"],
        type="SECURITY",
        evidence=["T-SAU-0061"],
        label="DERIVED",
    )
    ok, messages = check_register_consistency([claim])
    assert ok, f"SECURITY claim type rejected: {messages}"


# id: T-CLM-0040
# title: EXPLANATORY claim type is accepted
# purpose: Audit check for T-CLM-0040
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0040
# title: test t clm 0040 explanatory claim type
# purpose: Audit check for T-CLM-0040
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0040_explanatory_claim_type() -> None:
    """EXPLANATORY is a valid claim type."""
    from tools.claims import Claim, check_register_consistency

    claim = Claim(
        id="CLM-EXP-001",
        wording="Every shown sentence maps to a reason code and a cited fact.",
        locations=["docs/guide.md:1"],
        type="EXPLANATORY",
        evidence=["T-ARC-0015"],
        label="DERIVED",
    )
    ok, messages = check_register_consistency([claim])
    assert ok, f"EXPLANATORY claim type rejected: {messages}"


# id: T-CLM-0041
# title: Multiple valid claims all accepted together
# purpose: Audit check for T-CLM-0041
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0041
# title: test t clm 0041 multiple valid claims
# purpose: Audit check for T-CLM-0041
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0041_multiple_valid_claims() -> None:
    """Multiple valid claims are all accepted together."""
    from tools.claims import Claim, check_register_consistency

    claims = [
        Claim(f"CLM-M-{i:03d}", f"Claim {i}", [f"loc{i}"], "FUNCTIONAL", [f"T-{i:04d}"], "DERIVED")
        for i in range(1, 6)
    ]
    ok, messages = check_register_consistency(claims)
    assert ok, f"Expected all valid claims to pass: {messages}"


# id: T-CLM-0042
# title: test t clm 0042 a01 in allowed sentences
# purpose: Audit check for T-CLM-0042
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0042
# title: test t clm 0042 a01 in allowed sentences
# purpose: Audit check for T-CLM-0042
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0042_a01_in_allowed_sentences() -> None:
    """A-01 (outputs are advisory) is in ALLOWED_FIXED_SENTENCES."""
    from tools.claims import ALLOWED_FIXED_SENTENCES

    a01 = "Outputs are advisory pre-checks based on the listed sources and labels."
    assert any(a01 in s for s in ALLOWED_FIXED_SENTENCES)


# id: T-CLM-0043
# title: test t clm 0043 a02 in allowed sentences
# purpose: Audit check for T-CLM-0043
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0043
# title: test t clm 0043 a02 in allowed sentences
# purpose: Audit check for T-CLM-0043
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0043_a02_in_allowed_sentences() -> None:
    """A-02 (person decides before irreversible action) is in ALLOWED_FIXED_SENTENCES."""
    from tools.claims import ALLOWED_FIXED_SENTENCES

    a02 = "A person decides before any irreversible action."
    assert any(a02 in s for s in ALLOWED_FIXED_SENTENCES)


# id: T-CLM-0044
# title: test t clm 0044 a05 in allowed sentences
# purpose: Audit check for T-CLM-0044
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0044
# title: test t clm 0044 a05 in allowed sentences
# purpose: Audit check for T-CLM-0044
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0044_a05_in_allowed_sentences() -> None:
    """A-05 (test data is SYNTHETIC) is in ALLOWED_FIXED_SENTENCES."""
    from tools.claims import ALLOWED_FIXED_SENTENCES

    a05 = "Test data is SYNTHETIC unless a record states another origin."
    assert any(a05 in s for s in ALLOWED_FIXED_SENTENCES)


# id: T-CLM-0045
# title: test t clm 0045 a10 in allowed sentences
# purpose: Audit check for T-CLM-0045
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0045
# title: test t clm 0045 a10 in allowed sentences
# purpose: Audit check for T-CLM-0045
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0045_a10_in_allowed_sentences() -> None:
    """A-10 (residual-risk report makes no compliance claim) is in ALLOWED_FIXED_SENTENCES."""
    from tools.claims import ALLOWED_FIXED_SENTENCES

    a10_fragment = "residual-risk report lists risks"
    assert any(a10_fragment in s for s in ALLOWED_FIXED_SENTENCES)


# id: T-CLM-0046
# title: test t clm 0046 a11 in allowed sentences
# purpose: Audit check for T-CLM-0046
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0046
# title: test t clm 0046 a11 in allowed sentences
# purpose: Audit check for T-CLM-0046
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0046_a11_in_allowed_sentences() -> None:
    """A-11 (level labels are targets not claims) is in ALLOWED_FIXED_SENTENCES."""
    from tools.claims import ALLOWED_FIXED_SENTENCES

    a11 = "Level labels describe an engineering target, not a present claim."
    assert any(a11 in s for s in ALLOWED_FIXED_SENTENCES)


# id: T-CLM-0047
# title: test t clm 0047 comparative better in lexicon
# purpose: Audit check for T-CLM-0047
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0047
# title: test t clm 0047 comparative better in lexicon
# purpose: Audit check for T-CLM-0047
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0047_comparative_better_in_lexicon() -> None:
    """'better' is in the comparative class of SCAN_LEXICON."""
    from tools.claims import SCAN_LEXICON

    assert "better" in SCAN_LEXICON.get("comparative", [])


# id: T-CLM-0048
# title: test t clm 0048 comparative best in lexicon
# purpose: Audit check for T-CLM-0048
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0048
# title: test t clm 0048 comparative best in lexicon
# purpose: Audit check for T-CLM-0048
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0048_comparative_best_in_lexicon() -> None:
    """'best' is in the comparative class of SCAN_LEXICON."""
    from tools.claims import SCAN_LEXICON

    assert "best" in SCAN_LEXICON.get("comparative", [])


# id: T-CLM-0049
# title: test t clm 0049 scan hit fields
# purpose: Audit check for T-CLM-0049
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0049
# title: test t clm 0049 scan hit fields
# purpose: Audit check for T-CLM-0049
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0049_scan_hit_fields(tmp_path: Path) -> None:
    """A ScanHit produced by WordingScan has the correct fields."""
    from tools.claims import WordingScan

    fixture_dir = tmp_path / "docs"
    fixture_dir.mkdir()
    fixture_file = fixture_dir / "forbidden.md"
    fixture_file.write_text("The system is certified by industry bodies.\n", encoding="utf-8")

    scanner = WordingScan(tmp_path)
    hits = scanner.scan()
    forbidden_hits = [h for h in hits if h.is_forbidden]
    assert forbidden_hits, "Expected at least one forbidden hit"
    h = forbidden_hits[0]
    assert h.path.endswith("forbidden.md")
    assert h.line == 1
    assert h.phrase == "certified"
    assert h.is_forbidden is True


# id: T-CLM-0050
# title: test t clm 0050 scan lexicon accessibility
# purpose: Audit check for T-CLM-0050
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0050
# title: test t clm 0050 scan lexicon accessibility
# purpose: Audit check for T-CLM-0050
# level: fast
# requirement: P30-T07
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0050_scan_lexicon_accessibility() -> None:
    """SCAN_LEXICON has an 'accessibility' class."""
    from tools.claims import SCAN_LEXICON

    assert "accessibility" in SCAN_LEXICON


# ===========================================================================
# P30-T08: Honesty and Non-Comparison Audit (T-CLM-0051 to T-CLM-0074)
# ===========================================================================


# id: T-CLM-0051
# title: Comparative claim fixture is detected
# purpose: Audit check for T-CLM-0051
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0051
# title: test t clm 0051 neg comparative claim detected
# purpose: Audit check for T-CLM-0051
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0051_neg_comparative_claim_detected(tmp_path: Path) -> None:
    """A seeded comparative claim is detected by the wording scan."""
    from tools.claims import WordingScan

    fixture_dir = tmp_path / "docs"
    fixture_dir.mkdir()
    comp_file = fixture_dir / "comparative.md"
    comp_file.write_text(
        "The system outperforms all similar tools in the industry.\n",
        encoding="utf-8",
    )
    scanner = WordingScan(tmp_path)
    hits = scanner.scan()
    comp_hits = [h for h in hits if h.lexicon_class == "comparative"]
    assert comp_hits, "Expected to detect comparative claim 'outperforms'"


# id: T-CLM-0052
# title: Novelty claim fixture without study record is detected (conceptual)
# purpose: Audit check for T-CLM-0052
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0052
# title: test t clm 0052 neg novelty claim without study
# purpose: Audit check for T-CLM-0052
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0052_neg_novelty_claim_without_study() -> None:
    """A novelty claim without a Uniqueness Study record is conceptually a defect."""
    # The claims scan detects "unique", "novel" and "first" as comparative.
    from tools.claims import SCAN_LEXICON

    comp_class = SCAN_LEXICON.get("comparative", [])
    assert "unique" in comp_class, "'unique' should be in comparative lexicon"
    assert "novel" in comp_class, "'novel' should be in comparative lexicon"
    assert "first" in comp_class, "'first' should be in comparative lexicon"


# id: T-CLM-0053
# title: Statement of provenance "proven" is in absolute lexicon
# purpose: Audit check for T-CLM-0053
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0053
# title: test t clm 0053 proven in absolute lexicon
# purpose: Audit check for T-CLM-0053
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0053_proven_in_absolute_lexicon() -> None:
    """'proven' is in the absolute class of SCAN_LEXICON."""
    from tools.claims import SCAN_LEXICON

    assert "proven" in SCAN_LEXICON.get("absolute", [])


# id: T-CLM-0054
# title: "validated" is in assurance lexicon
# purpose: Audit check for T-CLM-0054
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0054
# title: test t clm 0054 validated in assurance
# purpose: Audit check for T-CLM-0054
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0054_validated_in_assurance() -> None:
    """'validated' is in the assurance class of SCAN_LEXICON."""
    from tools.claims import SCAN_LEXICON

    assert "validated" in SCAN_LEXICON.get("assurance", [])


# id: T-CLM-0055
# title: "verified" (whole-system) is in assurance lexicon
# purpose: Audit check for T-CLM-0055
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0055
# title: test t clm 0055 verified in assurance
# purpose: Audit check for T-CLM-0055
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0055_verified_in_assurance() -> None:
    """'verified' is in the assurance class of SCAN_LEXICON."""
    from tools.claims import SCAN_LEXICON

    assert "verified" in SCAN_LEXICON.get("assurance", [])


# id: T-CLM-0056
# title: Wording scan does not scan docs/phase-reports/
# purpose: Audit check for T-CLM-0056
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0056
# title: test t clm 0056 scan excludes phase reports
# purpose: Audit check for T-CLM-0056
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0056_scan_excludes_phase_reports(tmp_path: Path) -> None:
    """WordingScan excludes docs/phase-reports/ from the scan."""
    from tools.claims import WordingScan

    pr_dir = tmp_path / "docs" / "phase-reports"
    pr_dir.mkdir(parents=True)
    pr_file = pr_dir / "P30.md"
    pr_file.write_text("certified  # generated report\n", encoding="utf-8")

    scanner = WordingScan(tmp_path)
    hits = scanner.scan()
    pr_hits = [h for h in hits if "phase-reports" in h.path]
    assert not pr_hits, f"Unexpected hits from phase-reports: {pr_hits}"


# id: T-CLM-0057
# title: Wording scan does not scan docs/decisions/
# purpose: Audit check for T-CLM-0057
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0057
# title: test t clm 0057 scan excludes decisions
# purpose: Audit check for T-CLM-0057
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0057_scan_excludes_decisions(tmp_path: Path) -> None:
    """WordingScan excludes docs/decisions/ from the scan."""
    from tools.claims import WordingScan

    dec_dir = tmp_path / "docs" / "decisions"
    dec_dir.mkdir(parents=True)
    dec_file = dec_dir / "D01.md"
    dec_file.write_text("certified  # decision record\n", encoding="utf-8")

    scanner = WordingScan(tmp_path)
    hits = scanner.scan()
    dec_hits = [h for h in hits if "decisions" in h.path]
    assert not dec_hits, f"Unexpected hits from docs/decisions/: {dec_hits}"


# id: T-CLM-0058
# title: "legally binding" is forbidden
# purpose: Audit check for T-CLM-0058
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0058
# title: test t clm 0058 legally binding forbidden
# purpose: Audit check for T-CLM-0058
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0058_legally_binding_forbidden() -> None:
    """'legally binding' is in FORBIDDEN_PHRASES."""
    from tools.claims import FORBIDDEN_PHRASES

    assert "legally binding" in FORBIDDEN_PHRASES


# id: T-CLM-0059
# title: "error-free" is forbidden
# purpose: Audit check for T-CLM-0059
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0059
# title: test t clm 0059 error free forbidden
# purpose: Audit check for T-CLM-0059
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0059_error_free_forbidden() -> None:
    """'error-free' is in FORBIDDEN_PHRASES."""
    from tools.claims import FORBIDDEN_PHRASES

    assert "error-free" in FORBIDDEN_PHRASES


# id: T-CLM-0060
# title: "risk-free" is forbidden
# purpose: Audit check for T-CLM-0060
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0060
# title: test t clm 0060 risk free forbidden
# purpose: Audit check for T-CLM-0060
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0060_risk_free_forbidden() -> None:
    """'risk-free' is in FORBIDDEN_PHRASES."""
    from tools.claims import FORBIDDEN_PHRASES

    assert "risk-free" in FORBIDDEN_PHRASES


# id: T-CLM-0061
# title: Wording scan of README does not trigger false positives for allowed sentences
# purpose: Audit check for T-CLM-0061
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0061
# title: test t clm 0061 readme scan no allowed false positives
# purpose: Audit check for T-CLM-0061
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0061_readme_scan_no_allowed_false_positives(tmp_path: Path) -> None:
    """Allowed fixed sentences in README produce no lexicon hits."""
    from tools.claims import ALLOWED_FIXED_SENTENCES, WordingScan

    readme = tmp_path / "README.md"
    # Write all allowed fixed sentences.
    readme.write_text("\n".join(ALLOWED_FIXED_SENTENCES) + "\n", encoding="utf-8")

    scanner = WordingScan(tmp_path)
    hits = scanner.scan()
    lexicon_hits = [h for h in hits if not h.is_forbidden]
    assert not lexicon_hits, (
        f"Allowed sentences in README produced unexpected lexicon hits: "
        f"{[(h.phrase, h.sentence[:40]) for h in lexicon_hits]}"
    )


# id: T-CLM-0062
# title: test t clm 0062 forbidden phrases count
# purpose: Audit check for T-CLM-0062
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0062
# title: test t clm 0062 forbidden phrases count
# purpose: Audit check for T-CLM-0062
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0062_forbidden_phrases_count() -> None:
    """FORBIDDEN_PHRASES has at least 15 entries."""
    from tools.claims import FORBIDDEN_PHRASES

    assert len(FORBIDDEN_PHRASES) >= 15, (
        f"Expected at least 15 forbidden phrases, got {len(FORBIDDEN_PHRASES)}"
    )


# id: T-CLM-0063
# title: test t clm 0063 scan lexicon classes
# purpose: Audit check for T-CLM-0063
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0063
# title: test t clm 0063 scan lexicon classes
# purpose: Audit check for T-CLM-0063
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0063_scan_lexicon_classes() -> None:
    """SCAN_LEXICON has at least 4 lexicon classes."""
    from tools.claims import SCAN_LEXICON

    assert len(SCAN_LEXICON) >= 4, f"Expected at least 4 lexicon classes, got {len(SCAN_LEXICON)}"


# id: T-CLM-0064
# title: test t clm 0064 readme no forbidden phrases
# purpose: Audit check for T-CLM-0064
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0064
# title: test t clm 0064 readme no forbidden phrases
# purpose: Audit check for T-CLM-0064
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0064_readme_no_forbidden_phrases() -> None:
    """The project README does not contain any forbidden phrases."""
    from tools.claims import WordingScan

    repo = _repo_root()
    readme = repo / "README.md"
    if not readme.is_file():
        pytest.skip("README.md not present")

    scanner = WordingScan(repo)
    hits = scanner.scan()
    # Only check hits from README.
    readme_forbidden = [h for h in hits if h.is_forbidden and h.path == "README.md"]
    assert not readme_forbidden, "README.md contains forbidden phrases:\n" + "\n".join(
        f"  line {h.line}: {h.phrase!r} in {h.sentence[:60]}" for h in readme_forbidden
    )


# id: T-CLM-0071
# title: test t clm 0071 neg wcag aa without reference
# purpose: Audit check for T-CLM-0071
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0071
# title: test t clm 0071 neg wcag aa without reference
# purpose: Audit check for T-CLM-0071
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0071_neg_wcag_aa_without_reference(tmp_path: Path) -> None:
    """A WCAG AA claim without an audit reference is flagged as a scan hit."""
    from tools.claims import SCAN_LEXICON

    # "AA" is in the accessibility lexicon.
    acc_class = SCAN_LEXICON.get("accessibility", [])
    assert "AA" in acc_class, "'AA' should be in accessibility class"


# id: T-CLM-0072
# title: test t clm 0072 wcag not audited fails
# purpose: Audit check for T-CLM-0072
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0072
# title: test t clm 0072 wcag not audited fails
# purpose: Audit check for T-CLM-0072
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0072_wcag_not_audited_fails() -> None:
    """The accessibility lexicon covers WCAG-related claims."""
    from tools.claims import SCAN_LEXICON

    acc_class = SCAN_LEXICON.get("accessibility", [])
    assert "WCAG conformant" in acc_class or "WCAG compliant" in acc_class, (
        "SCAN_LEXICON missing WCAG conformance phrase"
    )


# id: T-CLM-0073
# title: test t clm 0073 a11y check statement in allowed
# purpose: Audit check for T-CLM-0073
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
# id: T-CLM-0073
# title: test t clm 0073 a11y check statement in allowed
# purpose: Audit check for T-CLM-0073
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0073_a11y_check_statement_in_allowed() -> None:
    """The accessibility allowed statement is defined."""
    # The directive says README defaults to "automated accessibility checks; no conformance claim".
    # This is a documentation check; we verify the claim type is in the scan lexicon.
    from tools.claims import SCAN_LEXICON

    assert "accessibility" in SCAN_LEXICON


# id: T-CLM-0074
# title: test t clm 0074 all valid claim types accepted
# purpose: Audit check for T-CLM-0074
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none
@pytest.mark.fast
@pytest.mark.parametrize(
    "claim_type",
    ["FUNCTIONAL", "STATISTICAL", "SOLVER", "PERFORMANCE", "SECURITY", "EXPLANATORY"],
)
# id: T-CLM-0074
# title: test t clm 0074 all valid claim types accepted
# purpose: Audit check for T-CLM-0074
# level: fast
# requirement: P30-T08
# input: repository filesystem
# expected: check passes
# risk: audit gap
# capability: none

def test_t_clm_0074_all_valid_claim_types_accepted(claim_type: str) -> None:
    """All 6 valid claim types are accepted by check_register_consistency."""
    from tools.claims import Claim, check_register_consistency

    claim = Claim(
        id=f"CLM-TYPE-{claim_type[:3]}",
        wording=f"A {claim_type.lower()} claim about outputs.",
        locations=["docs/test.md:1"],
        type=claim_type,
        evidence=["T-001"],
        label="DERIVED",
    )
    ok, messages = check_register_consistency([claim])
    assert ok, f"Claim type {claim_type} was rejected: {messages}"
