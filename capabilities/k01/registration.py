"""Input, evidence and view contracts for screening evaluations."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime
from html import escape
from typing import Annotated, cast

from pydantic import StringConstraints, TypeAdapter

from capabilities.k01.matching import BlockingIndex, ListPack, Measurement, Profile, measure
from capabilities.k01.rescreen import ReviewMatch
from capabilities.k01.screening import OUTPUT, CaseFacts, Reason, ScreeningEvaluation, evaluate
from kernel.hashing import domain_hash

CAPABILITY_ID = "K01"
INPUT = TypeAdapter(CaseFacts)
_DOMAIN = "ctc/payload/v1"


@dataclass(frozen=True, slots=True)
class QualityPair:
    script: str
    left: Annotated[str, StringConstraints(min_length=1, max_length=512)]
    right: Annotated[str, StringConstraints(min_length=1, max_length=512)]
    equivalent: bool


@dataclass(frozen=True, slots=True)
class QualityCorpus:
    corpus_id: str
    source_id: str
    label: str
    pairs: tuple[QualityPair, ...]


_CORPUS = TypeAdapter(QualityCorpus)


@dataclass(frozen=True, slots=True)
class ScreeningCatalog:
    profile: Profile
    packs: Mapping[str, ListPack]
    indexes: Mapping[str, BlockingIndex]
    quality_evidence: tuple[dict[str, object], ...] = ()

    @classmethod
    def build(
        cls,
        profile: Profile,
        packs: Mapping[str, ListPack],
        *,
        quality: QualityCorpus | None = None,
    ) -> ScreeningCatalog:
        evidence = []
        if quality is not None:
            if quality.label != "SYNTHETIC":
                raise ValueError("the bundled calibration corpus must be synthetic")
            corpus_hash = domain_hash(_DOMAIN, _CORPUS.dump_python(quality, mode="json"))
            measurements = []
            for script in sorted({pair.script for pair in quality.pairs}):
                event_id = domain_hash(
                    _DOMAIN, [corpus_hash, profile.version, script, profile.calibration_hash]
                )
                record = measure(
                    profile,
                    Measurement(
                        script=script,
                        corpus_id=quality.corpus_id,
                        corpus_hash=corpus_hash,
                        event_id=event_id,
                        label=quality.label,
                        profile_version=profile.version,
                        true_positive=0,
                        false_positive=0,
                        false_negative=0,
                    ),
                    (
                        (row.left, row.right, row.equivalent)
                        for row in quality.pairs
                        if row.script == script
                    ),
                )
                measurements.append(record)
                evidence.append(
                    {
                        **record.model_dump(mode="json"),
                        "source_id": quality.source_id,
                        "recall": record.recall,
                        "precision": record.precision,
                        "recall_target": profile.recall_target,
                        "precision_target": profile.precision_target,
                    }
                )
            profile = profile.model_copy(update={"measurements": tuple(measurements)})
        return cls(
            profile,
            dict(packs),
            {key: BlockingIndex(pack, profile) for key, pack in packs.items()},
            tuple(evidence),
        )

    @property
    def version(self) -> str:
        return domain_hash(
            _DOMAIN,
            [
                self.profile.model_dump(mode="json"),
                {key: pack.commitment() for key, pack in self.packs.items()},
            ],
        )


def synthetic_catalog(read: Callable[[str], str]) -> ScreeningCatalog:
    """Bind the shipped synthetic lists and measured name corpus."""
    profile = Profile.model_validate_json(read("profile.json"))
    packs = tuple(
        ListPack.model_validate_json(read(name)) for name in ("screening.json", "controls.json")
    )
    quality = _CORPUS.validate_json(read("quality.json"))
    return ScreeningCatalog.build(profile, {pack.pack_id: pack for pack in packs}, quality=quality)


def register(
    facts: CaseFacts, at: datetime, catalog: ScreeningCatalog
) -> tuple[ScreeningEvaluation, dict[str, object]]:
    result = evaluate(facts, catalog.profile, catalog.packs, at, cached_indexes=catalog.indexes)
    return result, {
        **result.evidence(),
        "label": "SYNTHETIC" if facts.synthetic else "DERIVED",
        "matching_measurements": list(catalog.quality_evidence),
    }


def public_evidence(evidence: Mapping[str, object]) -> dict[str, object]:
    """Return evaluation commitments and coverage without match references."""
    return {key: value for key, value in evidence.items() if key != "matches"}


_EXPLANATIONS = {
    Reason.CLEAR: "Screening found no match within the configured bands.",
    Reason.IDENTIFIER: "A verified identifier matches an active list entry.",
    Reason.NAME_CORROBORATED: "A strong name match has a verified corroborating attribute.",
    Reason.COUNTRY: "A route country appears on an active restricted-country list.",
    Reason.GOODS: "A control entry applies to the verified goods facts.",
    Reason.NAME_STRONG: "A strong name match requires reviewer assessment.",
    Reason.NAME_UNCERTAIN: "A possible name match requires reviewer assessment.",
    Reason.POSSIBLE_CONTROL: "A control entry may apply. Decisive verified facts are missing.",
    Reason.VARIANTS_TRUNCATED: "The configured comparison did not cover every name form.",
    Reason.RECALL_UNPROVEN: "The required script lacks an applicable recall measurement.",
    Reason.UNVALIDATED: "The matching bands require tenant validation.",
    Reason.OWNERSHIP_UNSCREENED: "Verified ownership facts were unavailable.",
    Reason.LIST_UNAVAILABLE: "A required list is unavailable.",
    Reason.LIST_STALE: "A required list is outside its freshness period.",
    Reason.LIST_LABEL: "A required list lacks sufficient source provenance.",
    Reason.PARTY_MISSING: "A verified party name is missing.",
    Reason.OWNERSHIP_REQUIRED: "The screening profile requires verified ownership facts.",
    Reason.UNSUPPORTED: "The screening profile does not cover a required script.",
    Reason.UPSTREAM: "Verified intake facts are unavailable.",
}


def render_report(evaluation: ScreeningEvaluation) -> str:
    report = evaluation.report
    summaries = "".join(
        f"<li><code>{escape(reason.value)}</code> {escape(_EXPLANATIONS[reason])}</li>"
        for reason in report.reasons
    )
    coverage = "".join(
        f"<tr><th>{escape(row.pack_id)}</th><td>{escape(row.version or 'Unavailable')}</td>"
        f"<td>{row.active_count} of {row.entry_count}</td></tr>"
        for row in report.lists
    )
    rows = []
    for item in report.items:
        details = "".join(
            f"<li>{escape(finding.reason.value)}"
            + (
                f" <span>Required facts: {escape(', '.join(finding.needed_parameters))}</span>"
                if finding.needed_parameters
                else ""
            )
            + "</li>"
            for finding in item.findings
        )
        rows.append(
            f"<tr><th>{escape(item.fact_id)}</th><td>{escape(item.status.value)}</td>"
            f"<td><ul>{details}</ul></td></tr>"
        )
    return (
        '<section id="k01" aria-labelledby="screening-title">'
        '<h2 id="screening-title">Screening</h2>'
        f"<p>{report.decision.name}{' · SYNTHETIC' if report.synthetic else ''}</p>"
        f"<ul>{summaries}</ul>"
        "<table><caption>Lists checked</caption><thead><tr><th>List</th><th>Version</th>"
        f"<th>Active entries</th></tr></thead><tbody>{coverage}</tbody></table>"
        "<table><caption>Screened facts</caption><thead><tr><th>Fact</th><th>Status</th>"
        f"<th>Findings</th></tr></thead><tbody>{''.join(rows)}</tbody></table></section>"
    )


def render_reviewer_panel(matches: tuple[ReviewMatch, ...]) -> str:
    rows = "".join(
        f"<tr><th>{escape(match.reference.entry_id)}</th>"
        f"<td>{escape(', '.join(match.listed_names))}</td>"
        f"<td>{escape(match.programme)}</td><td>{match.reference.score:.3f}</td>"
        f"<td>{'Prior reviewer clearance recorded' if match.prior_review else ''}</td></tr>"
        for match in matches
    )
    return (
        '<section id="screening-matches" aria-label="Screening match detail">'
        "<table><caption>Match detail</caption><thead><tr><th>Entry</th><th>Listed names</th>"
        "<th>Programme</th><th>Score</th><th>Prior review</th></tr></thead>"
        f"<tbody>{rows}</tbody></table>"
        "</section>"
    )


def report_json(result: ScreeningEvaluation) -> dict[str, object]:
    return cast(dict[str, object], OUTPUT.dump_python(result.report, mode="json"))
