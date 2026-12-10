"""Observatory provenance rendering tests (ELEV-12 Item 4).

Test IDs: T-VIW-0312 to T-VIW-0316.
Covers: the view renders the SYNTHETIC provenance subgraph from the
plain-data payload; the SYNTHETIC label is shown; an empty payload
renders the empty states; hostile strings are escaped; malformed
payload entries render safely.

Spec: ELEV-12 Item 4; Part 3 §3.17.
"""

from __future__ import annotations

import asyncio

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.provenance import (
    build_provenance_graph,
    facts_supporting_decision,
    minimal_decision_cut,
    provenance_payload,
)
from kernel.ledger.records import Actor, LedgerRecord
from views.observatory import render_provenance

_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")


def _payload() -> dict[str, object]:
    """Build the SYNTHETIC provenance payload of a small case chain."""

    async def _build() -> list[LedgerRecord]:
        chain = InMemoryCaseChain("SYN-TEN-0001", "case-provenance-view")
        await chain.append("Intake", _ACTOR, "fact_recorded", {"fact": "SYN-FACT-0001"})
        await chain.append("Intake", _ACTOR, "fact_recorded", {"fact": "SYN-FACT-0002"})
        await chain.append(
            "Decision", _ACTOR, "decision", {"decision": "HOLD", "reason_codes": ["SYN-R-01"]}
        )
        return list(await chain.list())

    records = asyncio.run(_build())
    graph = build_provenance_graph(records)
    citation = facts_supporting_decision(graph, records, 3)
    cut = minimal_decision_cut(graph, records, 3)
    return provenance_payload(graph, citation, cut)


# ---------------------------------------------------------------------------
# T-VIW-0312
# ---------------------------------------------------------------------------
# id: T-VIW-0312
# title: test_T_VIW_0312_renders_provenance_subgraph
# purpose: the view renders the SYNTHETIC provenance subgraph sections
# level: fast
# requirement: ELEV-12-I04
# input: the provenance payload of a SYNTHETIC case chain
# expected: nodes, citations, root, supporting facts and cut sections appear
# risk: the provenance subgraph is not rendered for the SYNTHETIC case
# capability: views
@pytest.mark.fast
def test_T_VIW_0312_renders_provenance_subgraph() -> None:
    """T-VIW-0312: the view renders the provenance subgraph."""
    html = render_provenance(_payload())
    assert "<h1>Provenance</h1>" in html
    assert 'class="provenance-nodes"' in html
    assert 'class="provenance-edge-list"' in html
    assert "fact 1 → decision 3" in html
    assert "fact 2 → decision 3" in html
    assert 'class="root-hash"' in html
    assert "decision seq 3" in html
    assert "2 inclusion proofs" in html
    assert "Minimal cut that would change the Decision" in html


# ---------------------------------------------------------------------------
# T-VIW-0313
# ---------------------------------------------------------------------------
# id: T-VIW-0313
# title: test_T_VIW_0313_synthetic_label_is_shown
# purpose: the provenance page carries the SYNTHETIC data label
# level: fast
# requirement: ELEV-12-I04
# input: the provenance payload of a SYNTHETIC case chain
# expected: the SYNTHETIC label is rendered on the page
# risk: the page presents synthetic data without its label
# capability: views
@pytest.mark.fast
def test_T_VIW_0313_synthetic_label_is_shown() -> None:
    """T-VIW-0313: the SYNTHETIC label is shown."""
    html = render_provenance(_payload())
    assert 'class="provenance-label">SYNTHETIC<' in html


# ---------------------------------------------------------------------------
# T-VIW-0314
# ---------------------------------------------------------------------------
# id: T-VIW-0314
# title: test_T_VIW_0314_empty_payload_renders_empty_states
# purpose: an empty payload renders the empty states without raising
# level: fast
# requirement: ELEV-12-I04
# input: a payload without nodes, edges or query results
# expected: the empty-state entries appear on the page
# risk: an empty graph crashes the view
# capability: views
@pytest.mark.fast
def test_T_VIW_0314_empty_payload_renders_empty_states() -> None:
    """T-VIW-0314: an empty payload renders the empty states."""
    html = render_provenance({})
    assert "No cited records." in html
    assert "No citations." in html
    assert "No supporting facts." in html
    assert "Empty cut." in html


# ---------------------------------------------------------------------------
# T-VIW-0315
# ---------------------------------------------------------------------------
# id: T-VIW-0315
# title: test_T_VIW_0315_hostile_strings_are_escaped
# purpose: hostile payload strings are escaped on the page
# level: fast
# requirement: ELEV-12-I04
# input: a payload whose record type carries markup
# expected: the markup is escaped in the rendered page
# risk: the provenance page injects unescaped content
# capability: views
@pytest.mark.fast
def test_T_VIW_0315_hostile_strings_are_escaped() -> None:
    """T-VIW-0315: hostile strings are escaped."""
    payload = _payload()
    nodes = payload["nodes"]
    assert isinstance(nodes, list) and nodes
    hostile = dict(nodes[0])
    hostile["record_type"] = "<script>alert(1)</script>"
    payload["nodes"] = [hostile, *nodes[1:]]
    html = render_provenance(payload)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


# ---------------------------------------------------------------------------
# T-VIW-0316
# ---------------------------------------------------------------------------
# id: T-VIW-0316
# title: test_T_VIW_0316_malformed_entries_render_safely
# purpose: malformed payload entries render safe placeholders
# level: fast
# requirement: ELEV-12-I04
# input: a payload whose node entries are not mappings
# expected: the page renders the empty state instead of raising
# risk: a malformed payload crashes the view
# capability: views
@pytest.mark.fast
def test_T_VIW_0316_malformed_entries_render_safely() -> None:
    """T-VIW-0316: malformed entries render safely."""
    payload: dict[str, object] = {
        "nodes": ["not-a-mapping", 7],
        "edges": [],
        "ledger_root": 12,
    }
    html = render_provenance(payload)
    assert "<h1>Provenance</h1>" in html
    assert 'class="root-hash"' in html
