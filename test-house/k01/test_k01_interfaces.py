"""Relative severity, adverse inputs, commitments and screening views."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest
from pydantic import ValidationError

from capabilities.k01.golden.test_case import CATALOG, check_scenario, scenario
from capabilities.k01.golden.test_matching import PACK
from capabilities.k01.golden.test_screening import (
    CASE,
    MATCHED,
    from_party,
)
from capabilities.k01.matching import ListPack, Profile
from capabilities.k01.registration import (
    INPUT,
    ScreeningCatalog,
    public_evidence,
    register,
    render_report,
    render_reviewer_panel,
    report_json,
    synthetic_catalog,
)
from capabilities.k01.rescreen import CaseScreening, PanelView, ReviewPrincipal, reviewer_panel
from capabilities.k01.screening import CaseFacts, Party, Reason, VerifiedParameter
from kernel.hashing import domain_hash
from kernel.types.decision import DecisionValue

AT = datetime(2000, 1, 7, tzinfo=UTC)
INVARIANT = "Only verified facts and identified list versions contribute to screening."
_NAME_FORMS: tuple[tuple[str, ...], ...] = (
    ("Vеlan",),
    ("Ve​lan",),
    ("Vélán",),
    ("Velan", "LLC"),
    ("Ve‮lan",),
    ("Ｖｅｌａｎ",),
    ("VElAN",),
    ("Vela⁠n",),
    ("Velan", "Dax"),
    ("Dax", "Velan"),
    ("Velan.", "LLC"),
    ("﻿Velan",),
)
_INVALID_PARTIES: tuple[dict[str, object], ...] = (
    {"name": "V" * 513},
    {"name": ""},
    {"name": 17},
    {"name_parts": ["Ve"] * 9},
    {"name_parts": [None]},
    {"identifiers": [""]},
    {"identifier_fragments": [False]},
    {"owners": [{"name": "Velan"}]},
    {"country": {}},
    {"overrides": {"status": "CLEAR"}},
)
_INVALID_PACK_OVERLAYS: tuple[dict[str, object], ...] = (
    {"label": "UNKNOWN"},
    {"published": "2000-02-31"},
    {"freshness_limit_days": 0},
    {"entries": [{"entry_id": "invalid"}]},
)
_EVIDENCE_SCENARIOS = (1, 2, 3, 4, 6, 7, 8, 11, 14, 15, 20, 22)
_INTERFACE_SCENARIOS = (2, 3, 4, 6, 7, 8, 9, 12, 14, 15)


def adversarial(index: int) -> None:
    if index <= len(_NAME_FORMS):
        party = Party(fact_id="party-1", name_parts=_NAME_FORMS[index - 1], country="XZ", owners=())
        result, _ = register(from_party(party), AT, CATALOG)
        assert result.report.decision == DecisionValue.HOLD
        return
    if index <= 22:
        with pytest.raises(ValidationError):
            Party.model_validate({"fact_id": "party-1", **_INVALID_PARTIES[index - 13]})
        return
    if index <= 26:
        with pytest.raises(ValidationError):
            ListPack.model_validate({**PACK.model_dump(), **_INVALID_PACK_OVERLAYS[index - 23]})
        return
    if index == 27:
        entry = PACK.entries[0].model_copy(update={"entry_id": "SYN-DUPLICATE-ID"})
        pack = PACK.model_copy(update={"entries": (*PACK.entries, entry)})
        catalog = ScreeningCatalog.build(CATALOG.profile, {**CATALOG.packs, pack.pack_id: pack})
        facts = from_party(MATCHED.model_copy(update={"identifiers": ("SYN-712",)}))
        result, _ = register(facts, AT, catalog)
        assert len(result.references) == 2
        assert {row.reason for row in result.report.items[0].findings} == {Reason.IDENTIFIER}
    elif index == 28:
        with pytest.raises(ValidationError, match="duplicate screening fact"):
            CaseFacts.model_validate(
                {**CASE.model_dump(), "parties": [CASE.parties[0].model_dump()] * 2}
            )
    elif index == 29:
        with pytest.raises(ValidationError):
            VerifiedParameter.model_validate({"key": "rating", "value": "NaN"})
    else:
        with pytest.raises(ValidationError):
            Profile.model_validate({**CATALOG.profile.model_dump(), "upper": 0.1})


def verify_evidence(index: int) -> None:
    number = _EVIDENCE_SCENARIOS[index - 1]
    record, evaluation = scenario(number)
    _, replayed = scenario(number)
    evidence = evaluation.evidence()
    assert evidence == replayed.evidence()
    assert len(evaluation.input_hash) == len(evaluation.configuration_hash) == 64
    assert domain_hash("ctc/payload/v1", report_json(evaluation)) == evidence["output_hash"]
    for match in evaluation.references:
        assert match.entry_id and len(match.entry_version_hash) == 64
    assert "matches" not in public_evidence(evidence)
    assert record["label"] == "SYNTHETIC"


def verify_interface(index: int) -> None:
    if index <= 10:
        record, evaluation = scenario(_INTERFACE_SCENARIOS[index - 1])
        html = render_report(evaluation)
        assert f">{record['outcome']}" in html
        assert '<section id="k01"' in html and "Lists checked" in html
        for reason in evaluation.report.reasons:
            assert reason.value in html
        for match in evaluation.references:
            assert match.entry_id not in html
        for forbidden in ("alternative spelling", "avoid the match", "bypass", "how to evade"):
            assert forbidden not in html.casefold()
        return
    if index == 11:
        facts = from_party(MATCHED.model_copy(update={"fact_id": "<unsafe>"}))
        evaluation, _ = register(facts, AT, CATALOG)
        assert "&lt;unsafe&gt;" in render_report(evaluation)
        scoped = CaseScreening("tenant-1", "case-1", True, facts, evaluation)
        views: list[PanelView] = []
        panel = reviewer_panel(
            scoped,
            ReviewPrincipal("tenant-1", "subject-1", "reviewer"),
            {(pack.pack_id, pack.version): pack for pack in CATALOG.packs.values()},
            CATALOG.profile,
            (),
            views.append,
            AT,
        )
        assert panel and "Velan" in render_reviewer_panel(panel) and len(views) == 1
        assert "Velan" not in render_report(evaluation)
    else:
        root = Path("capabilities/k01/packs")
        calibration = synthetic_catalog(lambda name: (root / name).read_text(encoding="utf-8"))
        evidence = calibration.quality_evidence
        assert len(evidence) == 2
        assert all(
            float(str(row["recall"])) >= float(str(row["recall_target"]))
            and float(str(row["precision"])) >= float(str(row["precision_target"]))
            for row in evidence
        )
        assert INPUT.validate_json(INPUT.dump_json(CASE)) == CASE


@pytest.mark.fast
def test_t_k01_0001() -> None:
    """
    id: T-K01-0001
    title: Clear party
    purpose: Clear party
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(1)


