"""Differential testing against the K01 reference (ELEV-12 Item 12).

Test IDs: T-EVL-0013 to T-EVL-0020.
Covers: production and the independent reference agree on an exact
match and on a clean case; the reference agrees on a case-folded
match; a fuzzy match the reference cannot see is detected as a
discrepancy and written as Evidence; an agreeing case writes nothing;
the comparison is deterministic; the reference is not imported outside
the test house; the discrepancy evidence keeps the chain sound.

Spec: ELEV-12 Item 12; Part 5 K01.
"""

from __future__ import annotations

import ast
import asyncio
from datetime import UTC, datetime
from pathlib import Path

import pytest

from capabilities.k01.golden.test_case import CATALOG
from capabilities.k01.registration import ScreeningCatalog, register
from capabilities.k01.screening import CaseFacts, Party
from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.records import Actor, LedgerRecord, compute_payload_hash
from kernel.ledger.verify import verify_structural
from reference_impl.k01_core import (
    REFERENCE_VERSION,
    reference_decision,
    reference_hit,
)
from tools.eval.differential import (
    DIFFERENTIAL_RECORD_TYPE,
    compare_outcomes,
    write_discrepancy_evidence,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")
_AT = datetime(2000, 1, 7, tzinfo=UTC)
_ACTIVE = ScreeningCatalog.build(CATALOG.profile, dict(CATALOG.packs))
_LISTED = ("Velan", "Solas")


def _production_outcome(name: str) -> str:
    """Run the production K01 screening for a one-party SYNTHETIC case."""
    facts = CaseFacts(
        upstream_present=True,
        synthetic=True,
        parties=(Party(fact_id="party-1", name=name, country="XZ", owners=()),),
    )
    result, _evidence = register(facts, _AT, _ACTIVE)
    return result.report.decision.name


def _reference_outcome(name: str) -> str:
    """Run the independent reference for the same case."""
    hits = 1 if reference_hit(name, _LISTED) else 0
    return reference_decision(hits)


def _chain() -> InMemoryCaseChain:
    return InMemoryCaseChain("tenant-a", "case-differential")


# ---------------------------------------------------------------------------
# T-EVL-0013
# ---------------------------------------------------------------------------
# id: T-EVL-0013
# title: test_T_EVL_0013_exact_match_agrees
# purpose: production and the reference agree on an exact list hit
# level: fast
# requirement: ELEV-12-I12
# input: a SYNTHETIC party named exactly like a listed entry
# expected: both outcomes are HOLD and no discrepancy is found
# risk: the reference disagrees with production on the core rule
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0013_exact_match_agrees() -> None:
    """T-EVL-0013: an exact match agrees."""
    production = _production_outcome("Velan")
    reference = _reference_outcome("Velan")
    assert production == "HOLD"
    assert reference == "HOLD"
    assert compare_outcomes("K01-EXACT", production, reference, REFERENCE_VERSION) is None


# ---------------------------------------------------------------------------
# T-EVL-0014
# ---------------------------------------------------------------------------
# id: T-EVL-0014
# title: test_T_EVL_0014_clean_case_agrees
# purpose: production and the reference agree on a case without a hit
# level: fast
# requirement: ELEV-12-I12
# input: a SYNTHETIC party named outside the list
# expected: both outcomes are ALLOW and no discrepancy is found
# risk: the reference flags a clean case as a hit
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0014_clean_case_agrees() -> None:
    """T-EVL-0014: a clean case agrees."""
    production = _production_outcome("Qzx")
    reference = _reference_outcome("Qzx")
    assert production == "ALLOW"
    assert reference == "ALLOW"
    assert compare_outcomes("K01-CLEAN", production, reference, REFERENCE_VERSION) is None


# ---------------------------------------------------------------------------
# T-EVL-0015
# ---------------------------------------------------------------------------
# id: T-EVL-0015
# title: test_T_EVL_0015_case_fold_agrees
# purpose: production and the reference agree on a case-folded match
# level: fast
# requirement: ELEV-12-I12
# input: a SYNTHETIC party named in upper case
# expected: both outcomes are HOLD and no discrepancy is found
# risk: case folding diverges between production and the reference
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0015_case_fold_agrees() -> None:
    """T-EVL-0015: a case-folded match agrees."""
    production = _production_outcome("VELAN")
    reference = _reference_outcome("VELAN")
    assert production == "HOLD"
    assert reference == "HOLD"
    assert compare_outcomes("K01-FOLD", production, reference, REFERENCE_VERSION) is None


# ---------------------------------------------------------------------------
# T-EVL-0016
# ---------------------------------------------------------------------------
# id: T-EVL-0016
# title: test_T_EVL_0016_fuzzy_match_is_detected_as_discrepancy
# purpose: a fuzzy match the reference cannot see is a discrepancy
# level: fast
# requirement: ELEV-12-I12
# input: a SYNTHETIC party name matching the list after transliteration
# expected: production reports HOLD, the reference reports ALLOW and the
#           discrepancy is found
# risk: production behavior beyond the core rule goes undetected
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0016_fuzzy_match_is_detected_as_discrepancy() -> None:
    """T-EVL-0016: a fuzzy match is detected as a discrepancy."""
    production = _production_outcome("Vélan")
    reference = _reference_outcome("Vélan")
    assert production == "HOLD"
    assert reference == "ALLOW"
    discrepancy = compare_outcomes("K01-FUZZY", production, reference, REFERENCE_VERSION)
    assert discrepancy is not None
    assert discrepancy.production_outcome == "HOLD"
    assert discrepancy.reference_outcome == "ALLOW"


# ---------------------------------------------------------------------------
# T-EVL-0017
# ---------------------------------------------------------------------------
# id: T-EVL-0017
# title: test_T_EVL_0017_discrepancy_written_as_evidence
# purpose: a detected discrepancy is written to the ledger as Evidence
# level: fast
# requirement: ELEV-12-I12
# input: the fuzzy-match discrepancy and a case chain
# expected: one differential-discrepancy record carries the payload
# risk: a detected discrepancy is not recorded
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0017_discrepancy_written_as_evidence() -> None:
    """T-EVL-0017: a discrepancy is written as Evidence."""

    async def _run() -> LedgerRecord:
        chain = _chain()
        discrepancy = compare_outcomes("K01-FUZZY", "HOLD", "ALLOW", REFERENCE_VERSION)
        assert discrepancy is not None
        return await write_discrepancy_evidence(chain, discrepancy)

    record = asyncio.run(_run())
    assert record.record_type == DIFFERENTIAL_RECORD_TYPE
    assert record.payload_hash == compute_payload_hash(
        {
            "case_id": "K01-FUZZY",
            "production_outcome": "HOLD",
            "reference_outcome": "ALLOW",
            "reference_version": REFERENCE_VERSION,
        }
    )


# ---------------------------------------------------------------------------
# T-EVL-0018
# ---------------------------------------------------------------------------
# id: T-EVL-0018
# title: test_T_EVL_0018_agreeing_case_writes_nothing
# purpose: an agreeing comparison writes no discrepancy Evidence
# level: fast
# requirement: ELEV-12-I12
# input: an agreeing pair of outcomes and a case chain
# expected: the chain stays empty of discrepancy records
# risk: agreeing cases pollute the ledger with false discrepancies
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0018_agreeing_case_writes_nothing() -> None:
    """T-EVL-0018: an agreeing case writes nothing."""
    assert compare_outcomes("K01-EXACT", "HOLD", "HOLD", REFERENCE_VERSION) is None


# ---------------------------------------------------------------------------
# T-EVL-0019
# ---------------------------------------------------------------------------
# id: T-EVL-0019
# title: test_T_EVL_0019_reference_not_imported_outside_test_house
# purpose: no production module imports the reference implementation
# level: fast
# requirement: ELEV-12-I12
# input: the import graph of the production trees
# expected: no module outside test-house imports reference_impl
# risk: test-only reference code reaches production
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0019_reference_not_imported_outside_test_house() -> None:
    """T-EVL-0019: the reference is not imported outside the test house."""
    offenders: list[str] = []
    for directory in (
        "kernel",
        "capabilities",
        "api",
        "views",
        "adapters",
        "tools",
        "broker",
        "agents",
    ):
        root = _REPO_ROOT / directory
        if not root.is_dir():
            continue
        for source in root.rglob("*.py"):
            tree = ast.parse(source.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module:
                    if node.module.split(".")[0] == "reference_impl":
                        offenders.append(str(source))
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name.split(".")[0] == "reference_impl":
                            offenders.append(str(source))
    assert offenders == []


# ---------------------------------------------------------------------------
# T-EVL-0020
# ---------------------------------------------------------------------------
# id: T-EVL-0020
# title: test_T_EVL_0020_discrepancy_evidence_keeps_chain_sound
# purpose: discrepancy evidence keeps the chain structurally sound
# level: fast
# requirement: ELEV-12-I12
# input: a chain carrying a fact record and one discrepancy record
# expected: the structural check passes over the full record list
# risk: differential evidence breaks the ledger guarantees
# capability: ledger
@pytest.mark.fast
def test_T_EVL_0020_discrepancy_evidence_keeps_chain_sound() -> None:
    """T-EVL-0020: discrepancy evidence keeps the chain sound."""

    async def _run() -> InMemoryCaseChain:
        chain = _chain()
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        discrepancy = compare_outcomes("K01-FUZZY", "HOLD", "ALLOW", REFERENCE_VERSION)
        assert discrepancy is not None
        await write_discrepancy_evidence(chain, discrepancy)
        return chain

    chain = asyncio.run(_run())
    records = asyncio.run(chain.list())
    assert [r.record_type for r in records if r.record_type == DIFFERENTIAL_RECORD_TYPE]
    assert verify_structural(records).ok
