"""Provenance citation graph with inclusion proofs (ELEV-12 Item 4).

The provenance graph materializes the fact-to-decision citations of a
case chain: every fact record that precedes a decision record cites
it.  The graph is hash-chained — each edge hash binds the source and
target record hashes and the previous edge hash — so the citation
structure is tamper-evident.

Both queries — the facts supporting a Decision and the minimal cut
that would change the Decision — return Merkle inclusion proofs
against the ledger root, the Merkle root over the chain's record
hashes, so a third party can verify each cited record offline.

Spec: ELEV-12 Item 4; Part 3 §3.5.
"""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass

from kernel.ledger.proofs import InclusionProof, create_inclusion_proof, verify_inclusion
from kernel.ledger.records import LedgerRecord
from kernel.ledger.tree import MerkleTree

__all__ = [
    "PROVENANCE_TAG",
    "ProvenanceNode",
    "ProvenanceEdge",
    "ProvenanceGraph",
    "CitationQuery",
    "CutQuery",
    "build_provenance_graph",
    "facts_supporting_decision",
    "minimal_decision_cut",
    "provenance_payload",
]

#: Domain tag for provenance edge hashes.
PROVENANCE_TAG = "ctc/provenance/v1"

#: Record types that carry cited evidence.
_FACT_RECORD_TYPES = ("fact_recorded",)

#: Record type of a Decision record.
_DECISION_RECORD_TYPE = "decision"


@dataclass(frozen=True)
class ProvenanceNode:
    """One cited record in the provenance graph.

    Attributes:
        seq: The record's sequence number.
        record_id: The record's identifier.
        record_type: The record's type.
        record_hash: The record's hash.
    """

    seq: int
    record_id: str
    record_type: str
    record_hash: str


@dataclass(frozen=True)
class ProvenanceEdge:
    """One citation edge from a fact record to a decision record.

    Attributes:
        source_seq: The cited fact's sequence number.
        target_seq: The citing decision's sequence number.
        edge_hash: ``H(tag || prev_edge_hash || source_hash || target_hash)``.
    """

    source_seq: int
    target_seq: int
    edge_hash: str


@dataclass(frozen=True)
class ProvenanceGraph:
    """The hash-chained citation graph of a case chain.

    Attributes:
        nodes: The cited records, in record order.
        edges: The citation edges, chained in construction order.
        ledger_root: The Merkle root over the chain's record hashes.
        tree_size: The number of records in the chain.
    """

    nodes: tuple[ProvenanceNode, ...]
    edges: tuple[ProvenanceEdge, ...]
    ledger_root: str
    tree_size: int


@dataclass(frozen=True)
class CitationQuery:
    """The facts supporting a Decision, with inclusion proofs.

    Attributes:
        decision_seq: The queried decision's sequence number.
        facts: The supporting fact nodes, in record order.
        proofs: One inclusion proof per supporting fact.
        ledger_root: The Merkle root the proofs verify against.
        tree_size: The number of records in the chain.
    """

    decision_seq: int
    facts: tuple[ProvenanceNode, ...]
    proofs: tuple[InclusionProof, ...]
    ledger_root: str
    tree_size: int


@dataclass(frozen=True)
class CutQuery:
    """The minimal cut that would change a Decision.

    Attributes:
        decision_seq: The queried decision's sequence number.
        cut: The smallest set of fact records whose removal leaves the
            decision without its cited evidence.
        proofs: One inclusion proof per cut member.
        ledger_root: The Merkle root the proofs verify against.
        tree_size: The number of records in the chain.
    """

    decision_seq: int
    cut: tuple[ProvenanceNode, ...]
    proofs: tuple[InclusionProof, ...]
    ledger_root: str
    tree_size: int


def _edge_hash(prev: str, source_hash: str, target_hash: str) -> str:
    """Compute one chained edge hash."""
    data = (
        PROVENANCE_TAG.encode("utf-8")
        + prev.encode("utf-8")
        + source_hash.encode("utf-8")
        + target_hash.encode("utf-8")
    )
    return hashlib.sha256(data).hexdigest()


def build_provenance_graph(records: Sequence[LedgerRecord]) -> ProvenanceGraph:
    """Materialize the hash-chained citation graph of *records*.

    Every fact record cites each later decision record; the edges are
    hash-chained in construction order.

    Args:
        records: The case chain records in order.

    Returns:
        The provenance graph with the ledger root over the record
        hashes.
    """
    nodes = tuple(
        ProvenanceNode(
            seq=r.seq,
            record_id=r.record_id,
            record_type=r.record_type,
            record_hash=r.record_hash,
        )
        for r in records
        if r.record_type in _FACT_RECORD_TYPES or r.record_type == _DECISION_RECORD_TYPE
    )
    edges: list[ProvenanceEdge] = []
    prev_edge = "0" * 64
    for target in records:
        if target.record_type != _DECISION_RECORD_TYPE:
            continue
        for source in records:
            if source.record_type not in _FACT_RECORD_TYPES or source.seq >= target.seq:
                continue
            edge_hash = _edge_hash(prev_edge, source.record_hash, target.record_hash)
            edges.append(
                ProvenanceEdge(
                    source_seq=source.seq,
                    target_seq=target.seq,
                    edge_hash=edge_hash,
                )
            )
            prev_edge = edge_hash
    record_hashes = [r.record_hash for r in records]
    tree = MerkleTree(record_hashes)
    return ProvenanceGraph(
        nodes=tuple(nodes),
        edges=tuple(edges),
        ledger_root=tree.root,
        tree_size=len(record_hashes),
    )