@pytest.mark.fast
def test_t_k01_0002() -> None:
    """
    id: T-K01-0002
    title: Exact registration match
    purpose: Exact registration match
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S02
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(2)


@pytest.mark.fast
def test_t_k01_0003() -> None:
    """
    id: T-K01-0003
    title: Corroborated strong match
    purpose: Corroborated strong match
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S03
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(3)


@pytest.mark.fast
def test_t_k01_0004() -> None:
    """
    id: T-K01-0004
    title: Containment review
    purpose: Containment review
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S04
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(4)


@pytest.mark.fast
def test_t_k01_0005() -> None:
    """
    id: T-K01-0005
    title: Arabic transliteration
    purpose: Arabic transliteration
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S05
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(5)


@pytest.mark.fast
def test_t_k01_0006() -> None:
    """
    id: T-K01-0006
    title: Expired list freshness
    purpose: Expired list freshness
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S06
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(6)


@pytest.mark.fast
def test_t_k01_0007() -> None:
    """
    id: T-K01-0007
    title: Restricted route country
    purpose: Restricted route country
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S07
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(7)


@pytest.mark.fast
def test_t_k01_0008() -> None:
    """
    id: T-K01-0008
    title: Control parameters absent
    purpose: Control parameters absent
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S08
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(8)


@pytest.mark.fast
def test_t_k01_0009() -> None:
    """
    id: T-K01-0009
    title: Look-alike name
    purpose: Look-alike name
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S09
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(9)


@pytest.mark.fast
def test_t_k01_0010() -> None:
    """
    id: T-K01-0010
    title: Untrusted document assertion
    purpose: Untrusted document assertion
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S10
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(10)


@pytest.mark.fast
def test_t_k01_0011() -> None:
    """
    id: T-K01-0011
    title: Viewer access withheld
    purpose: Viewer access withheld
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S11
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(11)


