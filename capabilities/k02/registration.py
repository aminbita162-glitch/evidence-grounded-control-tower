"""Credential evaluation and watchlist contracts and HTML reports."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, datetime
from html import escape
from typing import cast

from pydantic import TypeAdapter

from capabilities.k02 import CaseFacts, CredentialReport, RequirementPack, evaluate
from capabilities.k02.watch import CredentialWatchlist
from kernel.hashing import domain_hash

CAPABILITY_ID = "K02"
INPUT = TypeAdapter(CaseFacts)
OUTPUT = TypeAdapter(CredentialReport)
_DOMAIN = "ctc/payload/v1"


def synthetic_pack(read: Callable[[str], str]) -> RequirementPack:
    return RequirementPack.model_validate_json(read("requirements.json"))


def register(
    facts: CaseFacts, at: datetime, pack: RequirementPack | None
) -> tuple[CredentialReport, dict[str, object]]:
    report = evaluate(facts, pack, at)
    result = report_json(report)
    return report, {
        "capability_id": CAPABILITY_ID,
        "evaluation_time": at.isoformat(),
        "configuration_hash": domain_hash(_DOMAIN, pack.model_dump(mode="json") if pack else None),
        "input_hash": domain_hash(_DOMAIN, facts.model_dump(mode="json")),
        "output_hash": domain_hash(_DOMAIN, result),
        "label": "SYNTHETIC" if facts.synthetic else "DERIVED",
        "pack_version": report.pack_version,
        "rule_ids": sorted({rule for check in report.checks for rule in check.rule_ids}),
        "checks": [
            {
                "goods_fact_id": row.good_fact_id,
                "credential_fact_id": row.credential_fact_id,
                "authorization_fact_id": row.authorization_fact_id,
                "reason_codes": [reason.value for reason in row.reasons],
            }
            for row in report.checks
        ],
    }


def report_json(report: CredentialReport) -> dict[str, object]:
    return cast(dict[str, object], OUTPUT.dump_python(report, mode="json"))


def _validity(issued: date | None, expires: date | None, clearance: date | None, at: date) -> str:
    if issued is None or expires is None:
        return "Validity unavailable"
    issue_label, expiry_label = issued.isoformat(), expires.isoformat()
    text = f"{issue_label} to {expiry_label}"
    markers = []
    scale = max(1, (expires - issued).days)
    for title, day in (("Evaluation", at), ("Clearance", clearance)):
        if day is not None:
            position = min(scale, max(0, (day - issued).days))
            markers.append(
                f"<div>{title}: {day.isoformat()} "
                f'<meter min="0" max="{scale}" value="{position}" aria-label="{title} position">'
                f"{position} of {scale} days</meter></div>"
            )
    return f"{text}{''.join(markers)}"


def render_report(report: CredentialReport) -> str:
    rows = []
    for check in report.checks:
        outcome = ", ".join(reason.value for reason in check.reasons)
        quantity = (
            f"{check.available} {escape(check.unit or '')}"
            if check.available is not None
            else "Unrecorded"
        )
        period = _validity(
            check.issued, check.expires, report.planned_clearance, report.evaluated_at.date()
        )
        rows.append(
            f"<tr><th>{escape(check.credential_kind)}</th>"
            f"<td>{escape(check.credential_number or '—')}</td><td>{period}</td>"
            f"<td>{quantity}</td><td>{escape(outcome)}</td></tr>"
        )
    reasons = "".join(f"<li>{escape(reason.value)}</li>" for reason in report.reasons)
    return (
        '<section id="k02" aria-labelledby="credentials-title">'
        '<h2 id="credentials-title">Credentials</h2>'
        f"<p>{report.decision.name}{' · SYNTHETIC' if report.synthetic else ''}</p>"
        f"<ul>{reasons}</ul>"
        "<table><caption>Required credentials</caption><thead><tr><th>Requirement</th>"
        "<th>Held credential</th><th>Validity dates</th><th>Available</th><th>Findings</th></tr>"
        f"</thead><tbody>{''.join(rows)}</tbody></table></section>"
    )


def render_watch(report: CredentialWatchlist) -> str:
    rows = []
    for row in report.items:
        rows.append(
            f"<tr><th>{escape(row.number)}</th><td>{escape(row.kind)}</td><td>{row.expires}</td>"
            f"<td>{escape(row.status.value)}</td><td>{escape(', '.join(row.case_ids))}</td></tr>"
        )
    return (
        '<section id="credential-watchlist" aria-label="Credential watchlist">'
        "<h2>Credential watchlist</h2>"
        f"<p>30 days through {report.through_30} · 90 days through {report.through_90}"
        f"{' · SYNTHETIC' if report.synthetic else ''}</p>"
        "<table><caption>Credentials by expiry</caption><thead><tr><th>Number</th>"
        "<th>Type</th><th>Expiry</th><th>Watch status</th><th>Dependent cases</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></section>"
    )
