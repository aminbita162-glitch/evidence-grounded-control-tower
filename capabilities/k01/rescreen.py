"""Tenant-bound re-screening and reviewer access over immutable evaluations."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, replace
from datetime import datetime

from capabilities.k01.matching import BlockingIndex, ListPack, Profile, forms
from capabilities.k01.screening import (
    CaseFacts,
    MatchReference,
    MatchStatus,
    ScreeningEvaluation,
    evaluate,
)
from kernel.hashing import domain_hash

_DOMAIN = "ctc/payload/v1"


@dataclass(frozen=True, slots=True)
class CaseScreening:
    tenant_id: str
    case_id: str
    open: bool
    facts: CaseFacts
    current: ScreeningEvaluation
    stale: tuple[ScreeningEvaluation, ...] = ()
    board_new_hit: bool = False


def outdated(case: CaseScreening, list_pack: ListPack) -> bool:
    """An open case with an earlier bound list must leave the live Decision."""
    return case.open and any(
        item.pack_id == list_pack.pack_id
        and (item.version != list_pack.version or item.content_hash != list_pack.commitment())
        for item in case.current.report.lists
    )


@dataclass(frozen=True, slots=True)
class RescreenBatch:
    updated: tuple[CaseScreening, ...]
    pending_case_ids: tuple[str, ...]


def rescreen(
    tenant_id: str,
    cases: Iterable[CaseScreening],
    profile: Profile,
    packs: Mapping[str, ListPack],
    changed: ListPack,
    at: datetime,
    *,
    limit: int = 200,
) -> RescreenBatch:
    """Return the next bounded batch; persisted results leave no retry work."""
    if not 1 <= limit <= 200:
        raise ValueError("re-screening batch limit must be between 1 and 200")
    if packs.get(changed.pack_id) != changed:
        raise ValueError("the activated list is required")
    by_case = {
        case.case_id: case
        for case in cases
        if case.tenant_id == tenant_id and outdated(case, changed)
    }
    ordered = sorted(by_case)
    updated = []
    indexes = {pack_id: BlockingIndex(pack, profile) for pack_id, pack in packs.items()}
    for case_id in ordered[:limit]:
        case = by_case[case_id]
        current = evaluate(case.facts, profile, packs, at, cached_indexes=indexes)
        previous_items = {item.fact_id: item.status for item in case.current.report.items}
        new_hit = any(
            item.status == MatchStatus.HIT and previous_items.get(item.fact_id) == MatchStatus.CLEAR
            for item in current.report.items
        )
        updated.append(
            replace(
                case,
                current=current,
                stale=(*case.stale, case.current),
                board_new_hit=case.board_new_hit or new_hit,
            )
        )
    return RescreenBatch(tuple(updated), tuple(ordered[limit:]))


@dataclass(frozen=True, slots=True)
class ReviewPrincipal:
    tenant_id: str
    reviewer_id: str
    role: str


@dataclass(frozen=True, slots=True)
class Precedent:
    tenant_id: str
    party_commitment: str
    entry_id: str
    entry_version_hash: str


@dataclass(frozen=True, slots=True)
class PanelView:
    tenant_id: str
    case_id: str
    reviewer_id: str
    evaluation_hash: str
    viewed_at: datetime


@dataclass(frozen=True, slots=True)
class ReviewMatch:
    reference: MatchReference
    listed_names: tuple[str, ...]
    programme: str
    prior_review: bool


def party_commitment(tenant_id: str, name: str, profile: Profile) -> str:
    name_forms = forms(name, profile)
    return domain_hash(_DOMAIN, [tenant_id, sorted(name_forms.names)])


def reviewer_panel(
    case: CaseScreening,
    principal: ReviewPrincipal,
    historical_packs: Mapping[tuple[str, str], ListPack],
    profile: Profile,
    precedents: Iterable[Precedent],
    record_view: Callable[[PanelView], None],
    at: datetime,
) -> tuple[ReviewMatch, ...] | None:
    """Resolve list content only after authorization and record every access."""
    if principal.tenant_id != case.tenant_id or principal.role not in {"reviewer", "administrator"}:
        return None
    record_view(
        PanelView(case.tenant_id, case.case_id, principal.reviewer_id, case.current.output_hash, at)
    )
    remembered = {
        (row.party_commitment, row.entry_id, row.entry_version_hash)
        for row in precedents
        if row.tenant_id == case.tenant_id
    }
    queries = {
        person.fact_id: party_commitment(case.tenant_id, person.full_name, profile)
        for party in case.facts.parties
        for person in (party, *(party.owners or ()))
    }
    results = []
    versions = {(row.pack_id, row.version): row.content_hash for row in case.current.report.lists}
    for ref in case.current.references:
        pack = historical_packs.get((ref.pack_id, ref.pack_version))
        if pack is None or pack.commitment() != versions.get((ref.pack_id, ref.pack_version)):
            continue
        entry = next(
            (
                row
                for row in pack.entries
                if (row.entry_id, row.version_hash) == (ref.entry_id, ref.entry_version_hash)
            ),
            None,
        )
        if entry is not None:
            hint = (
                queries.get(ref.fact_id, ""),
                ref.entry_id,
                ref.entry_version_hash,
            ) in remembered
            results.append(ReviewMatch(ref, entry.names, entry.programme, hint))
    return tuple(results)