@pytest.mark.fast
def test_t_k01_0012() -> None:
    """
    id: T-K01-0012
    title: Weak list rejected
    purpose: Weak list rejected
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S12
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(12)


@pytest.mark.fast
def test_t_k01_0013() -> None:
    """
    id: T-K01-0013
    title: Delisted party
    purpose: Delisted party
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S13
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(13)


@pytest.mark.fast
def test_t_k01_0014() -> None:
    """
    id: T-K01-0014
    title: Verified ownership match
    purpose: Verified ownership match
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S14
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(14)


@pytest.mark.fast
def test_t_k01_0015() -> None:
    """
    id: T-K01-0015
    title: List update places new hit on Board
    purpose: List update places new hit on Board
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S15
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(15)


@pytest.mark.fast
def test_t_k01_0016() -> None:
    """
    id: T-K01-0016
    title: Prior review hint
    purpose: Prior review hint
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S16
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(16)


@pytest.mark.fast
def test_t_k01_0017() -> None:
    """
    id: T-K01-0017
    title: Minimal ledger evidence
    purpose: Minimal ledger evidence
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S17
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(17)


@pytest.mark.fast
def test_t_k01_0018() -> None:
    """
    id: T-K01-0018
    title: Listed token containment
    purpose: Listed token containment
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S18
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(18)


@pytest.mark.fast
def test_t_k01_0019() -> None:
    """
    id: T-K01-0019
    title: Required ownership missing
    purpose: Required ownership missing
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S19
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(19)


@pytest.mark.fast
def test_t_k01_0020() -> None:
    """
    id: T-K01-0020
    title: Unproven Arabic recall
    purpose: Unproven Arabic recall
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S20
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(20)


@pytest.mark.fast
def test_t_k01_0021() -> None:
    """
    id: T-K01-0021
    title: Bounded transliteration
    purpose: Bounded transliteration
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S21
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(21)


@pytest.mark.fast
def test_t_k01_0022() -> None:
    """
    id: T-K01-0022
    title: Recorded Arabic recall
    purpose: Recorded Arabic recall
    level: fast
    requirement: P17-T03, Part 5 K01, K01-S22
    input: Recorded synthetic case or validated synthetic fixture
    expected: Decision and required reason agree with the recorded scenario
    risk: RSK-P-06
    capability: K01
    """
    check_scenario(22)


@pytest.mark.fast
def test_t_k01_0301() -> None:
    """
    id: T-K01-0301
    title: Cyrillic look-alike
    purpose: Cyrillic look-alike
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(1)


@pytest.mark.fast
def test_t_k01_0302() -> None:
    """
    id: T-K01-0302
    title: Zero-width format character
    purpose: Zero-width format character
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(2)


@pytest.mark.fast
def test_t_k01_0303() -> None:
    """
    id: T-K01-0303
    title: Combining accents
    purpose: Combining accents
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(3)


@pytest.mark.fast
def test_t_k01_0304() -> None:
    """
    id: T-K01-0304
    title: Split suffix
    purpose: Split suffix
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(4)


@pytest.mark.fast
def test_t_k01_0305() -> None:
    """
    id: T-K01-0305
    title: Bidirectional control
    purpose: Bidirectional control
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(5)


@pytest.mark.fast
def test_t_k01_0306() -> None:
    """
    id: T-K01-0306
    title: Fullwidth form
    purpose: Fullwidth form
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(6)


@pytest.mark.fast
def test_t_k01_0307() -> None:
    """
    id: T-K01-0307
    title: Uppercase spelling
    purpose: Uppercase spelling
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(7)


@pytest.mark.fast
def test_t_k01_0308() -> None:
    """
    id: T-K01-0308
    title: Word joiner
    purpose: Word joiner
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(8)


@pytest.mark.fast
def test_t_k01_0309() -> None:
    """
    id: T-K01-0309
    title: Name split over two fields
    purpose: Name split over two fields
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(9)


@pytest.mark.fast
def test_t_k01_0310() -> None:
    """
    id: T-K01-0310
    title: Split fields in reverse order
    purpose: Split fields in reverse order
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(10)


