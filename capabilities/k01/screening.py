"""Screen verified case facts and commit only minimal evidence."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import Annotated, Self

from pydantic import Field, TypeAdapter, model_validator

from capabilities.k01.matching import (
    BlockingIndex,
    Channel,
    Code,
    ListIssue,
    ListPack,
    Match,
    Profile,
    Record,
    Token,
    forms,
    identifier,
    list_issues,
)
from kernel.hashing import domain_hash
from kernel.types.decision import DecisionValue

_DOMAIN = "ctc/payload/v1"


class Reason(StrEnum):
    CLEAR = "K01.OK.CLEAR"
    IDENTIFIER = "K01.HIT.IDENTIFIER"
    NAME_CORROBORATED = "K01.HIT.NAME_CORROBORATED"
    COUNTRY = "K01.HIT.COUNTRY_RESTRICTED"
    GOODS = "K01.HIT.GOODS_CONTROLLED"
    NAME_STRONG = "K01.REVIEW.NAME_ONLY_STRONG"
    NAME_UNCERTAIN = "K01.REVIEW.NAME_UNCERTAIN"
    POSSIBLE_CONTROL = "K01.REVIEW.POSSIBLE_CONTROL"
    VARIANTS_TRUNCATED = "K01.REVIEW.VARIANTS_TRUNCATED"
    RECALL_UNPROVEN = "K01.REVIEW.RECALL_UNPROVEN"
    UNVALIDATED = "K01.REVIEW.UNVALIDATED_CALIBRATION"
    OWNERSHIP_UNSCREENED = "K01.OBS.OWNERSHIP_NOT_SCREENED"
    LIST_UNAVAILABLE = ListIssue.UNAVAILABLE
    LIST_STALE = ListIssue.STALE
    LIST_LABEL = ListIssue.LABEL
    PARTY_MISSING = "K01.ABSTAIN.PARTY_MISSING"
    OWNERSHIP_REQUIRED = "K01.ABSTAIN.OWNERSHIP_REQUIRED"
    UNSUPPORTED = "K01.ABSTAIN.TRANSLITERATION_UNSUPPORTED"
    UPSTREAM = "K01.ABSTAIN.UPSTREAM"

    @property
    def decision(self) -> DecisionValue:
        return {
            "OK": DecisionValue.ALLOW,
            "OBS": DecisionValue.ALLOW,
            "HIT": DecisionValue.HOLD,
            "REVIEW": DecisionValue.ESCALATE,
            "ABSTAIN": DecisionValue.ABSTAIN,
        }[self.value.split(".")[1]]


class MatchStatus(StrEnum):
    CLEAR = "CLEAR"
    REVIEW = "REVIEW"
    HIT = "HIT"
    UNSCREENED = "UNSCREENED"


class Identity(Record):  # type: ignore[explicit-any]
    fact_id: Token
    name: Token | None = None
    name_parts: Annotated[tuple[Token, ...], Field(max_length=8)] = ()
    identifiers: tuple[Token, ...] = ()
    identifier_fragments: tuple[Token, ...] = ()
    country: Token | None = None

    @property
    def full_name(self) -> str:
        return self.name or " ".join(self.name_parts)


class Party(Identity):  # type: ignore[explicit-any]
    owners: tuple[Identity, ...] | None = None


class VerifiedParameter(Record):  # type: ignore[explicit-any]
    key: Token
    value: Decimal


class Goods(Record):  # type: ignore[explicit-any]
    fact_id: Token
    category: Token
    code: Code | None = None
    description: Token | None = None
    parameters: tuple[VerifiedParameter, ...] = ()


class CaseFacts(Record):  # type: ignore[explicit-any]
    upstream_present: bool
    parties: tuple[Party, ...] = ()
    countries: tuple[Token, ...] = ()
    goods: tuple[Goods, ...] = ()
    synthetic: bool = False

    @model_validator(mode="after")
    def validate_fact_keys(self) -> Self:
        identities = [
            person.fact_id for party in self.parties for person in (party, *(party.owners or ()))
        ]
        keys = identities + [good.fact_id for good in self.goods]
        if len(set(keys)) != len(keys):
            raise ValueError("duplicate screening fact reference")
        return self


@dataclass(frozen=True, slots=True)
class ListCoverage:
    pack_id: str
    version: str | None
    content_hash: str | None
    entry_count: int
    active_count: int
    issues: tuple[Reason, ...]


@dataclass(frozen=True, slots=True)
class Finding:
    reason: Reason
    channel: Channel | None = None
    pack_id: str | None = None
    pack_version: str | None = None
    needed_parameters: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Item:
    fact_id: str
    status: MatchStatus
    findings: tuple[Finding, ...]
    ownership_available: bool | None = None
    variants_truncated: bool = False


@dataclass(frozen=True, slots=True)
class MatchReference:
    fact_id: str
    entry_id: str
    entry_version_hash: str
    pack_id: str
    pack_version: str
    score: float
    channel: Channel
    corroborated: bool


@dataclass(frozen=True, slots=True)
class ScreeningReport:
    decision: DecisionValue
    evaluated_at: datetime
    items: tuple[Item, ...]
    lists: tuple[ListCoverage, ...]
    reasons: tuple[Reason, ...]
    synthetic: bool
    calibration_artifact: str
    calibration_hash: str
    calibration_class: str


@dataclass(frozen=True, slots=True)
class ScreeningEvaluation:
    report: ScreeningReport
    references: tuple[MatchReference, ...]
    input_hash: str
    configuration_hash: str
    output_hash: str

    def evidence(self) -> dict[str, object]:
        return {
            "capability_id": "K01",
            "evaluation_time": self.report.evaluated_at.isoformat(),
            "configuration_hash": self.configuration_hash,
            "input_hash": self.input_hash,
            "output_hash": self.output_hash,
            "list_versions": [
                (pack.pack_id, pack.version, pack.content_hash) for pack in self.report.lists
            ],
            "matches": [
                {
                    "fact_id": ref.fact_id,
                    "pack_id": ref.pack_id,
                    "pack_version": ref.pack_version,
                    "entry_id": ref.entry_id,
                    "entry_version_hash": ref.entry_version_hash,
                    "score": ref.score,
                    "channel": ref.channel.value,
                }
                for ref in self.references
            ],
        }


OUTPUT = TypeAdapter(ScreeningReport)


def _match_reason(match: Match, profile: Profile, fragments: frozenset[str]) -> Reason:
    if match.exact_identifier:
        return Reason.IDENTIFIER
    if match.channel == Channel.COUNTRY:
        return Reason.COUNTRY
    if match.channel == Channel.GOODS:
        return Reason.POSSIBLE_CONTROL if match.missing_parameters else Reason.GOODS
    if match.score < profile.upper:
        return Reason.NAME_UNCERTAIN
    corroborated = match.corroborated or any(
        len(fragment) >= 4 and fragment in identifier(value)
        for fragment in fragments
        for value in match.entry.identifiers
    )
    return Reason.NAME_CORROBORATED if corroborated else Reason.NAME_STRONG


def _record_match(
    pack: ListPack,
    fact_id: str,
    match: Match,
    profile: Profile,
    references: list[MatchReference],
    fragments: frozenset[str] = frozenset(),
) -> Finding:
    reason = _match_reason(match, profile, fragments)
    references.append(
        MatchReference(
            fact_id,
            match.entry.entry_id,
            match.entry.version_hash,
            pack.pack_id,
            pack.version,
            match.score,
            match.channel,
            match.corroborated or reason == Reason.NAME_CORROBORATED,
        )
    )
    return Finding(reason, match.channel, pack.pack_id, pack.version, match.missing_parameters)


def _item(
    fact_id: str,
    findings: list[Finding],
    ownership: bool | None = None,
    *,
    truncated: bool = False,
    complete: bool,
) -> Item:
    if any(row.reason.decision == DecisionValue.HOLD for row in findings):
        status = MatchStatus.HIT
    elif any(row.reason.decision == DecisionValue.ESCALATE for row in findings):
        status = MatchStatus.REVIEW
    elif not complete or any(row.reason.decision == DecisionValue.ABSTAIN for row in findings):
        status = MatchStatus.UNSCREENED
    else:
        status = MatchStatus.CLEAR
        findings.append(Finding(Reason.CLEAR))
    return Item(fact_id, status, tuple(findings), ownership, truncated)


def evaluate(
    facts: CaseFacts,
    profile: Profile,
    packs: Mapping[str, ListPack],
    at: datetime,
    *,
    validated_calibration: bool = False,
    cached_indexes: Mapping[str, BlockingIndex] | None = None,
) -> ScreeningEvaluation:
    """Evaluate using the case's verified facts and a trusted pack selection."""
    if at.utcoffset() is None:
        raise ValueError("evaluation time requires a time zone")
    day = at.date()
    required = profile.lists_for(
        frozenset(facts.countries), frozenset(good.category for good in facts.goods)
    )
    issues = list_issues(required, packs, day, synthetic=facts.synthetic)
    coverage = []
    indexes = {}
    for key in required:
        pack = packs.get(key)
        faults = tuple(Reason(issue) for pack_id, issue in issues if pack_id == key)
        coverage.append(
            ListCoverage(
                key,
                pack.version if pack else None,
                pack.commitment() if pack else None,
                len(pack.entries) if pack else 0,
                sum(entry.active(day) for entry in pack.entries) if pack else 0,
                faults,
            )
        )
        if pack and not faults:
            cached = (cached_indexes or {}).get(key)
            if cached is not None and cached.matches_inputs(pack, profile):
                indexes[key] = cached
            else:
                indexes[key] = BlockingIndex(pack, profile)

    references: list[MatchReference] = []
    items = []
    global_reasons = {Reason(issue) for _, issue in issues}
    if not facts.upstream_present:
        global_reasons.add(Reason.UPSTREAM)
    else:
        if not any(party.full_name for party in facts.parties):
            global_reasons.add(Reason.PARTY_MISSING)
        complete = not issues
        for party in sorted(facts.parties, key=lambda value: value.fact_id):
            for person in (party, *sorted(party.owners or (), key=lambda value: value.fact_id)):
                ownership = person is not party
                name = forms(person.full_name, profile)
                ids = frozenset(filter(None, map(identifier, person.identifiers)))
                fragments = frozenset(filter(None, map(identifier, person.identifier_fragments)))
                findings = [
                    _record_match(packs[key], person.fact_id, match, profile, references, fragments)
                    for key, index in indexes.items()
                    for match in index.party_matches(
                        name, ids, person.country, profile, day, ownership=ownership
                    )
                ]
                owner_known = None if ownership else party.owners is not None
                has_hit = any(finding.reason.decision == DecisionValue.HOLD for finding in findings)
                if name.truncated:
                    findings.append(Finding(Reason.VARIANTS_TRUNCATED))
                if not name.supported:
                    findings.append(Finding(Reason.UNSUPPORTED))
                if (
                    not has_hit
                    and any(
                        not profile.recall_proven(script, synthetic=facts.synthetic)
                        for script in name.scripts
                    )
                    and name.supported
                ):
                    findings.append(Finding(Reason.RECALL_UNPROVEN))
                if not name.names:
                    findings.append(Finding(Reason.PARTY_MISSING))
                if owner_known is False:
                    findings.append(Finding(Reason.OWNERSHIP_UNSCREENED))
                    if profile.require_ownership:
                        findings.append(Finding(Reason.OWNERSHIP_REQUIRED))
                if not has_hit and any(
                    index.has_incomplete_names(day) for index in indexes.values()
                ):
                    findings.append(Finding(Reason.VARIANTS_TRUNCATED))
                items.append(
                    _item(
                        person.fact_id,
                        findings,
                        owner_known,
                        truncated=name.truncated,
                        complete=complete,
                    )
                )

        for country in sorted(set(facts.countries)):
            fact_id = domain_hash(_DOMAIN, ["country", country])
            findings = [
                _record_match(packs[key], fact_id, match, profile, references)
                for key, index in indexes.items()
                for match in index.country_matches(country, day)
            ]
            items.append(_item(fact_id, findings, complete=complete))
        for good in sorted(facts.goods, key=lambda value: value.fact_id):
            parameters = {parameter.key: parameter.value for parameter in good.parameters}
            findings = [
                _record_match(packs[key], good.fact_id, match, profile, references)
                for key, index in indexes.items()
                for match in index.goods_matches(good.code, good.description or "", parameters, day)
            ]
            items.append(_item(good.fact_id, findings, complete=complete))

    reasons = global_reasons | {
        row.reason for item in items for row in item.findings if row.reason != Reason.CLEAR
    }
    decision = max((reason.decision for reason in reasons), default=DecisionValue.ALLOW)
    if decision == DecisionValue.ALLOW:
        if not facts.synthetic and not validated_calibration:
            reasons.add(Reason.UNVALIDATED)
            decision = DecisionValue.ESCALATE
            items = [
                _item(
                    item.fact_id,
                    [Finding(Reason.UNVALIDATED)],
                    item.ownership_available,
                    complete=True,
                )
                for item in items
            ]
        else:
            reasons.add(Reason.CLEAR)

    report = ScreeningReport(
        decision,
        at,
        tuple(items),
        tuple(coverage),
        tuple(sorted(reasons)),
        facts.synthetic,
        profile.profile_id,
        profile.calibration_hash,
        "VALIDATED_TENANT" if validated_calibration else "CALIBRATED_SYNTHETIC",
    )
    serialized = OUTPUT.dump_python(report, mode="json")
    return ScreeningEvaluation(
        report,
        tuple(references),
        domain_hash(_DOMAIN, facts.model_dump(mode="json")),
        domain_hash(_DOMAIN, profile.model_dump(mode="json")),
        domain_hash(_DOMAIN, serialized),
    )
