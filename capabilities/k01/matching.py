"""Deterministic matching against versioned, registered screening lists."""

from __future__ import annotations

import unicodedata
from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from enum import StrEnum
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from kernel.hashing import domain_hash
from kernel.lib.text import comparison_form
from kernel.types.label import LABELS, is_allow_eligible

type Token = Annotated[str, StringConstraints(min_length=1, max_length=512)]
type Ratio = Annotated[float, Field(ge=0, le=1)]
type Code = Annotated[str, StringConstraints(pattern=r"^[0-9]{2,12}$")]
type Digest = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]


class EntryType(StrEnum):
    PERSON = "PERSON"
    ENTITY = "ENTITY"
    VESSEL = "VESSEL"
    COUNTRY = "COUNTRY"
    GOODS = "GOODS_CONTROL"


class Channel(StrEnum):
    IDENTIFIER = "IDENTIFIER"
    NAME = "NAME"
    COUNTRY = "COUNTRY"
    GOODS = "GOODS"
    OWNERSHIP = "OWNERSHIP"


class Record(BaseModel):  # type: ignore[explicit-any]
    model_config = ConfigDict(extra="forbid", frozen=True)


class Parameter(Record):  # type: ignore[explicit-any]
    key: Token
    minimum: Decimal


class Entry(Record):  # type: ignore[explicit-any]
    entry_id: Token
    version_hash: Digest
    kind: EntryType
    source_id: Token
    programme: Token
    listed: date
    delisted: date | None = None
    names: tuple[Token, ...] = ()
    aliases: tuple[Token, ...] = ()
    identifiers: tuple[Token, ...] = ()
    countries: tuple[Token, ...] = ()
    code_start: Code | None = None
    code_end: Code | None = None
    descriptions: tuple[Token, ...] = ()
    parameters: tuple[Parameter, ...] = ()

    @model_validator(mode="after")
    def validate_entry(self) -> Self:
        if self.delisted is not None and self.delisted <= self.listed:
            raise ValueError("invalid listing period")
        if self.kind == EntryType.COUNTRY:
            if not self.countries:
                raise ValueError("country entries require country codes")
        elif self.kind == EntryType.GOODS:
            if (self.code_start is None) != (self.code_end is None):
                raise ValueError("goods ranges require both bounds")
            if (
                self.code_start is not None
                and self.code_end is not None
                and (len(self.code_start) != len(self.code_end) or self.code_start > self.code_end)
            ):
                raise ValueError("invalid goods range")
            if not (self.code_start or self.descriptions or self.parameters):
                raise ValueError("goods entries require a control condition")
            if len({parameter.key for parameter in self.parameters}) != len(self.parameters):
                raise ValueError("duplicate goods parameters")
        elif not (self.names or self.aliases or self.identifiers):
            raise ValueError("party entries require a name or identifier")
        return self

    def active(self, at: date) -> bool:
        return self.listed <= at and (self.delisted is None or at < self.delisted)


class ListPack(Record):  # type: ignore[explicit-any]
    pack_id: Token
    version: Token
    source_id: Token
    label: Token
    published: date
    freshness_limit_days: Annotated[int, Field(ge=1)] = 7
    max_age_months: Annotated[int, Field(ge=1)] = 1
    entries: tuple[Entry, ...]

    @model_validator(mode="after")
    def validate_pack(self) -> Self:
        if self.label not in LABELS:
            raise ValueError("invalid list label")
        if len({entry.entry_id for entry in self.entries}) != len(self.entries):
            raise ValueError("duplicate list entry identifiers")
        if any(entry.source_id != self.source_id for entry in self.entries):
            raise ValueError("inconsistent list sources")
        return self

    def fresh(self, at: date) -> bool:
        return timedelta() <= at - self.published <= timedelta(days=self.freshness_limit_days)

    def commitment(self) -> str:
        payload = self.model_dump(mode="json")
        payload["entries"] = sorted(payload["entries"], key=lambda row: row["entry_id"])
        return domain_hash("ctc/payload/v1", payload)


class Transliteration(Record):  # type: ignore[explicit-any]
    letter: Annotated[str, StringConstraints(min_length=1, max_length=1)]
    options: Annotated[tuple[Token, ...], Field(min_length=1, max_length=16)]

    @model_validator(mode="after")
    def validate_options(self) -> Self:
        if len(set(self.options)) != len(self.options):
            raise ValueError("duplicate transliteration options")
        return self


