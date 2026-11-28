"""Differential, metamorphic and boundary checks of synthetic list matching."""

from __future__ import annotations

import hashlib
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import ValidationError

from capabilities.k01.matching import (
    BlockingIndex,
    Channel,
    Entry,
    EntryType,
    ListIssue,
    ListPack,
    Measurement,
    Profile,
    forms,
    goods_match,
    identifier,
    list_issues,
    measure,
    name_score,
)

pytestmark = pytest.mark.fast
PACKS = Path(__file__).resolve().parents[1] / "packs"
PROFILE = Profile.model_validate_json((PACKS / "profile.json").read_text(encoding="utf-8"))
PACK = ListPack.model_validate_json((PACKS / "screening.json").read_text(encoding="utf-8"))
CONTROLS = ListPack.model_validate_json((PACKS / "controls.json").read_text(encoding="utf-8"))
AT = date(2000, 1, 7)
HASH = "1" * 64


@pytest.mark.parametrize(
    ("left", "right"),
    [
        ("VELAN", "velan"),
        ("Vélan", "velan"),
        ("Dax Velan", "Velan Dax"),
        ("Velan Ltd", "Velan"),
        ("Vеlan", "Velan"),
        ("Ve\u200blan", "Velan"),
        ("\u202aVelan\u202c", "Velan"),
        ("Ｖｅｌａｎ", "Velan"),
        ("  Velan\tDax ", "Velan Dax"),
        ("Velan, Inc.", "Velan"),
        ("سالم", "salm"),
        ("ســالم", "salm"),
    ],
    ids=[f"T-K01-{number:04d}" for number in range(201, 213)],
)
def test_protective_forms_preserve_name_band(left: str, right: str) -> None:
    variants = forms(left, PROFILE).names
    target = forms(right, PROFILE).names[0]
    if max(name_score(variant, target, PROFILE) for variant in variants) != 1.0:
        pytest.fail("screening invariant failed")


@pytest.mark.parametrize("seed", range(10), ids=[f"T-K01-{n:04d}" for n in range(213, 223)])
def test_index_preserves_every_above_band_candidate(seed: int) -> None:
    alphabet = "abcdefxyz"
    names = [
        " ".join(
            alphabet[value % len(alphabet)] * (value // len(alphabet) % 4 + 1)
            for value in values[:3]
        )
        for n in range(30)
        if (values := hashlib.sha256(f"{seed}/{n}".encode()).digest())
    ]
    entries = tuple(
        PACK.entries[0].model_copy(update={"entry_id": f"SYN-{i}", "names": (name,), "aliases": ()})
        for i, name in enumerate(names)
    )
    profile = PROFILE.model_copy(update={"lower": 0.20 if seed % 2 else PROFILE.lower})
    index = BlockingIndex(PACK.model_copy(update={"entries": entries}), profile)
    for name in [*names, "af zz xx", "rr tt qq", "a df", "ax"]:
        query = forms(name, profile)
        actual = {
            match.entry.entry_id
            for match in index.party_matches(query, frozenset(), None, profile, AT)
        }
        expected = {
            entry.entry_id
            for entry in entries
            if name_score(query.names[0], forms(entry.names[0], profile).names[0], profile)
            >= profile.lower
        }
        if actual != expected:
            pytest.fail("screening invariant failed")


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        ("velan", "velan", 1.0),
        ("velan", "dax velan", 0.9),
        ("velan", "xyz", 0.0),
        ("martha", "marhta", 0.672777778),
        ("", "velan", 0.0),
    ],
    ids=[f"T-K01-{n:04d}" for n in range(223, 228)],
)
def test_versioned_scoring_golden(left: str, right: str, expected: float) -> None:
    if name_score(left, right, PROFILE) != expected:
        pytest.fail("screening invariant failed")
    if name_score(right, left, PROFILE) != expected:
        pytest.fail("screening invariant failed")


@pytest.mark.parametrize(
    ("days", "expected"),
    [(0, True), (7, True), (8, False), (-1, False)],
    ids=[f"T-K01-{n:04d}" for n in range(228, 232)],
)
def test_freshness_independent_of_registry_month_limit(days: int, expected: bool) -> None:
    pack = PACK.model_copy(update={"max_age_months": 12})
    at = pack.published + timedelta(days=days)
    if pack.fresh(at) is not expected:
        pytest.fail("screening invariant failed")
    if list_issues((pack.pack_id,), {pack.pack_id: pack}, at, synthetic=True) != (
        () if expected else ((pack.pack_id, ListIssue.STALE),)
    ):
        pytest.fail("screening invariant failed")


@pytest.mark.parametrize(
    ("variant", "expected"),
    [("SYN-７１２", Channel.IDENTIFIER), ("Velan", Channel.NAME), ("owner", Channel.OWNERSHIP)],
    ids=["T-K01-0232", "T-K01-0233", "T-K01-0234"],
)
def test_party_channels(variant: str, expected: Channel) -> None:
    names = forms("Velan" if variant == "owner" else variant, PROFILE)
    ids = frozenset({identifier(variant)}) if expected == Channel.IDENTIFIER else frozenset()
    matches = BlockingIndex(PACK, PROFILE).party_matches(
        names, ids, "XZ", PROFILE, AT, ownership=variant == "owner"
    )
    if matches[0].channel != expected:
        pytest.fail("screening invariant failed")
    if matches[0].score != 1:
        pytest.fail("screening invariant failed")
    if matches[0].exact_identifier is not (expected == Channel.IDENTIFIER):
        pytest.fail("screening invariant failed")


