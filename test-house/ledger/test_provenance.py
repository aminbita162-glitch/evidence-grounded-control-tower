"""Tests for the provenance citation graph (ELEV-12 Item 4).

Test IDs: T-LED-0133 to T-LED-0140.
Covers: the citation graph materializes fact-to-decision edges,
hash-chained; the supporting-facts query returns one inclusion proof
per fact against the ledger root; the minimal cut returns the
supporting set with proofs; a missing decision fails closed; a
decision without facts yields an empty support set; a tampered record
fails proof verification; the payload serializes for the view; a
second decision cites every preceding fact.

Spec: ELEV-12 Item 4; Part 3 §3.5.
"""

from __future__ import annotations

import asyncio
import dataclasses

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.provenance import (
    PROVENANCE_TAG,
    build_provenance_graph,
    facts_supporting_decision,
    minimal_decision_cut,
    provenance_payload,
    verify_citation_proofs,
)
from kernel.ledger.records import Actor, LedgerRecord

_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")


def _chain() -> InMemoryCaseChain:
    return InMemoryCaseChain("SYN-TEN-0001", "case-provenance")


def _records_two_facts_one_decision() -> list[LedgerRecord]:
    """Two fact records and one decision, in chain order."""

    async def _build() -> list[LedgerRecord]:
        chain = _chain()
        await chain.append("Intake", _ACTOR, "fact_recorded", {"fact": "SYN-FACT-0001"})
        await chain.append("Intake", _ACTOR, "fact_recorded", {"fact": "SYN-FACT-0002"})
        await chain.append(
            "Decision", _ACTOR, "decision", {"decision": "HOLD", "reason_codes": ["SYN-R-01"]}
        )
        return list(await chain.list())

    return asyncio.run(_build())


def _records_two_decisions() -> list[LedgerRecord]:
    """One fact, one decision, then a second decision."""

    async def _build() -> list[LedgerRecord]:
        chain = _chain()
        await chain.append("Intake", _ACTOR, "fact_recorded", {"fact": "SYN-FACT-0001"})
        await chain.append("Decision", _ACTOR, "decision", {"decision": "HOLD", "reason_codes": []})
        await chain.append(
            "Decision", _ACTOR, "decision", {"decision": "ABSTAIN", "reason_codes": []}
        )
        return list(await chain.list())

    return asyncio.run(_build())


def _edge_hash(prev: str, source_hash: str, target_hash: str) -> str:
    import hashlib

    data = (
        PROVENANCE_TAG.encode("utf-8")
        + prev.encode("utf-8")
        + source_hash.encode("utf-8")
        + target_hash.encode("utf-8")
    )
    return hashlib.sha256(data).hexdigest()


# ---------------------------------------------------------------------------
# T-LED-0133
# ---------------------------------------------------------------------------
# id: T-LED-0133
# title: test_T_LED_0133_graph_materializes_hash_chained_edges
# purpose: the citation graph materializes hash-chained fact citations
# level: fast
# requirement: ELEV-12-I04
# input: a SYNTHETIC chain with two facts and one decision
# expected: three cited nodes and two edges whose hashes re-derive chained
# risk: the citation structure is not tamper-evident
# capability: ledger
@pytest.mark.fast
def test_T_LED_0133_graph_materializes_hash_chained_edges() -> None:
    """T-LED-0133: the graph materializes hash-chained citation edges."""
    records = _records_two_facts_one_decision()
    graph = build_provenance_graph(records)
    assert [n.seq for n in graph.nodes] == [1, 2, 3]
    assert [(e.source_seq, e.target_seq) for e in graph.edges] == [(1, 3), (2, 3)]
    prev = "0" * 64
    for edge in graph.edges:
        source = records[edge.source_seq - 1]
        target = records[edge.target_seq - 1]
        assert edge.edge_hash == _edge_hash(prev, source.record_hash, target.record_hash)
        prev = edge.edge_hash
    assert graph.ledger_root
    assert graph.tree_size == 3