class Measurement(Record):  # type: ignore[explicit-any]
    script: Token
    corpus_id: Token
    corpus_hash: Digest
    event_id: Token
    label: Token
    profile_version: Token
    true_positive: Annotated[int, Field(ge=0)]
    false_positive: Annotated[int, Field(ge=0)]
    false_negative: Annotated[int, Field(ge=0)]

    @property
    def recall(self) -> float:
        total = self.true_positive + self.false_negative
        return self.true_positive / total if total else 0.0

    @property
    def precision(self) -> float:
        total = self.true_positive + self.false_positive
        return self.true_positive / total if total else 0.0


class ListRequirement(Record):  # type: ignore[explicit-any]
    pack_id: Token
    route_countries: tuple[Token, ...] = ()
    goods_categories: tuple[Token, ...] = ()


class Profile(Record):  # type: ignore[explicit-any]
    profile_id: Token
    version: Token
    calibration_hash: Digest
    max_variants: Annotated[int, Field(ge=1, le=128)] = 8
    lower: Ratio = 0.85
    upper: Ratio = 0.95
    containment_floor: Ratio = 0.90
    jaro_weight: Ratio = 0.70
    recall_target: Ratio = 0.99
    precision_target: Ratio = 0.80
    require_ownership: bool = False
    required_lists: tuple[Token, ...] = ()
    conditional_lists: tuple[ListRequirement, ...] = ()
    transliterations: tuple[Transliteration, ...] = ()
    legal_suffixes: tuple[Token, ...] = ("llc", "ltd", "limited", "inc", "corp")
    measurements: tuple[Measurement, ...] = ()

    @model_validator(mode="after")
    def validate_profile(self) -> Self:
        if not 0 < self.lower <= self.containment_floor < self.upper <= 1:
            raise ValueError("invalid screening bands")
        letters = [row.letter for row in self.transliterations]
        if len(set(letters)) != len(letters):
            raise ValueError("duplicate transliteration mapping")
        return self

    def lists_for(self, countries: frozenset[str], categories: frozenset[str]) -> tuple[str, ...]:
        required = set(self.required_lists)
        required.update(
            rule.pack_id
            for rule in self.conditional_lists
            if (not rule.route_countries or countries.intersection(rule.route_countries))
            and (not rule.goods_categories or categories.intersection(rule.goods_categories))
        )
        return tuple(sorted(required))

    def recall_proven(self, script: str, *, synthetic: bool) -> bool:
        return any(
            item.script == script
            and item.profile_version == self.version
            and (is_allow_eligible(item.label) or synthetic and item.label == "SYNTHETIC")
            and item.recall >= self.recall_target
            for item in self.measurements
        )


@dataclass(frozen=True, slots=True)
class Forms:
    names: tuple[str, ...]
    scripts: frozenset[str]
    truncated: bool
    supported: bool


# The versioned synthetic profile uses these common look-alike skeletons.
_LOOKALIKES = str.maketrans("аеорсхуікмнтвαεορτυχικ", "aeopcxyikmhtbaepotyxik")