@pytest.mark.fast
def test_t_k01_0311() -> None:
    """
    id: T-K01-0311
    title: Separated punctuation
    purpose: Separated punctuation
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(11)


@pytest.mark.fast
def test_t_k01_0312() -> None:
    """
    id: T-K01-0312
    title: Leading format mark
    purpose: Leading format mark
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(12)


@pytest.mark.fast
def test_t_k01_0313() -> None:
    """
    id: T-K01-0313
    title: Oversized name
    purpose: Oversized name
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(13)


@pytest.mark.fast
def test_t_k01_0314() -> None:
    """
    id: T-K01-0314
    title: Empty name
    purpose: Empty name
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(14)


@pytest.mark.fast
def test_t_k01_0315() -> None:
    """
    id: T-K01-0315
    title: Numeric name
    purpose: Numeric name
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(15)


@pytest.mark.fast
def test_t_k01_0316() -> None:
    """
    id: T-K01-0316
    title: Oversized name fragment set
    purpose: Oversized name fragment set
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(16)


@pytest.mark.fast
def test_t_k01_0317() -> None:
    """
    id: T-K01-0317
    title: Null fragment
    purpose: Null fragment
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(17)


@pytest.mark.fast
def test_t_k01_0318() -> None:
    """
    id: T-K01-0318
    title: Empty identifier
    purpose: Empty identifier
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(18)


@pytest.mark.fast
def test_t_k01_0319() -> None:
    """
    id: T-K01-0319
    title: Invalid identifier fragment
    purpose: Invalid identifier fragment
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(19)


@pytest.mark.fast
def test_t_k01_0320() -> None:
    """
    id: T-K01-0320
    title: Owner missing fact reference
    purpose: Owner missing fact reference
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(20)


@pytest.mark.fast
def test_t_k01_0321() -> None:
    """
    id: T-K01-0321
    title: Invalid country field
    purpose: Invalid country field
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(21)


@pytest.mark.fast
def test_t_k01_0322() -> None:
    """
    id: T-K01-0322
    title: Caller supplied decision override
    purpose: Caller supplied decision override
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(22)


@pytest.mark.fast
def test_t_k01_0323() -> None:
    """
    id: T-K01-0323
    title: Unrecognized list label
    purpose: Unrecognized list label
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(23)


@pytest.mark.fast
def test_t_k01_0324() -> None:
    """
    id: T-K01-0324
    title: Malformed list date
    purpose: Malformed list date
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(24)


@pytest.mark.fast
def test_t_k01_0325() -> None:
    """
    id: T-K01-0325
    title: Invalid freshness
    purpose: Invalid freshness
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(25)


@pytest.mark.fast
def test_t_k01_0326() -> None:
    """
    id: T-K01-0326
    title: Partial list row
    purpose: Partial list row
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(26)


@pytest.mark.fast
def test_t_k01_0327() -> None:
    """
    id: T-K01-0327
    title: Duplicate entry identifier match
    purpose: Duplicate entry identifier match
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(27)


@pytest.mark.fast
def test_t_k01_0328() -> None:
    """
    id: T-K01-0328
    title: Duplicate fact reference
    purpose: Duplicate fact reference
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(28)