def test_T_K01_0235_listing_and_delisting_boundaries() -> None:
    entry = PACK.entries[2].model_copy(update={"delisted": AT})
    pack = PACK.model_copy(update={"entries": (entry,)})
    index = BlockingIndex(pack, PROFILE)
    if index.country_matches("XQ", entry.listed - timedelta(days=1)):
        pytest.fail("screening invariant failed")
    if index.country_matches("XQ", entry.listed)[0].channel != Channel.COUNTRY:
        pytest.fail("screening invariant failed")
    if index.country_matches("XQ", AT):
        pytest.fail("screening invariant failed")


def test_T_K01_0236_goods_require_verified_parameters_or_a_registered_list() -> None:
    required = PROFILE.lists_for(frozenset(), frozenset({"SYN-CONTROLLED"}))
    if list_issues(required, {PACK.pack_id: PACK}, AT, synthetic=True) != (
        (CONTROLS.pack_id, ListIssue.UNAVAILABLE),
    ):
        pytest.fail("screening invariant failed")
    entry = CONTROLS.entries[0]
    if goods_match(entry, "990000", "", {}) != (True, ("synthetic_rating",)):
        pytest.fail("screening invariant failed")
    if goods_match(entry, "990900", "", {"synthetic_rating": Decimal(5)}) != (True, ()):
        pytest.fail("screening invariant failed")
    if goods_match(entry, "990000", "", {"synthetic_rating": Decimal(4)}) != (False, ()):
        pytest.fail("screening invariant failed")
    if goods_match(entry, "990", "", {}) != (False, ()):
        pytest.fail("screening invariant failed")
    if goods_match(entry, None, "SYNTHETIC PROBE", {}) != (True, ("synthetic_rating",)):
        pytest.fail("screening invariant failed")
    if (
        BlockingIndex(CONTROLS, PROFILE).goods_matches("990000", "", {}, AT)[0].channel
        != Channel.GOODS
    ):
        pytest.fail("screening invariant failed")


def test_T_K01_0237_measurement_and_variant_recall() -> None:
    record = Measurement(
        script="ARABIC",
        corpus_id="SYN-MATCH-QUALITY",
        corpus_hash=HASH,
        event_id="SYN-MEASURE-1",
        label="SYNTHETIC",
        profile_version=PROFILE.version,
        true_positive=0,
        false_positive=0,
        false_negative=0,
    )
    corpus = (("سالم", "salm", True), ("سالم", "selm", True), ("سالم", "qz", False))
    small = PROFILE.model_copy(update={"max_variants": 1})
    if not (forms("سالم", small).truncated):
        pytest.fail("screening invariant failed")
    if not (set(forms("سالم", small).names) <= set(forms("سالم", PROFILE).names)):
        pytest.fail("screening invariant failed")
    weak, strong = measure(small, record, corpus), measure(PROFILE, record, corpus)
    if weak.recall != 0.5:
        pytest.fail("screening invariant failed")
    if not (strong.recall == 1.0 and strong.precision >= PROFILE.precision_target):
        pytest.fail("screening invariant failed")
    if PROFILE.recall_proven("ARABIC", synthetic=True):
        pytest.fail("screening invariant failed")
    verified = PROFILE.model_copy(update={"measurements": (strong,)})
    if not (verified.recall_proven("ARABIC", synthetic=True)):
        pytest.fail("screening invariant failed")
    if verified.recall_proven("ARABIC", synthetic=False):
        pytest.fail("screening invariant failed")
    if verified.recall_proven("LATIN", synthetic=True):
        pytest.fail("screening invariant failed")


def test_T_K01_0238_added_alias_never_reduces_matched_score() -> None:
    entry = PACK.entries[0]
    before = BlockingIndex(PACK, PROFILE)
    changed = entry.model_copy(update={"aliases": (*entry.aliases, "Velan Rax")})
    after = BlockingIndex(
        PACK.model_copy(update={"entries": (changed, *PACK.entries[1:])}), PROFILE
    )
    query = forms("Velan Rax", PROFILE)
    if not (
        before.party_matches(query, frozenset(), "XZ", PROFILE, AT)[0].score
        <= (after.party_matches(query, frozenset(), "XZ", PROFILE, AT)[0].score)
    ):
        pytest.fail("screening invariant failed")
    if after.party_matches(query, frozenset(), "XZ", PROFILE, AT)[0].score != 1:
        pytest.fail("screening invariant failed")


def test_T_K01_0239_malformed_pack_is_rejected() -> None:
    data = PACK.model_dump()
    with pytest.raises(ValidationError, match="duplicate list entry"):
        ListPack.model_validate({**data, "entries": [data["entries"][0]] * 2})
    with pytest.raises(ValidationError, match="party entries require"):
        Entry.model_validate(
            {
                "entry_id": "SYN",
                "version_hash": HASH,
                "kind": EntryType.ENTITY,
                "source_id": "SYN-K01-PACKS",
                "programme": "SYN",
                "listed": AT,
            }
        )


def test_T_K01_0240_synthetic_list_cannot_clear_real_case() -> None:
    if list_issues((PACK.pack_id,), {PACK.pack_id: PACK}, AT, synthetic=False) != (
        (PACK.pack_id, ListIssue.LABEL),
    ):
        pytest.fail("screening invariant failed")
    if list_issues((PACK.pack_id,), {PACK.pack_id: PACK}, AT, synthetic=True):
        pytest.fail("screening invariant failed")
    if forms("東京", PROFILE).supported:
        pytest.fail("screening invariant failed")
