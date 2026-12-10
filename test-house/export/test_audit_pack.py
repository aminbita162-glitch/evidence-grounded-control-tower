"""Tests for the audit-ready export pack (ELEV-12 Item 11).

Test IDs: T-EXP-0007 to T-EXP-0013.
Covers: the pack binds the selective-disclosure proof, the provenance
subgraph, the replay certificate and the formal summaries to the
ledger root; the pack is deterministic; the offline verifier accepts a
sound pack and rejects a tampered component, a tampered ledger root, a
missing component and a tampered pack hash; a malformed summary is
rejected at build time.

Spec: ELEV-12 Item 11; Part 3 §3.5, §3.17.
"""

from __future__ import annotations

import asyncio
import dataclasses

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.passport import selective_disclose
from kernel.ledger.provenance import (
    build_provenance_graph,
    facts_supporting_decision,
    minimal_decision_cut,
    provenance_payload,
)
from kernel.ledger.records import Actor, LedgerRecord
from kernel.ledger.replay_certificate import (
    build_replay_certificate,
    certificate_payload,
)
from tools.export.audit_pack import (
    audit_pack_payload,
    build_audit_pack,
    verify_audit_pack,
)

_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")
_DECISION_PAYLOAD = {
    "decision_id": "DEC-AUDIT-01",
    "hs_code": "8471.30",
    "declared_value": "12000",
}


def _case() -> tuple[list[LedgerRecord], dict[str, object]]:
    """A small SYNTHETIC case: two facts, one decision, with payloads."""

    async def _build() -> tuple[list[LedgerRecord], dict[str, object]]:
        chain = InMemoryCaseChain("tenant-a", "case-audit-pack")
        await chain.append("Intake", _ACTOR, "fact_recorded", {"fact": "SYN-FACT-0001"})
        await chain.append("Intake", _ACTOR, "fact_recorded", {"fact": "SYN-FACT-0002"})
        await chain.append("Decision", _ACTOR, "decision", dict(_DECISION_PAYLOAD))
        records = list(await chain.list())
        payloads: dict[str, object] = {
            records[0].record_id: {"fact": "SYN-FACT-0001"},
            records[1].record_id: {"fact": "SYN-FACT-0002"},
            records[2].record_id: dict(_DECISION_PAYLOAD),
        }
        return records, payloads

    return asyncio.run(_build())


def _pack_parts() -> tuple[
    str, dict[str, object], dict[str, object], dict[str, object], tuple[dict[str, object], ...]
]:
    """The four pack components of the SYNTHETIC case, with the ledger root."""
    records, payloads = _case()
    decision = records[2]
    graph = build_provenance_graph(records)
    citation = facts_supporting_decision(graph, records, 3)
    cut = minimal_decision_cut(graph, records, 3)
    provenance = provenance_payload(graph, citation, cut)
    proof = selective_disclose(
        "DEC-AUDIT-01",
        ["hs_code"],
        decision,
        _DECISION_PAYLOAD,
        salt=b"\\x02" * 16,
        provenance=provenance,
    )
    selective = dict(dataclasses.asdict(proof))
    certificate = certificate_payload(build_replay_certificate(records))
    summaries: tuple[dict[str, object], ...] = (
        {
            "kind": "gate-transition",
            "digest": decision.record_hash,
        },
        {
            "kind": "resilience-score",
            "digest": graph.ledger_root,
        },
    )
    return graph.ledger_root, selective, provenance, certificate, summaries


def _payload() -> dict[str, object]:
    ledger_root, selective, provenance, certificate, summaries = _pack_parts()
    pack = build_audit_pack(
        case_id="case-audit-pack",
        ledger_root=ledger_root,
        selective_disclosure=selective,
        provenance=provenance,
        replay_certificate=certificate,
        formal_summaries=summaries,
    )
    return audit_pack_payload(pack)


# ---------------------------------------------------------------------------
# T-EXP-0007
# ---------------------------------------------------------------------------
# id: T-EXP-0007
# title: test_T_EXP_0007_pack_binds_all_components_to_ledger_root
# purpose: the pack carries all four components and the ledger root
# level: fast
# requirement: ELEV-12-I11
# input: the audit components of a SYNTHETIC case
# expected: the payload names the ledger root and every component
# risk: an audit artifact is missing from the pack
# capability: export
@pytest.mark.fast
def test_T_EXP_0007_pack_binds_all_components_to_ledger_root() -> None:
    """T-EXP-0007: the pack binds all components to the ledger root."""
    payload = _payload()
    assert isinstance(payload["ledger_root"], str) and len(payload["ledger_root"]) == 64
    assert payload["selective_disclosure"]
    assert payload["provenance"]
    assert payload["replay_certificate"]
    assert payload["formal_summaries"]
    assert isinstance(payload["pack_hash"], str) and len(payload["pack_hash"]) == 64