def _proofs_for(
    graph: ProvenanceGraph,
    records: Sequence[LedgerRecord],
    seqs: Sequence[int],
) -> tuple[InclusionProof, ...]:
    """Return one inclusion proof per record seq, against the ledger root."""
    record_hashes = [r.record_hash for r in records]
    tree = MerkleTree(record_hashes)
    position = {r.seq: idx for idx, r in enumerate(records)}
    proofs: list[InclusionProof] = []
    for seq in seqs:
        idx = position.get(seq)
        if idx is None:
            continue
        proofs.append(create_inclusion_proof(tree, record_hashes, idx))
    return tuple(proofs)


def facts_supporting_decision(
    graph: ProvenanceGraph,
    records: Sequence[LedgerRecord],
    decision_seq: int,
) -> CitationQuery:
    """Return the facts supporting a Decision with inclusion proofs.

    Args:
        graph: The provenance graph of the chain.
        records: The case chain records in order.
        decision_seq: The decision record's sequence number.

    Returns:
        A :class:`CitationQuery` carrying the supporting fact nodes
        and one inclusion proof per fact against the ledger root.

    Raises:
        ValueError: When the decision does not exist on the chain.
    """
    if not any(r.seq == decision_seq and r.record_type == _DECISION_RECORD_TYPE for r in records):
        raise ValueError(f"no decision record at seq {decision_seq}")
    fact_seqs = [edge.source_seq for edge in graph.edges if edge.target_seq == decision_seq]
    facts = tuple(
        node
        for node in graph.nodes
        if node.seq in fact_seqs and node.record_type in _FACT_RECORD_TYPES
    )
    return CitationQuery(
        decision_seq=decision_seq,
        facts=facts,
        proofs=_proofs_for(graph, records, [f.seq for f in facts]),
        ledger_root=graph.ledger_root,
        tree_size=graph.tree_size,
    )


def minimal_decision_cut(
    graph: ProvenanceGraph,
    records: Sequence[LedgerRecord],
    decision_seq: int,
) -> CutQuery:
    """Return the minimal cut that would change a Decision.

    Under the citation model every supporting fact cites the decision
    directly, so the decision loses its cited evidence — and with it
    the recorded basis for its value — when the supporting set is
    removed.  The minimal cut is therefore the full supporting set of
    the decision, returned with one inclusion proof per member
    against the ledger root.

    Args:
        graph: The provenance graph of the chain.
        records: The case chain records in order.
        decision_seq: The decision record's sequence number.

    Returns:
        A :class:`CutQuery` carrying the cut members and their
        inclusion proofs.

    Raises:
        ValueError: When the decision does not exist on the chain.
    """
    citation = facts_supporting_decision(graph, records, decision_seq)
    return CutQuery(
        decision_seq=decision_seq,
        cut=citation.facts,
        proofs=citation.proofs,
        ledger_root=citation.ledger_root,
        tree_size=citation.tree_size,
    )


def provenance_payload(
    graph: ProvenanceGraph,
    citation: CitationQuery,
    cut: CutQuery,
) -> dict[str, object]:
    """Serialize a provenance subgraph to plain data for the view layer.

    The view renders this payload without importing the kernel.
    """
    nodes = [
        {
            "seq": node.seq,
            "record_type": node.record_type,
            "record_hash": node.record_hash,
        }
        for node in graph.nodes
    ]
    edges = [
        {
            "source_seq": edge.source_seq,
            "target_seq": edge.target_seq,
            "edge_hash": edge.edge_hash,
        }
        for edge in graph.edges
    ]
    citation_facts = [
        {
            "seq": fact.seq,
            "record_type": fact.record_type,
            "record_hash": fact.record_hash,
        }
        for fact in citation.facts
    ]
    citation_proofs = [
        {
            "index": proof.index,
            "tree_size": proof.tree_size,
            "path": [[sibling, is_left] for sibling, is_left in proof.path],
        }
        for proof in citation.proofs
    ]
    cut_members = [
        {
            "seq": member.seq,
            "record_type": member.record_type,
            "record_hash": member.record_hash,
        }
        for member in cut.cut
    ]
    cut_proofs = [
        {
            "index": proof.index,
            "tree_size": proof.tree_size,
            "path": [[sibling, is_left] for sibling, is_left in proof.path],
        }
        for proof in cut.proofs
    ]
    return {
        "label": "SYNTHETIC",
        "nodes": nodes,
        "edges": edges,
        "ledger_root": graph.ledger_root,
        "citation": {
            "decision_seq": citation.decision_seq,
            "facts": citation_facts,
            "proofs": citation_proofs,
        },
        "cut": {
            "decision_seq": cut.decision_seq,
            "members": cut_members,
            "proofs": cut_proofs,
        },
    }


def verify_citation_proofs(
    query: CitationQuery | CutQuery,
    records: Sequence[LedgerRecord],
) -> bool:
    """Check the inclusion proofs of a query offline.

    Every proof must reconstruct the ledger root from the cited
    record's hash.
    """
    record_hashes = [r.record_hash for r in records]
    proofs = query.proofs
    for proof in proofs:
        if not 0 <= proof.index < len(record_hashes):
            return False
        if not verify_inclusion(
            record_hashes[proof.index],
            proof.index,
            len(record_hashes),
            proof.path,
            query.ledger_root,
        ):
            return False
    return True