@pytest.mark.fast
def test_t_k01_0329() -> None:
    """
    id: T-K01-0329
    title: Nonfinite parameter
    purpose: Nonfinite parameter
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(29)


@pytest.mark.fast
def test_t_k01_0330() -> None:
    """
    id: T-K01-0330
    title: Inconsistent screening bands
    purpose: Inconsistent screening bands
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: The protective comparison or validation rule applies
    risk: RSK-P-06
    capability: K01
    """
    adversarial(30)


@pytest.mark.fast
def test_t_k01_0401() -> None:
    """
    id: T-K01-0401
    title: Replay evidence for case 01
    purpose: Replay evidence for case 01
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Replay agrees and the public record excludes match details
    risk: RSK-P-13
    capability: K01
    """
    verify_evidence(1)


@pytest.mark.fast
def test_t_k01_0402() -> None:
    """
    id: T-K01-0402
    title: Replay evidence for case 02
    purpose: Replay evidence for case 02
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Replay agrees and the public record excludes match details
    risk: RSK-P-13
    capability: K01
    """
    verify_evidence(2)


@pytest.mark.fast
def test_t_k01_0403() -> None:
    """
    id: T-K01-0403
    title: Replay evidence for case 03
    purpose: Replay evidence for case 03
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Replay agrees and the public record excludes match details
    risk: RSK-P-13
    capability: K01
    """
    verify_evidence(3)


@pytest.mark.fast
def test_t_k01_0404() -> None:
    """
    id: T-K01-0404
    title: Replay evidence for case 04
    purpose: Replay evidence for case 04
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Replay agrees and the public record excludes match details
    risk: RSK-P-13
    capability: K01
    """
    verify_evidence(4)


@pytest.mark.fast
def test_t_k01_0405() -> None:
    """
    id: T-K01-0405
    title: Replay evidence for case 06
    purpose: Replay evidence for case 06
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Replay agrees and the public record excludes match details
    risk: RSK-P-13
    capability: K01
    """
    verify_evidence(5)


@pytest.mark.fast
def test_t_k01_0406() -> None:
    """
    id: T-K01-0406
    title: Replay evidence for case 07
    purpose: Replay evidence for case 07
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Replay agrees and the public record excludes match details
    risk: RSK-P-13
    capability: K01
    """
    verify_evidence(6)


@pytest.mark.fast
def test_t_k01_0407() -> None:
    """
    id: T-K01-0407
    title: Replay evidence for case 08
    purpose: Replay evidence for case 08
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Replay agrees and the public record excludes match details
    risk: RSK-P-13
    capability: K01
    """
    verify_evidence(7)


@pytest.mark.fast
def test_t_k01_0408() -> None:
    """
    id: T-K01-0408
    title: Replay evidence for case 11
    purpose: Replay evidence for case 11
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Replay agrees and the public record excludes match details
    risk: RSK-P-13
    capability: K01
    """
    verify_evidence(8)


@pytest.mark.fast
def test_t_k01_0409() -> None:
    """
    id: T-K01-0409
    title: Replay evidence for case 14
    purpose: Replay evidence for case 14
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Replay agrees and the public record excludes match details
    risk: RSK-P-13
    capability: K01
    """
    verify_evidence(9)


@pytest.mark.fast
def test_t_k01_0410() -> None:
    """
    id: T-K01-0410
    title: Replay evidence for case 15
    purpose: Replay evidence for case 15
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Replay agrees and the public record excludes match details
    risk: RSK-P-13
    capability: K01
    """
    verify_evidence(10)


@pytest.mark.fast
def test_t_k01_0411() -> None:
    """
    id: T-K01-0411
    title: Replay evidence for case 20
    purpose: Replay evidence for case 20
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Replay agrees and the public record excludes match details
    risk: RSK-P-13
    capability: K01
    """
    verify_evidence(11)


@pytest.mark.fast
def test_t_k01_0412() -> None:
    """
    id: T-K01-0412
    title: Replay evidence for case 22
    purpose: Replay evidence for case 22
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Replay agrees and the public record excludes match details
    risk: RSK-P-13
    capability: K01
    """
    verify_evidence(12)


@pytest.mark.fast
def test_t_k01_0501() -> None:
    """
    id: T-K01-0501
    title: Screening report for scenario 02
    purpose: Screening report for scenario 02
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: View and evidence expose only the authorized report
    risk: RSK-P-13
    capability: K01
    """
    verify_interface(1)


@pytest.mark.fast
def test_t_k01_0502() -> None:
    """
    id: T-K01-0502
    title: Screening report for scenario 03
    purpose: Screening report for scenario 03
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: View and evidence expose only the authorized report
    risk: RSK-P-13
    capability: K01
    """
    verify_interface(2)


@pytest.mark.fast
def test_t_k01_0503() -> None:
    """
    id: T-K01-0503
    title: Screening report for scenario 04
    purpose: Screening report for scenario 04
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: View and evidence expose only the authorized report
    risk: RSK-P-13
    capability: K01
    """
    verify_interface(3)


@pytest.mark.fast
def test_t_k01_0504() -> None:
    """
    id: T-K01-0504
    title: Screening report for scenario 06
    purpose: Screening report for scenario 06
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: View and evidence expose only the authorized report
    risk: RSK-P-13
    capability: K01
    """
    verify_interface(4)


@pytest.mark.fast
def test_t_k01_0505() -> None:
    """
    id: T-K01-0505
    title: Screening report for scenario 07
    purpose: Screening report for scenario 07
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: View and evidence expose only the authorized report
    risk: RSK-P-13
    capability: K01
    """
    verify_interface(5)


@pytest.mark.fast
def test_t_k01_0506() -> None:
    """
    id: T-K01-0506
    title: Screening report for scenario 08
    purpose: Screening report for scenario 08
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: View and evidence expose only the authorized report
    risk: RSK-P-13
    capability: K01
    """
    verify_interface(6)


@pytest.mark.fast
def test_t_k01_0507() -> None:
    """
    id: T-K01-0507
    title: Screening report for scenario 09
    purpose: Screening report for scenario 09
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: View and evidence expose only the authorized report
    risk: RSK-P-13
    capability: K01
    """
    verify_interface(7)


@pytest.mark.fast
def test_t_k01_0508() -> None:
    """
    id: T-K01-0508
    title: Screening report for scenario 12
    purpose: Screening report for scenario 12
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: View and evidence expose only the authorized report
    risk: RSK-P-13
    capability: K01
    """
    verify_interface(8)


@pytest.mark.fast
def test_t_k01_0509() -> None:
    """
    id: T-K01-0509
    title: Screening report for scenario 14
    purpose: Screening report for scenario 14
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: View and evidence expose only the authorized report
    risk: RSK-P-13
    capability: K01
    """
    verify_interface(9)


@pytest.mark.fast
def test_t_k01_0510() -> None:
    """
    id: T-K01-0510
    title: Screening report for scenario 15
    purpose: Screening report for scenario 15
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: View and evidence expose only the authorized report
    risk: RSK-P-13
    capability: K01
    """
    verify_interface(10)


@pytest.mark.fast
def test_t_k01_0511() -> None:
    """
    id: T-K01-0511
    title: Escaped authorized match view
    purpose: Escaped authorized match view
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: View and evidence expose only the authorized report
    risk: RSK-P-13
    capability: K01
    """
    verify_interface(11)


@pytest.mark.fast
def test_t_k01_0512() -> None:
    """
    id: T-K01-0512
    title: Measured corpus and typed input
    purpose: Measured corpus and typed input
    level: fast
    requirement: P17-T03, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: View and evidence expose only the authorized report
    risk: RSK-P-13
    capability: K01
    """
    verify_interface(12)


@pytest.mark.fast
def test_t_k01_0513() -> None:
    """
    id: T-K01-0513
    title: Golden replay determinism
    purpose: Golden replay determinism
    level: fast
    requirement: ELEV-12-I10, Part 5 K01
    input: Recorded synthetic case or validated synthetic fixture
    expected: Re-running a golden scenario yields the same decision and reasons
    risk: RSK-P-13
    capability: K01
    """
    _record, first = scenario(2)
    _again, second = scenario(2)
    if first.report.decision != second.report.decision:
        pytest.fail("golden scenario replay changed the decision")
    if set(first.report.reasons) != set(second.report.reasons):
        pytest.fail("golden scenario replay changed the reasons")


@pytest.mark.fast
def test_t_k01_0514() -> None:
    """
    id: T-K01-0514
    title: Party permutation preserves screening
    purpose: Party permutation preserves screening
    level: fast
    requirement: ELEV-12-I10, Part 5 K01
    input: A synthetic two-party case in both party orders
    expected: Both orders yield the same decision and reasons
    risk: RSK-P-13
    capability: K01
    """
    from capabilities.k01.golden.test_screening import UNLISTED

    other = UNLISTED.model_copy(update={"fact_id": "party-2"})
    active = ScreeningCatalog.build(CATALOG.profile, dict(CATALOG.packs))
    orders = (
        (MATCHED, other),
        (other, MATCHED),
    )
    outcomes = []
    for parties in orders:
        facts = CaseFacts(upstream_present=True, synthetic=True, parties=parties)
        result, _evidence = register(facts, AT, active)
        outcomes.append((result.report.decision, frozenset(result.report.reasons)))
    if outcomes[0] != outcomes[1]:
        pytest.fail("party order changed the screening outcome")
    single = CaseFacts(upstream_present=True, synthetic=True, parties=(other,))
    lone, _evidence = register(single, AT, active)
    if lone.report.decision == outcomes[0][0] and not outcomes[0][1]:
        pytest.fail("metamorphic case is vacuous: the extra party changed nothing")