def _fold(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", comparison_form(text)).translate(_LOOKALIKES)
    return "".join(
        char
        for char in normalized
        if not unicodedata.category(char).startswith("M") and unicodedata.category(char) != "Cf"
    )


def _tokens(text: str, suffixes: tuple[str, ...]) -> str:
    words = "".join(char if char.isalnum() else " " for char in text).split()
    while len(words) > 1 and words[-1] in suffixes:
        words.pop()
    return " ".join(sorted(words))


def forms(text: str, profile: Profile) -> Forms:
    """Preserve the folded spelling and bound the Cartesian transliteration limit."""
    folded = _fold(text)
    scripts = frozenset(
        unicodedata.name(char, "UNKNOWN").split()[0] for char in folded if char.isalpha()
    )
    base = _tokens(folded, profile.legal_suffixes)
    table = {row.letter: row.options for row in profile.transliterations}
    if "ARABIC" not in scripts:
        return Forms((base,) if base else (), scripts, False, scripts <= {"LATIN"})
    supported = scripts <= {"LATIN", "ARABIC"} and all(
        char in table
        for char in folded
        if char.isalpha() and unicodedata.name(char, "").startswith("ARABIC")
    )
    if not supported:
        return Forms((base,), scripts, False, False)
    variants = [""]
    truncated = False
    for char in folded:
        options = table.get(char, (char,))
        if len(variants) * len(options) > profile.max_variants:
            truncated = True
        variants = [stem + option for stem in variants for option in options][
            : profile.max_variants
        ]
    normalized = tuple(
        dict.fromkeys((base, *(_tokens(variant, profile.legal_suffixes) for variant in variants)))
    )
    return Forms(normalized, scripts, truncated, True)


def identifier(value: str) -> str:
    return "".join(char for char in _fold(value) if char.isalnum())


def _jaro_winkler(left: str, right: str) -> float:
    if left == right:
        return 1.0
    radius = max(0, max(len(left), len(right)) // 2 - 1)
    used: set[int] = set()
    found = []
    for index, char in enumerate(left):
        for other in range(max(0, index - radius), min(len(right), index + radius + 1)):
            if other not in used and char == right[other]:
                used.add(other)
                found.append(char)
                break
    count = len(found)
    if not count:
        return 0.0
    transpositions = sum(a != right[b] for a, b in zip(found, sorted(used), strict=True)) / 2
    jaro = (count / len(left) + count / len(right) + (count - transpositions) / count) / 3
    if jaro < 0.70:
        return jaro
    prefix = next(
        (i for i, (a, b) in enumerate(zip(left[:4], right[:4], strict=False)) if a != b),
        min(4, len(left), len(right)),
    )
    return jaro + 0.1 * prefix * (1 - jaro)


def name_score(left: str, right: str, profile: Profile) -> float:
    if not left or not right:
        return 0.0
    if right < left:
        left, right = right, left
    a, b = set(left.split()), set(right.split())
    dice = 2 * len(a & b) / (len(a) + len(b))
    combined = profile.jaro_weight * _jaro_winkler(left, right) + (1 - profile.jaro_weight) * dice
    floor = profile.containment_floor if a <= b or b <= a else 0.0
    return round(max(combined, floor), 9)


@dataclass(frozen=True, slots=True)
class IndexedEntry:
    entry: Entry
    names: tuple[str, ...]
    truncated: bool
    identifiers: frozenset[str]


@dataclass(frozen=True, slots=True)
class Match:
    entry: Entry
    channel: Channel
    score: float
    corroborated: bool = False
    variant: str | None = None
    missing_parameters: tuple[str, ...] = ()
    exact_identifier: bool = False


class ListIssue(StrEnum):
    UNAVAILABLE = "K01.ABSTAIN.LIST_UNAVAILABLE"
    STALE = "K01.ABSTAIN.LIST_STALE"
    LABEL = "K01.ABSTAIN.LABEL_INSUFFICIENT"


def list_issues(
    required: Iterable[str], packs: Mapping[str, ListPack], at: date, *, synthetic: bool
) -> tuple[tuple[str, ListIssue], ...]:
    issues = []
    keys = tuple(sorted(set(required)))
    if not keys:
        return (("", ListIssue.UNAVAILABLE),)
    for key in keys:
        pack = packs.get(key)
        if pack is None or pack.pack_id != key:
            issues.append((key, ListIssue.UNAVAILABLE))
            continue
        if not pack.fresh(at):
            issues.append((key, ListIssue.STALE))
        if not (is_allow_eligible(pack.label) or synthetic and pack.label == "SYNTHETIC"):
            issues.append((key, ListIssue.LABEL))
    return tuple(issues)


class BlockingIndex:
    """Index each character and identifier of each list entry.

    Every positive name score requires a shared character, including when a
    profile uses a lower band below the usual default.
    """

    def __init__(self, pack: ListPack, profile: Profile) -> None:
        self._pack = pack
        self._profile = profile
        names: dict[str, set[int]] = defaultdict(set)
        identifiers: dict[str, set[int]] = defaultdict(set)
        entries = []
        for index, entry in enumerate(pack.entries):
            entry_forms = tuple(forms(name, profile) for name in entry.names + entry.aliases)
            variants = tuple(sorted({value for form in entry_forms for value in form.names}))
            ids = frozenset(filter(None, map(identifier, entry.identifiers)))
            entries.append(
                IndexedEntry(
                    entry,
                    variants,
                    any(form.truncated or not form.supported for form in entry_forms),
                    ids,
                )
            )
            for char in set("".join(variants)):
                names[char].add(index)
            for key in ids:
                identifiers[key].add(index)
        self.entries = tuple(entries)
        self.names = {key: frozenset(value) for key, value in names.items()}
        self.identifiers = {key: frozenset(value) for key, value in identifiers.items()}

    def matches_inputs(self, pack: ListPack, profile: Profile) -> bool:
        return self._pack == pack and self._profile == profile

    def has_incomplete_names(self, at: date) -> bool:
        return any(entry.truncated and entry.entry.active(at) for entry in self.entries)

    def candidates(self, names: Iterable[str], ids: Iterable[str]) -> tuple[IndexedEntry, ...]:
        matches: set[int] = set()
        for char in set("".join(names)):
            matches.update(self.names.get(char, ()))
        for key in ids:
            matches.update(self.identifiers.get(key, ()))
        return tuple(self.entries[index] for index in sorted(matches))

    def party_matches(
        self,
        name: Forms,
        ids: frozenset[str],
        country: str | None,
        profile: Profile,
        at: date,
        *,
        ownership: bool = False,
    ) -> tuple[Match, ...]:
        matches = []
        for candidate in self.candidates(name.names, ids):
            entry = candidate.entry
            if not entry.active(at):
                continue
            if ids & candidate.identifiers:
                matches.append(
                    Match(
                        entry,
                        Channel.OWNERSHIP if ownership else Channel.IDENTIFIER,
                        1.0,
                        exact_identifier=True,
                    )
                )
                continue
            score, variant = max(
                ((name_score(a, b, profile), b) for a in name.names for b in candidate.names),
                default=(0.0, ""),
            )
            if score >= profile.lower:
                corroborated = country is not None and country in entry.countries
                matches.append(
                    Match(
                        entry,
                        Channel.OWNERSHIP if ownership else Channel.NAME,
                        score,
                        corroborated,
                        variant,
                    )
                )
        return tuple(sorted(matches, key=lambda match: match.entry.entry_id))

    def country_matches(self, country: str, at: date) -> tuple[Match, ...]:
        return tuple(
            Match(indexed.entry, Channel.COUNTRY, 1.0)
            for indexed in sorted(self.entries, key=lambda value: value.entry.entry_id)
            if indexed.entry.kind == EntryType.COUNTRY
            and indexed.entry.active(at)
            and country in indexed.entry.countries
        )

    def goods_matches(
        self, code: str | None, description: str, parameters: Mapping[str, Decimal], at: date
    ) -> tuple[Match, ...]:
        matches = []
        for indexed in sorted(self.entries, key=lambda value: value.entry.entry_id):
            entry = indexed.entry
            if entry.kind == EntryType.GOODS and entry.active(at):
                applies, missing = goods_match(entry, code, description, parameters)
                if applies:
                    matches.append(Match(entry, Channel.GOODS, 1.0, missing_parameters=missing))
        return tuple(matches)


def goods_match(
    entry: Entry, code: str | None, description: str, parameters: Mapping[str, Decimal]
) -> tuple[bool, tuple[str, ...]]:
    """Return whether a rule applies and which decisive verified values are absent."""
    bounds = entry.code_start, entry.code_end
    if code and bounds[0] and bounds[1]:
        prefix = code[: len(bounds[0])]
        code_match = len(prefix) == len(bounds[0]) and bounds[0] <= prefix <= bounds[1]
    else:
        code_match = False
    words = set(_tokens(_fold(description), ()).split())
    description_match = any(
        (candidate := set(_tokens(_fold(term), ()).split())) and candidate <= words
        for term in entry.descriptions
    )
    if not (code_match or description_match or (not bounds[0] and not entry.descriptions)):
        return False, ()
    if any(
        parameter.key in parameters and parameters[parameter.key] < parameter.minimum
        for parameter in entry.parameters
    ):
        return False, ()
    missing = tuple(
        sorted(parameter.key for parameter in entry.parameters if parameter.key not in parameters)
    )
    return True, missing


def measure(
    profile: Profile, record: Measurement, pairs: Iterable[tuple[str, str, bool]]
) -> Measurement:
    """Calculate per-script counts for the named labelled corpus."""
    tp = fp = fn = 0
    for left, right, same in pairs:
        score = max(
            (
                name_score(a, b, profile)
                for a in forms(left, profile).names
                for b in forms(right, profile).names
            ),
            default=0.0,
        )
        if score >= profile.lower:
            tp += int(same)
            fp += int(not same)
        else:
            fn += int(same)
    return record.model_copy(
        update={"true_positive": tp, "false_positive": fp, "false_negative": fn}
    )
