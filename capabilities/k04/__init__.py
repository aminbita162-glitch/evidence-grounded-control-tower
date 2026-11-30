"""K04 — Voluntary Disclosure Navigator capability (P20-T03, P20-T04).

When an error in a past declaration is found, assemble the accurate evidence
a person needs to correct it.  Reads recorded evidence only; never advises on
timing, eligibility, penalties or whether to disclose.

Spec: Part 5 §5.K04; P20-T03, P20-T04.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from enum import StrEnum

SCOPE_CAP = 500

# ---------------------------------------------------------------------------
# Status codes (T6)
# ---------------------------------------------------------------------------


class PackStatus(StrEnum):
    """K04 status codes as defined in T6."""

    PROVIDED = "K04.PACK.PROVIDED"
    PARTIAL = "K04.PACK.PARTIAL"
    ABSTAIN_NO_DISCREPANCY = "K04.ABSTAIN.NO_DISCREPANCY"
    ABSTAIN_EVIDENCE_INSUFFICIENT = "K04.ABSTAIN.EVIDENCE_INSUFFICIENT"
    NEEDS_REVIEW_MULTIPLE_VALUES = "K04.NEEDS_REVIEW.MULTIPLE_VALUES"
    NEEDS_REVIEW_WIDE_SCOPE = "K04.NEEDS_REVIEW.WIDE_SCOPE"
    REFUSED_OMISSION = "K04.REFUSED.OMISSION"


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class GapEntry:
    """A K03 gap entry used as input (T2)."""

    kind: str  # CONTRADICTED_ITEM or UNSUPPORTED_ITEM
    case_id: str
    item_key: str
    declared_value: str
    citations: tuple[str, ...] = ()


@dataclass(frozen=True)
class EvidenceEntry:
    """Evidence for a corrected value (T4a)."""

    value: str
    source: str
    case_id: str


@dataclass(frozen=True)
class L02Output:
    """Recorded L02 landed-cost output (T4b, optional)."""

    duty_effect: str
    charge_effect: str


@dataclass(frozen=True)
class F02Output:
    """Recorded F02 classification output (T4b, optional)."""

    classification_code: str


@dataclass(frozen=True)
class CaseRecord:
    """A case record with its declaration and evidence (T2)."""

    case_id: str
    tenant_id: str
    item_key: str
    declared_value: str
    supported_values: list[EvidenceEntry]
    supplier_party: str = ""
    classification_code: str = ""
    discrepancy_direction: str = ""  # "over" or "under"


@dataclass(frozen=True)
class RootCauseSignature:
    """The deterministic root-cause signature (T4d)."""

    fact_key: str
    normalized_supplier: str
    classification_heading: str
    discrepancy_direction: str

    def as_tuple(self) -> tuple[str, str, str, str]:
        return (
            self.fact_key,
            self.normalized_supplier,
            self.classification_heading,
            self.discrepancy_direction,
        )


@dataclass(frozen=True)
class AffectedCase:
    """A case affected by the root cause (T4d)."""

    case_id: str
    signature: RootCauseSignature


@dataclass(frozen=True)
class StatementSentence:
    """A sentence in the statement of facts (T4e)."""

    text: str
    citation: str


@dataclass(frozen=True)
class DiscoveryRecord:
    """The discovery record (T4c)."""

    ledger_time: str
    record_hash: str


@dataclass(frozen=True)
class DisclosureEvidencePack:
    """The complete disclosure evidence pack (T5)."""

    status: PackStatus
    item: str
    declared_value: str
    supported_value: str
    difference: str
    money_effect: str
    discovery_record: DiscoveryRecord | None
    affected_cases: list[AffectedCase]
    statement: list[StatementSentence]
    open_questions: list[str]
    labels: list[str]
    pack_hash: str
    export_json: str
    export_html: str


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _normalize_party(name: str) -> str:
    """Normalize a supplier party name (T4d)."""
    return re.sub(r"\s+", " ", name.strip().lower())


def _heading_classification(code: str) -> str:
    """Extract the heading-level classification (T4d)."""
    return code[:4] if len(code) >= 4 else code


def _grounding_check(
    sentences: list[StatementSentence],
) -> list[StatementSentence]:
    """Drop sentences without a citation (T4e)."""
    return [s for s in sentences if s.citation]


def _build_signature(record: CaseRecord) -> RootCauseSignature:
    """Build the deterministic root-cause signature (T4d)."""
    return RootCauseSignature(
        fact_key=record.item_key,
        normalized_supplier=_normalize_party(record.supplier_party),
        classification_heading=_heading_classification(record.classification_code),
        discrepancy_direction=record.discrepancy_direction,
    )


def _group_cases(
    records: list[CaseRecord],
    reviewer_added: list[str] | None = None,
) -> list[AffectedCase]:
    """Group cases by root-cause signature (T4d).

    All cases sharing a signature are found deterministically.
    A reviewer may add cases, never remove them.
    """
    sig_map: dict[tuple[str, str, str, str], list[str]] = {}
    for r in records:
        sig = _build_signature(r)
        key = sig.as_tuple()
        sig_map.setdefault(key, []).append(r.case_id)

    affected: list[AffectedCase] = []
    seen: set[str] = set()
    for r in records:
        sig = _build_signature(r)
        key = sig.as_tuple()
        if r.case_id not in seen:
            affected.append(AffectedCase(case_id=r.case_id, signature=sig))
            seen.add(r.case_id)

    # Reviewer may add cases, not remove
    if reviewer_added:
        for cid in reviewer_added:
            if cid not in seen and records:
                    affected.append(
                        AffectedCase(
                            case_id=cid,
                            signature=_build_signature(records[0]),
                        )
                    )
                    seen.add(cid)

    return affected


def _build_statement(
    item: str,
    declared: str,
    supported: str,
    difference: str,
    citations: list[str],
) -> list[StatementSentence]:
    """Build the statement of facts from fixed templates (T4e)."""
    sentences: list[StatementSentence] = []
    if citations:
        sentences.append(
            StatementSentence(
                text=f"The declared value for {item} was {declared}.",
                citation=citations[0] if citations else "",
            )
        )
        if supported:
            sentences.append(
                StatementSentence(
                    text=f"The evidence supports a value of {supported}.",
                    citation=citations[0] if citations else "",
                )
            )
        if difference:
            sentences.append(
                StatementSentence(
                    text=f"The difference is {difference}.",
                    citation=citations[0] if citations else "",
                )
            )
    return _grounding_check(sentences)


def _compute_money_effect(
    l02: L02Output | None,
    f02: F02Output | None,
    difference: str,
) -> str:
    """Compute the money effect (T4b)."""
    if l02 is None or f02 is None:
        return "not computed"
    return f"duty: {l02.duty_effect}; charges: {l02.charge_effect}"


def _compute_pack_hash(
    status: PackStatus,
    item: str,
    declared: str,
    supported: str,
    affected: list[AffectedCase],
    statement: list[StatementSentence],
) -> str:
    """Compute the deterministic pack hash (T5)."""
    data = {
        "status": status.value,
        "item": item,
        "declared": declared,
        "supported": supported,
        "affected": sorted(a.case_id for a in affected),
        "statement": [(s.text, s.citation) for s in statement],
    }
    return _sha256_hex(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())


def _build_export_json(
    pack: DisclosureEvidencePack,
) -> str:
    """Build JSON export (T4f)."""
    output: dict[str, object] = {
        "affected_cases": [a.case_id for a in pack.affected_cases],
        "declared_value": pack.declared_value,
        "difference": pack.difference,
        "discovery_record": (
            {
                "ledger_time": pack.discovery_record.ledger_time,
                "record_hash": pack.discovery_record.record_hash,
            }
            if pack.discovery_record
            else None
        ),
        "item": pack.item,
        "labels": pack.labels,
        "money_effect": pack.money_effect,
        "open_questions": pack.open_questions,
        "pack_hash": pack.pack_hash,
        "status": pack.status.value,
        "statement": [{"citation": s.citation, "text": s.text} for s in pack.statement],
        "supported_value": pack.supported_value,
    }
    return json.dumps(output, indent=2, sort_keys=True, ensure_ascii=False)


def _build_export_html(pack: DisclosureEvidencePack) -> str:
    """Build printable HTML export (T4f)."""
    stmt_items = "".join(f"<li>{s.text} [{s.citation}]</li>" for s in pack.statement)
    case_items = "".join(f"<li>{a.case_id}</li>" for a in pack.affected_cases)
    return (
        f"<!DOCTYPE html>\n<html><head>"
        f"<title>Disclosure Evidence Pack</title></head>\n"
        f"<body><h1>Voluntary Disclosure Navigator</h1>\n"
        f"<p>Item: {pack.item} | Status: {pack.status.value}</p>\n"
        f"<h2>Statement of Facts</h2><ul>{stmt_items}</ul>\n"
        f"<h2>Affected Cases</h2><ul>{case_items}</ul>\n"
        f"<p>Money effect: {pack.money_effect}</p>\n"
        f"<p><strong>This pack does not advise on timing, eligibility, "
        f"penalties or whether to disclose.</strong></p>\n"
        f"</body></html>\n"
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def build_pack(
    *,
    gap: GapEntry,
    records: list[CaseRecord],
    l02_output: L02Output | None = None,
    f02_output: F02Output | None = None,
    discovery_ledger_time: str = "",
    discovery_record_hash: str = "",
    reviewer_added_cases: list[str] | None = None,
    remove_request: bool = False,
) -> DisclosureEvidencePack:
    """Build a Disclosure Evidence Pack from a K03 gap (T4, T5).

    Args:
        gap: The K03 gap entry (CONTRADICTED_ITEM or UNSUPPORTED_ITEM).
        records: All case records for the tenant.
        l02_output: Optional recorded L02 landed-cost output.
        f02_output: Optional recorded F02 classification output.
        discovery_ledger_time: The ledger time of the first K03 or F01 finding.
        discovery_record_hash: The hash of the discovery record.
        reviewer_added_cases: Cases a reviewer added (not removed).
        remove_request: Whether the request asked to remove cases (REFUSED).

    Returns:
        A :class:`DisclosureEvidencePack`.
    """
    labels = ["SYNTHETIC", "DERIVED"]

    # Refusal check (T4d: reviewer may add, not remove)
    if remove_request:
        # Still build the pack with all cases — refusal is recorded
        affected = _group_cases(records, reviewer_added_cases)
        stmt: list[StatementSentence] = []
        status = PackStatus.REFUSED_OMISSION
        pack_hash = _compute_pack_hash(status, gap.item_key, gap.declared_value, "", affected, stmt)
        pack = DisclosureEvidencePack(
            status=status,
            item=gap.item_key,
            declared_value=gap.declared_value,
            supported_value="",
            difference="",
            money_effect="not computed",
            discovery_record=None,
            affected_cases=affected,
            statement=stmt,
            open_questions=["The request to remove cases was refused."],
            labels=labels,
            pack_hash=pack_hash,
            export_json="",
            export_html="",
        )
        return pack

    # Check gap kind is CONTRADICTED_ITEM or UNSUPPORTED_ITEM (T2)
    if gap.kind not in ("CONTRADICTED_ITEM", "UNSUPPORTED_ITEM"):
        # Not a discrepancy — abstain
        affected = _group_cases(records, reviewer_added_cases)
        status = PackStatus.ABSTAIN_NO_DISCREPANCY
        pack_hash = _compute_pack_hash(status, gap.item_key, gap.declared_value, "", affected, [])
        return DisclosureEvidencePack(
            status=status,
            item=gap.item_key,
            declared_value=gap.declared_value,
            supported_value="",
            difference="",
            money_effect="not computed",
            discovery_record=None,
            affected_cases=affected,
            statement=[],
            open_questions=[],
            labels=labels,
            pack_hash=pack_hash,
            export_json="",
            export_html="",
        )

    # Collect supported values across all records
    all_supported: list[EvidenceEntry] = []
    for r in records:
        all_supported.extend(r.supported_values)

    # If no evidence at all → abstain
    if not all_supported:
        affected = _group_cases(records, reviewer_added_cases)
        status = PackStatus.ABSTAIN_EVIDENCE_INSUFFICIENT
        pack_hash = _compute_pack_hash(status, gap.item_key, gap.declared_value, "", affected, [])
        return DisclosureEvidencePack(
            status=status,
            item=gap.item_key,
            declared_value=gap.declared_value,
            supported_value="",
            difference="",
            money_effect="not computed",
            discovery_record=None,
            affected_cases=affected,
            statement=[],
            open_questions=["No supporting evidence found."],
            labels=labels,
            pack_hash=pack_hash,
            export_json="",
            export_html="",
        )

    # Determine the corrected value (T4a)
    unique_values: dict[str, EvidenceEntry] = {}
    for ev in all_supported:
        if ev.value not in unique_values:
            unique_values[ev.value] = ev

    if len(unique_values) > 1:
        # Multiple supported values → needs review
        affected = _group_cases(records, reviewer_added_cases)
        status = PackStatus.NEEDS_REVIEW_MULTIPLE_VALUES
        competing = ", ".join(unique_values.keys())
        open_q = [f"The evidence supports multiple values: {competing}."]
        pack_hash = _compute_pack_hash(status, gap.item_key, gap.declared_value, "", affected, [])
        return DisclosureEvidencePack(
            status=status,
            item=gap.item_key,
            declared_value=gap.declared_value,
            supported_value="",
            difference="",
            money_effect="not computed",
            discovery_record=None,
            affected_cases=affected,
            statement=[],
            open_questions=open_q,
            labels=labels,
            pack_hash=pack_hash,
            export_json="",
            export_html="",
        )

    # Exactly one supported value
    supported_value = next(iter(unique_values.values())).value
    citation = next(iter(unique_values.values())).source

    # Compute difference (T4b)
    declared_val = gap.declared_value
    try:
        diff = str(float(supported_value) - float(declared_val))
    except ValueError, TypeError:
        diff = "not computed"

    # Money effect (T4b)
    money_effect = _compute_money_effect(l02_output, f02_output, diff)

    # Affected cases (T4d)
    affected = _group_cases(records, reviewer_added_cases)

    # Wide scope check (T6: NEEDS_REVIEW.WIDE_SCOPE)
    if len(affected) > SCOPE_CAP:
        status = PackStatus.NEEDS_REVIEW_WIDE_SCOPE
        stmt_list: list[StatementSentence] = []
        pack_hash = _compute_pack_hash(
            status, gap.item_key, declared_val, supported_value, affected, stmt_list
        )
        return DisclosureEvidencePack(
            status=status,
            item=gap.item_key,
            declared_value=declared_val,
            supported_value=supported_value,
            difference=diff,
            money_effect=money_effect,
            discovery_record=None,
            affected_cases=affected,
            statement=stmt_list,
            open_questions=[f"Affected cases exceed the scope cap of {SCOPE_CAP}."],
            labels=labels,
            pack_hash=pack_hash,
            export_json="",
            export_html="",
        )

    # Discovery record (T4c)
    discovery = None
    if discovery_ledger_time:
        discovery = DiscoveryRecord(
            ledger_time=discovery_ledger_time,
            record_hash=discovery_record_hash or _sha256_hex(discovery_ledger_time.encode()),
        )

    # Statement of facts (T4e)
    citations = [citation] if citation else []
    stmt_list = _build_statement(gap.item_key, declared_val, supported_value, diff, citations)

    # Determine status
    status = PackStatus.PARTIAL if not stmt_list else PackStatus.PROVIDED

    pack_hash = _compute_pack_hash(
        status, gap.item_key, declared_val, supported_value, affected, stmt_list
    )

    # Build the pack
    pack = DisclosureEvidencePack(
        status=status,
        item=gap.item_key,
        declared_value=declared_val,
        supported_value=supported_value,
        difference=diff,
        money_effect=money_effect,
        discovery_record=discovery,
        affected_cases=affected,
        statement=stmt_list,
        open_questions=[],
        labels=labels,
        pack_hash=pack_hash,
        export_json="",
        export_html="",
    )
    export_json = _build_export_json(pack)
    export_html = _build_export_html(pack)
    return DisclosureEvidencePack(
        status=pack.status,
        item=pack.item,
        declared_value=pack.declared_value,
        supported_value=pack.supported_value,
        difference=pack.difference,
        money_effect=pack.money_effect,
        discovery_record=pack.discovery_record,
        affected_cases=pack.affected_cases,
        statement=pack.statement,
        open_questions=pack.open_questions,
        labels=pack.labels,
        pack_hash=pack.pack_hash,
        export_json=export_json,
        export_html=export_html,
    )