# ---------------------------------------------------------------------------
# T-LED-0134
# ---------------------------------------------------------------------------
# id: T-LED-0134
# title: test_T_LED_0134_supporting_facts_carry_proofs
# purpose: the supporting-facts query returns proofs against the ledger root
# level: fast
# requirement: ELEV-12-I04
# input: a SYNTHETIC chain with two facts and one decision
# expected: both facts return with one inclusion proof each and verify clean
# risk: a cited fact cannot be proven against the ledger
# capability: ledger
@pytest.mark.fast
def test_T_LED_0134_supporting_facts_carry_proofs() -> None:
    """T-LED-0134: supporting facts carry verifiable inclusion proofs."""
    records = _records_two_facts_one_decision()
    graph = build_provenance_graph(records)
    citation = facts_supporting_decision(graph, records, 3)
    assert [f.seq for f in citation.facts] == [1, 2]
    assert len(citation.proofs) == 2
    assert citation.ledger_root == graph.ledger_root
    assert verify_citation_proofs(citation, records)


# ---------------------------------------------------------------------------
# T-LED-0135
# ---------------------------------------------------------------------------
# id: T-LED-0135
# title: test_T_LED_0135_minimal_cut_returns_supporting_set
# purpose: the minimal cut returns the supporting set with proofs
# level: fast
# requirement: ELEV-12-I04
# input: a SYNTHETIC chain with two facts and one decision
# expected: the cut equals the supporting facts and the proofs verify
# risk: the cut misses evidence that would change the decision
# capability: ledger
@pytest.mark.fast
def test_T_LED_0135_minimal_cut_returns_supporting_set() -> None:
    """T-LED-0135: the minimal cut returns the supporting set."""
    records = _records_two_facts_one_decision()
    graph = build_provenance_graph(records)
    cut = minimal_decision_cut(graph, records, 3)
    assert [m.seq for m in cut.cut] == [1, 2]
    assert len(cut.proofs) == 2
    assert verify_citation_proofs(cut, records)


# ---------------------------------------------------------------------------
# T-LED-0136
# ---------------------------------------------------------------------------
# id: T-LED-0136
# title: test_T_LED_0136_missing_decision_fails_closed
# purpose: a query for a missing decision fails closed
# level: fast
# requirement: ELEV-12-I04
# input: a decision sequence that does not exist on the chain
# expected: both queries raise ValueError
# risk: a fabricated decision gains a provenance answer
# capability: ledger
@pytest.mark.fast
def test_T_LED_0136_missing_decision_fails_closed() -> None:
    """T-LED-0136: a missing decision fails closed."""
    records = _records_two_facts_one_decision()
    graph = build_provenance_graph(records)
    with pytest.raises(ValueError, match="no decision record at seq 9"):
        facts_supporting_decision(graph, records, 9)
    with pytest.raises(ValueError, match="no decision record at seq 9"):
        minimal_decision_cut(graph, records, 9)


# ---------------------------------------------------------------------------
# T-LED-0137
# ---------------------------------------------------------------------------
# id: T-LED-0137
# title: test_T_LED_0137_decision_without_facts_yields_empty_support
# purpose: a decision without preceding facts yields an empty support set
# level: fast
# requirement: ELEV-12-I04
# input: a SYNTHETIC chain whose decision has no fact records
# expected: the supporting set and the cut are empty with no proofs
# risk: an unsupported decision gains fabricated supporting facts
# capability: ledger
@pytest.mark.fast
def test_T_LED_0137_decision_without_facts_yields_empty_support() -> None:
    """T-LED-0137: a decision without facts yields empty support."""

    async def _build() -> list[LedgerRecord]:
        chain = _chain()
        await chain.append(
            "Decision", _ACTOR, "decision", {"decision": "ABSTAIN", "reason_codes": []}
        )
        return list(await chain.list())

    records = asyncio.run(_build())
    graph = build_provenance_graph(records)
    citation = facts_supporting_decision(graph, records, 1)
    assert citation.facts == ()
    assert citation.proofs == ()
    cut = minimal_decision_cut(graph, records, 1)
    assert cut.cut == ()


