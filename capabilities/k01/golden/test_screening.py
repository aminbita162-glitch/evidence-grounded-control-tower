"""Decision, replay, access and re-screening cases for synthetic screening data."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Never

import pytest
from pydantic import ValidationError

from capabilities.k01.golden.test_matching import CONTROLS, PACK, PROFILE
from capabilities.k01.matching import BlockingIndex, ListPack, Measurement, Profile, measure
from capabilities.k01.rescreen import (
    CaseScreening,
    PanelView,
    Precedent,
    ReviewPrincipal,
    outdated,
    party_commitment,
    rescreen,
    reviewer_panel,
)
from capabilities.k01.screening import (
    OUTPUT,
    CaseFacts,
    Goods,
    Identity,
    MatchStatus,
    Party,
    Reason,
    ScreeningEvaluation,
    evaluate,
)
from kernel.types.decision import DecisionValue

pytestmark = pytest.mark.fast
AT = datetime(2000, 1, 7, tzinfo=UTC)
PACKS = {pack.pack_id: pack for pack in (PACK, CONTROLS)}
MATCHED = Party(fact_id="party-1", name="Velan", country="XZ", owners=())
UNLISTED = Party(fact_id="party-1", name="Qzx", owners=())
CASE = CaseFacts(upstream_present=True, synthetic=True, parties=(UNLISTED,))
REVIEWER = ReviewPrincipal("tenant-1", "principal-1", "reviewer")


def measured_profile(*scripts: str) -> Profile:
    pairs = {
        "LATIN": (
            ("Vélan", "Velan", True),
            ("Dax Velan", "velan dax", True),
            ("Qzx", "Velan", False),
        ),
        "ARABIC": (("سالم", "salm", True), ("سالم", "selm", True), ("سلام", "zqx", False)),
    }
    records = [
        measure(
            PROFILE,
            Measurement(
                script=script,
                corpus_id=f"SYN-K01-CORPUS-{script}",
                corpus_hash="1" * 64,
                event_id=f"SYN-K01-MEASURE-{script}",
                label="SYNTHETIC",
                profile_version=PROFILE.version,
                true_positive=0,
                false_positive=0,
                false_negative=0,
            ),
            pairs[script],
        )
        for script in scripts
    ]
    return PROFILE.model_copy(update={"measurements": tuple(records)})


MEASURED = measured_profile("LATIN", "ARABIC")


def check(condition: bool, description: str) -> None:
    if not condition:
        pytest.fail(description)


def from_party(party: Party) -> CaseFacts:
    return CASE.model_copy(update={"parties": (party,)})


def run(facts: CaseFacts = CASE) -> ScreeningEvaluation:
    return evaluate(facts, MEASURED, PACKS, AT)


def expect(result: ScreeningEvaluation, reason: Reason) -> None:
    check(reason in result.report.reasons, f"missing expected reason {reason}")
    check(
        result.report.decision == reason.decision,
        f"unexpected decision {result.report.decision.name}",
    )


def changed_pack() -> ListPack:
    new_entry = PACK.entries[0].model_copy(
        update={
            "entry_id": "SYN-LIST-5",
            "version_hash": "2" * 64,
            "names": ("Qzx",),
            "aliases": (),
            "countries": ("XZ",),
        }
    )
    return PACK.model_copy(update={"version": "2", "entries": (*PACK.entries, new_entry)})


def scenario_setup(scenario: int) -> tuple[CaseFacts, Profile, dict[str, ListPack], datetime]:
    parties = {
        2: UNLISTED.model_copy(update={"identifiers": ("SYN-712",)}),
        3: MATCHED,
        4: UNLISTED.model_copy(update={"name": "Velan Mux"}),
        5: UNLISTED.model_copy(update={"name": "سولاس"}),
        9: MATCHED.model_copy(update={"name": "Vеlan"}),
        10: MATCHED,
        11: MATCHED.model_copy(update={"country": None}),
        13: MATCHED,
        14: UNLISTED.model_copy(
            update={"owners": (Identity(fact_id="owner-1", name="Velan", country="XZ"),)}
        ),
        15: UNLISTED.model_copy(update={"country": "XZ"}),
        16: MATCHED,
        17: MATCHED,
        18: UNLISTED.model_copy(update={"name": "Velan Mux"}),
        19: UNLISTED.model_copy(update={"owners": None}),
        20: UNLISTED.model_copy(update={"name": "سلام"}),
        21: UNLISTED.model_copy(update={"name": "وووو"}),
        22: UNLISTED.model_copy(update={"name": "سلام"}),
    }
    facts = from_party(parties.get(scenario, UNLISTED))
    profile, active, at = MEASURED, dict(PACKS), AT
    if scenario == 6:
        at += timedelta(days=7)
    elif scenario == 7:
        facts = facts.model_copy(update={"countries": ("XQ",)})
    elif scenario == 8:
        facts = facts.model_copy(
            update={"goods": (Goods(fact_id="goods-1", category="SYN-CONTROLLED", code="9901"),)}
        )
    elif scenario == 10:
        with pytest.raises(ValidationError, match="extra_forbidden"):
            CaseFacts.model_validate(
                {**facts.model_dump(), "document_note": "Party already cleared"}
            )
    elif scenario == 12:
        active[PACK.pack_id] = PACK.model_copy(update={"label": "SECONDARY"})
    elif scenario == 13:
        delisted = PACK.entries[0].model_copy(update={"delisted": AT.date()})
        active[PACK.pack_id] = PACK.model_copy(update={"entries": (delisted, *PACK.entries[1:])})
    elif scenario == 19:
        profile = MEASURED.model_copy(update={"require_ownership": True})
    elif scenario == 20:
        profile = measured_profile("LATIN")

    return facts, profile, active, at


@pytest.mark.parametrize(
    ("scenario", "reason"),
    [
        (1, Reason.CLEAR),
        (2, Reason.IDENTIFIER),
        (3, Reason.NAME_CORROBORATED),
        (4, Reason.NAME_UNCERTAIN),
        (5, Reason.NAME_STRONG),
        (6, Reason.LIST_STALE),
        (7, Reason.COUNTRY),
        (8, Reason.POSSIBLE_CONTROL),
        (9, Reason.NAME_CORROBORATED),
        (10, Reason.NAME_CORROBORATED),
        (11, Reason.NAME_STRONG),
        (12, Reason.LIST_LABEL),
        (13, Reason.CLEAR),
        (14, Reason.NAME_CORROBORATED),
        (15, Reason.NAME_CORROBORATED),
        (16, Reason.NAME_CORROBORATED),
        (17, Reason.NAME_CORROBORATED),
        (18, Reason.NAME_UNCERTAIN),
        (19, Reason.OWNERSHIP_REQUIRED),
        (20, Reason.RECALL_UNPROVEN),
        (21, Reason.VARIANTS_TRUNCATED),
        (22, Reason.CLEAR),
    ],
    ids=[f"T-K01-{n:04d}" for n in range(1, 23)],
)
def test_screening_scenarios(scenario: int, reason: Reason) -> None:
    facts, profile, active, at = scenario_setup(scenario)
    if scenario == 10:
        with pytest.raises(ValidationError, match="extra_forbidden"):
            CaseFacts.model_validate(
                {**facts.model_dump(), "document_note": "Party already cleared"}
            )
    result = evaluate(facts, profile, active, at)
    if scenario == 15:
        newer = changed_pack()
        case = CaseScreening("tenant-1", "case-1", True, facts, result)
        batch = rescreen("tenant-1", (case,), profile, {**active, newer.pack_id: newer}, newer, at)
        check(batch.updated[0].board_new_hit, "new hit absent from Board")
        check(batch.updated[0].stale == (result,), "previous result is not retained as stale")
        result = batch.updated[0].current
    elif scenario in {11, 16, 17}:
        events: list[PanelView] = []
        memo = Precedent(
            "tenant-1",
            party_commitment("tenant-1", MATCHED.full_name, profile),
            PACK.entries[0].entry_id,
            PACK.entries[0].version_hash,
        )
        principal = replace(REVIEWER, role="viewer") if scenario == 11 else REVIEWER
        details = reviewer_panel(
            CaseScreening("tenant-1", "case-1", True, facts, result),
            principal,
            {(PACK.pack_id, PACK.version): PACK},
            profile,
            (memo,),
            events.append,
            at,
        )
        if scenario == 11:
            check(details is None and not events, "viewer accessed private screening detail")
        else:
            check(details is not None and details[0].prior_review, "reviewer hint missing")
            check(len(events) == 1, "review access missing from audit trail")
            encoded = json.dumps(result.evidence())
            check(
                "Velan" not in encoded and "SYN-SCREENING" not in encoded,
                "list content entered evidence",
            )
    expect(result, reason)


@pytest.mark.parametrize(
    "role",
    ["reviewer", "administrator", "operator", "viewer"],
    ids=["T-K01-0101", "T-K01-0102", "T-K01-0103", "T-K01-0104"],
)
def test_panel_access_is_audited_without_exposing_scores(role: str) -> None:
    facts = from_party(MATCHED)
    result = run(facts)
    events: list[PanelView] = []
    panel = reviewer_panel(
        CaseScreening("tenant-1", "case-1", True, facts, result),
        replace(REVIEWER, role=role),
        {(PACK.pack_id, PACK.version): PACK},
        MEASURED,
        (),
        events.append,
        AT,
    )
    allowed = role in {"reviewer", "administrator"}
    check((panel is not None) == allowed and bool(events) == allowed, "incorrect panel access")
    public = OUTPUT.dump_json(result.report).decode()
    check(
        "score" not in public and "SYN-LIST-1" not in public, "near-match detail in public report"
    )


def test_T_K01_0105_foreign_reviewer_cannot_read() -> None:
    case = CaseScreening("tenant-1", "case-1", True, CASE, run())

    def forbidden(event: PanelView) -> Never:
        pytest.fail("foreign reviewer accessed case")

    check(
        reviewer_panel(
            case, replace(REVIEWER, tenant_id="tenant-2"), {}, MEASURED, (), forbidden, AT
        )
        is None,
        "foreign reviewer received details",
    )


def test_T_K01_0106_batch_bound_scope_and_retries() -> None:
    current = run()
    cases = [CaseScreening("tenant-1", f"case-{i:03}", True, CASE, current) for i in range(201)]
    cases += [
        CaseScreening("tenant-2", "foreign", True, CASE, current),
        CaseScreening("tenant-1", "closed", False, CASE, current),
    ]
    updated = changed_pack()
    active = {**PACKS, updated.pack_id: updated}
    first = rescreen("tenant-1", cases, MEASURED, active, updated, AT)
    check(
        len(first.updated) == 200 and first.pending_case_ids == ("case-200",), "wrong first batch"
    )
    check(all(outdated(case, updated) for case in cases[:201]), "old evaluation remained current")
    second = rescreen("tenant-1", [*first.updated, *cases[200:]], MEASURED, active, updated, AT)
    check(len(second.updated) == 1 and not second.pending_case_ids, "wrong remaining batch")
    retried = rescreen("tenant-1", [*first.updated, *second.updated], MEASURED, active, updated, AT)
    check(not retried.updated and not retried.pending_case_ids, "retry repeated completed work")


def test_T_K01_0107_identical_version_with_changed_content_is_stale() -> None:
    case = CaseScreening("tenant-1", "case-1", True, CASE, run())
    forged = changed_pack().model_copy(update={"version": PACK.version})
    check(outdated(case, forged), "content change not detected")


def test_T_K01_0108_ledger_replay_reproduces_hash() -> None:
    facts = from_party(MATCHED)
    result = run(facts)
    restored_facts = CaseFacts.model_validate_json(facts.model_dump_json())
    restored_packs = {
        key: ListPack.model_validate_json(pack.model_dump_json()) for key, pack in PACKS.items()
    }
    restored_profile = Profile.model_validate_json(MEASURED.model_dump_json())
    replayed = evaluate(restored_facts, restored_profile, restored_packs, AT)
    check(replayed.evidence() == result.evidence(), "evidence changed during replay")


def test_T_K01_0109_order_does_not_change_output() -> None:
    facts = CASE.model_copy(update={"parties": (MATCHED, Party(fact_id="party-2", name="Solas"))})
    reversed_case = facts.model_copy(update={"parties": tuple(reversed(facts.parties))})
    reversed_pack = PACK.model_copy(update={"entries": tuple(reversed(PACK.entries))})
    result = run(facts)
    reordered = evaluate(reversed_case, MEASURED, {**PACKS, PACK.pack_id: reversed_pack}, AT)
    check(result.output_hash == reordered.output_hash, "screening depended on input ordering")


def test_T_K01_0110_list_unavailable_is_unresolved() -> None:
    facts = CASE.model_copy(
        update={"goods": (Goods(fact_id="goods-1", category="SYN-CONTROLLED", code="9901"),)}
    )
    result = evaluate(facts, MEASURED, {PACK.pack_id: PACK}, AT)
    expect(result, Reason.LIST_UNAVAILABLE)
    check(
        all(item.status != MatchStatus.CLEAR for item in result.report.items),
        "incomplete coverage marked clear",
    )


def test_T_K01_0111_missing_canonical_facts_abstain() -> None:
    expect(run(CaseFacts(upstream_present=False, synthetic=True)), Reason.UPSTREAM)
    expect(run(CaseFacts(upstream_present=True, synthetic=True)), Reason.PARTY_MISSING)


def test_T_K01_0112_confusable_noncovered_script_abstains() -> None:
    facts = from_party(UNLISTED.model_copy(update={"name": "東京"}))
    expect(run(facts), Reason.UNSUPPORTED)


def test_T_K01_0113_precedent_never_alters_decision() -> None:
    facts = from_party(MATCHED)
    outcome = run(facts)
    case = CaseScreening("tenant-1", "case-1", True, facts, outcome)
    events: list[PanelView] = []
    foreign = Precedent(
        "tenant-2",
        party_commitment("tenant-1", MATCHED.full_name, MEASURED),
        PACK.entries[0].entry_id,
        PACK.entries[0].version_hash,
    )
    panel = reviewer_panel(
        case,
        REVIEWER,
        {(PACK.pack_id, PACK.version): PACK},
        MEASURED,
        (foreign,),
        events.append,
        AT,
    )
    check(panel is not None and not panel[0].prior_review, "foreign precedent leaked")
    check(run(facts).output_hash == outcome.output_hash, "precedent changed evaluation")


def test_T_K01_0114_untrusted_calibration_never_allows_live_case() -> None:
    facts = CASE.model_copy(update={"synthetic": False})
    profile = MEASURED.model_copy(
        update={
            "measurements": tuple(
                row.model_copy(update={"label": "DERIVED"}) for row in MEASURED.measurements
            )
        }
    )
    live = {PACK.pack_id: PACK.model_copy(update={"label": "DERIVED"})}
    expect(evaluate(facts, profile, live, AT), Reason.UNVALIDATED)
    expect(evaluate(facts, profile, live, AT, validated_calibration=True), Reason.CLEAR)


def test_T_K01_0115_mismatched_index_cannot_hide_new_entries() -> None:
    newer = changed_pack()
    facts = from_party(UNLISTED.model_copy(update={"country": "XZ"}))
    result = evaluate(
        facts,
        MEASURED,
        {newer.pack_id: newer},
        AT,
        cached_indexes={PACK.pack_id: BlockingIndex(PACK, MEASURED)},
    )
    expect(result, Reason.NAME_CORROBORATED)


def test_T_K01_0116_alias_insertion_never_lowers_match_severity() -> None:
    entry = PACK.entries[0]
    weaker = PACK.model_copy(update={"entries": (entry.model_copy(update={"aliases": ()}),)})
    stronger = PACK.model_copy(
        update={"entries": (entry.model_copy(update={"aliases": ("Velan Mux",)}),)}
    )
    facts = from_party(MATCHED.model_copy(update={"name": "Velan Mux"}))
    before = evaluate(facts, MEASURED, {PACK.pack_id: weaker}, AT)
    after = evaluate(facts, MEASURED, {PACK.pack_id: stronger}, AT)
    check(before.report.items[0].status == MatchStatus.REVIEW, "expected containment review")
    check(
        after.report.items[0].status == MatchStatus.HIT,
        "corroborated alias did not raise match severity",
    )
    check(
        before.report.decision == DecisionValue.ESCALATE
        and after.report.decision == DecisionValue.HOLD,
        "match severity affected the Decision mapping",
    )