# ---------------------------------------------------------------------------
# T-EXP-0008
# ---------------------------------------------------------------------------
# id: T-EXP-0008
# title: test_T_EXP_0008_pack_is_deterministic
# purpose: identical inputs produce the identical pack hash
# level: fast
# requirement: ELEV-12-I11
# input: two packs built from the same case components
# expected: identical pack hashes
# risk: the pack hash changes between identical builds
# capability: export
@pytest.mark.fast
def test_T_EXP_0008_pack_is_deterministic() -> None:
    """T-EXP-0008: the pack is deterministic."""
    ledger_root, selective, provenance, certificate, summaries = _pack_parts()
    first = build_audit_pack(
        case_id="case-audit-pack",
        ledger_root=ledger_root,
        selective_disclosure=selective,
        provenance=provenance,
        replay_certificate=certificate,
        formal_summaries=summaries,
    )
    second = build_audit_pack(
        case_id="case-audit-pack",
        ledger_root=ledger_root,
        selective_disclosure=selective,
        provenance=provenance,
        replay_certificate=certificate,
        formal_summaries=summaries,
    )
    assert first.pack_hash == second.pack_hash
    assert audit_pack_payload(first) == audit_pack_payload(second)


# ---------------------------------------------------------------------------
# T-EXP-0009
# ---------------------------------------------------------------------------
# id: T-EXP-0009
# title: test_T_EXP_0009_offline_verifier_accepts_sound_pack
# purpose: the offline verifier accepts a sound pack
# level: fast
# requirement: ELEV-12-I11
# input: the serialized pack of a SYNTHETIC case
# expected: the offline check passes with no service or database
# risk: a sound pack fails its own offline check
# capability: export
@pytest.mark.fast
def test_T_EXP_0009_offline_verifier_accepts_sound_pack() -> None:
    """T-EXP-0009: the offline verifier accepts a sound pack."""
    assert verify_audit_pack(_payload())


# ---------------------------------------------------------------------------
# T-EXP-0010
# ---------------------------------------------------------------------------
# id: T-EXP-0010
# title: test_T_EXP_0010_tampered_component_rejected
# purpose: a tampered component fails the offline check
# level: fast
# requirement: ELEV-12-I11
# input: a pack whose provenance component was altered after binding
# expected: the pack hash no longer matches and the check fails
# risk: an altered artifact passes as part of the pack
# capability: export
@pytest.mark.fast
def test_T_EXP_0010_tampered_component_rejected() -> None:
    """T-EXP-0010: a tampered component is rejected."""
    payload = _payload()
    provenance = payload["provenance"]
    assert isinstance(provenance, dict)
    provenance["ledger_root"] = "e" * 64
    assert not verify_audit_pack(payload)


# ---------------------------------------------------------------------------
# T-EXP-0011
# ---------------------------------------------------------------------------
# id: T-EXP-0011
# title: test_T_EXP_0011_tampered_ledger_root_rejected
# purpose: a swapped ledger root fails the offline check
# level: fast
# requirement: ELEV-12-I11
# input: a pack whose ledger root was replaced
# expected: the pack hash no longer matches and the check fails
# risk: the pack is re-bound to a different ledger
# capability: export
@pytest.mark.fast
def test_T_EXP_0011_tampered_ledger_root_rejected() -> None:
    """T-EXP-0011: a tampered ledger root is rejected."""
    payload = _payload()
    payload["ledger_root"] = "f" * 64
    assert not verify_audit_pack(payload)


# ---------------------------------------------------------------------------
# T-EXP-0012
# ---------------------------------------------------------------------------
# id: T-EXP-0012
# title: test_T_EXP_0012_missing_component_rejected
# purpose: a pack without one component fails the offline check
# level: fast
# requirement: ELEV-12-I11
# input: a pack payload without the replay certificate
# expected: the offline check fails
# risk: an incomplete audit pack passes as complete
# capability: export
@pytest.mark.fast
def test_T_EXP_0012_missing_component_rejected() -> None:
    """T-EXP-0012: a missing component is rejected."""
    payload = _payload()
    del payload["replay_certificate"]
    assert not verify_audit_pack(payload)


# ---------------------------------------------------------------------------
# T-EXP-0013
# ---------------------------------------------------------------------------
# id: T-EXP-0013
# title: test_T_EXP_0013_malformed_summary_rejected_at_build
# purpose: a malformed formal summary fails at build time
# level: fast
# requirement: ELEV-12-I11
# input: a pack build with a summary missing its digest
# expected: ValueError and no pack
# risk: an unbound formal summary joins the pack
# capability: export
@pytest.mark.fast
def test_T_EXP_0013_malformed_summary_rejected_at_build() -> None:
    """T-EXP-0013: a malformed summary is rejected at build time."""
    ledger_root, selective, provenance, certificate, _summaries = _pack_parts()
    with pytest.raises(ValueError, match="formal summary needs a kind and a 64-hex digest"):
        build_audit_pack(
            case_id="case-audit-pack",
            ledger_root=ledger_root,
            selective_disclosure=selective,
            provenance=provenance,
            replay_certificate=certificate,
            formal_summaries=({"kind": "gate-transition", "digest": "short"},),
        )
    with pytest.raises(ValueError, match="the ledger root must be 64 hex characters"):
        build_audit_pack(
            case_id="case-audit-pack",
            ledger_root="root",
            selective_disclosure=selective,
            provenance=provenance,
            replay_certificate=certificate,
            formal_summaries=(),
        )