# ---------------------------------------------------------------------------
# T-LED-0138
# ---------------------------------------------------------------------------
# id: T-LED-0138
# title: test_T_LED_0138_tampered_record_fails_proof_check
# purpose: a tampered record fails the offline proof check
# level: fast
# requirement: ELEV-12-I04
# input: a citation whose records list carries a tampered fact hash
# expected: the proof verification fails
# risk: a spliced record passes as cited evidence
# capability: ledger
@pytest.mark.fast
def test_T_LED_0138_tampered_record_fails_proof_check() -> None:
    """T-LED-0138: a tampered record fails the proof check."""
    records = _records_two_facts_one_decision()
    graph = build_provenance_graph(records)
    citation = facts_supporting_decision(graph, records, 3)
    tampered = [
        dataclasses.replace(records[0], record_hash="f" * 64),
        *records[1:],
    ]
    assert not verify_citation_proofs(citation, tampered)


# ---------------------------------------------------------------------------
# T-LED-0139
# ---------------------------------------------------------------------------
# id: T-LED-0139
# title: test_T_LED_0139_payload_serializes_for_the_view
# purpose: the provenance payload serializes to plain view data
# level: fast
# requirement: ELEV-12-I04
# input: a SYNTHETIC chain with two facts and one decision
# expected: the payload carries the SYNTHETIC label, nodes, edges, root
#           and both query results
# risk: the view layer needs kernel types to render the graph
# capability: ledger
@pytest.mark.fast
def test_T_LED_0139_payload_serializes_for_the_view() -> None:
    """T-LED-0139: the payload serializes to plain view data."""
    records = _records_two_facts_one_decision()
    graph = build_provenance_graph(records)
    citation = facts_supporting_decision(graph, records, 3)
    cut = minimal_decision_cut(graph, records, 3)
    payload = provenance_payload(graph, citation, cut)
    assert payload["label"] == "SYNTHETIC"
    nodes = payload["nodes"]
    edges = payload["edges"]
    assert isinstance(nodes, list) and len(nodes) == 3
    assert isinstance(edges, list) and len(edges) == 2
    assert payload["ledger_root"] == graph.ledger_root
    citation_payload = payload["citation"]
    assert isinstance(citation_payload, dict)
    assert citation_payload["decision_seq"] == 3
    citation_facts = citation_payload["facts"]
    citation_proofs = citation_payload["proofs"]
    assert isinstance(citation_facts, list) and len(citation_facts) == 2
    assert isinstance(citation_proofs, list) and len(citation_proofs) == 2
    cut_payload = payload["cut"]
    assert isinstance(cut_payload, dict)
    cut_members = cut_payload["members"]
    assert isinstance(cut_members, list) and len(cut_members) == 2


# ---------------------------------------------------------------------------
# T-LED-0140
# ---------------------------------------------------------------------------
# id: T-LED-0140
# title: test_T_LED_0140_second_decision_cites_preceding_facts
# purpose: each decision cites the facts that precede it
# level: fast
# requirement: ELEV-12-I04
# input: a SYNTHETIC chain with one fact and two decisions
# expected: both decisions cite the fact with verifying proofs
# risk: a later decision loses the citation of earlier evidence
# capability: ledger
@pytest.mark.fast
def test_T_LED_0140_second_decision_cites_preceding_facts() -> None:
    """T-LED-0140: a second decision cites the preceding fact."""
    records = _records_two_decisions()
    graph = build_provenance_graph(records)
    assert [(e.source_seq, e.target_seq) for e in graph.edges] == [(1, 2), (1, 3)]
    for decision_seq in (2, 3):
        citation = facts_supporting_decision(graph, records, decision_seq)
        assert [f.seq for f in citation.facts] == [1]
        assert verify_citation_proofs(citation, records)
