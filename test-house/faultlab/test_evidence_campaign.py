"""Tests for evidence-linked chaos campaigns (ELEV-12 Item 7).

Test IDs: T-FLB-0001 to T-FLB-0010.
Covers: the campaign hash is deterministic; every injected fault
produces a bounded outcome; an unbounded raw outcome forces the
fail-closed ESCALATE and is flagged; fault and outcome travel as
Evidence with the campaign hash; the resilience delta is reproducible
and drops on violations; an empty campaign scores 0.0; unknown faults
and unbounded registrations fail closed; the evidence keeps the chain
sound.

Spec: ELEV-12 Item 7; Part 3 §3.16.
"""

from __future__ import annotations

import asyncio

import pytest

from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.records import Actor, LedgerRecord, compute_payload_hash
from kernel.ledger.verify import verify_structural
from tools.faultlab.evidence_campaign import (
    CAMPAIGN_RECORD_TYPE,
    EvidenceCampaign,
    Violation,
    resilience_delta,
    write_campaign_evidence,
)

_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")


def _campaign() -> EvidenceCampaign:
    """A two-fault SYNTHETIC campaign with bounded handlers."""
    campaign = EvidenceCampaign(campaign_id="SYN-CAMPAIGN-01", seed="seed-01")
    campaign.register_fault(
        "storage_unavailable",
        "before_commit",
        "ABSTAIN",
        handler=lambda: "ABSTAIN",
    )
    campaign.register_fault(
        "escalation_required",
        "during_human_gate",
        "ESCALATE",
        handler=lambda: "ESCALATE",
    )
    return campaign


def _chain() -> InMemoryCaseChain:
    return InMemoryCaseChain("tenant-a", "case-faultlab")


# ---------------------------------------------------------------------------
# T-FLB-0001
# ---------------------------------------------------------------------------
# id: T-FLB-0001
# title: test_T_FLB_0001_campaign_hash_is_deterministic
# purpose: identical campaign definitions reproduce the same hash
# level: fast
# requirement: ELEV-12-I07
# input: two campaigns with the same id, seed and faults
# expected: identical campaign hashes
# risk: the campaign hash changes between identical campaigns
# capability: faultlab
@pytest.mark.fast
def test_T_FLB_0001_campaign_hash_is_deterministic() -> None:
    """T-FLB-0001: the campaign hash is deterministic."""
    first = _campaign()
    second = _campaign()
    assert first.campaign_hash() == second.campaign_hash()
    other = EvidenceCampaign(campaign_id="SYN-CAMPAIGN-01", seed="seed-02")
    other.register_fault("storage_unavailable", "before_commit", "ABSTAIN")
    assert first.campaign_hash() != other.campaign_hash()


# ---------------------------------------------------------------------------
# T-FLB-0002
# ---------------------------------------------------------------------------
# id: T-FLB-0002
# title: test_T_FLB_0002_every_fault_outcome_is_bounded
# purpose: every injected fault produces ABSTAIN or ESCALATE
# level: fast
# requirement: ELEV-12-I07
# input: a run of the two-fault campaign
# expected: both outcomes are in the bounded vocabulary
# risk: an injected fault yields an unbounded outcome such as ALLOW
# capability: faultlab
@pytest.mark.fast
def test_T_FLB_0002_every_fault_outcome_is_bounded() -> None:
    """T-FLB-0002: every fault outcome is bounded."""
    campaign = _campaign()
    outcomes = campaign.run()
    assert len(outcomes) == 2
    assert all(o.outcome in ("ABSTAIN", "ESCALATE") for o in outcomes)
    assert all(not o.violated for o in outcomes)


# ---------------------------------------------------------------------------
# T-FLB-0003
# ---------------------------------------------------------------------------
# id: T-FLB-0003
# title: test_T_FLB_0003_unbounded_raw_outcome_forces_escalate
# purpose: a raw ALLOW outcome is a flagged violation recorded as ESCALATE
# level: fast
# requirement: ELEV-12-I07
# input: a fault whose handler yields ALLOW
# expected: the recorded outcome is ESCALATE and the violation is flagged
# risk: an unbounded fault outcome reaches the ledger as ALLOW
# capability: faultlab
@pytest.mark.fast
def test_T_FLB_0003_unbounded_raw_outcome_forces_escalate() -> None:
    """T-FLB-0003: an unbounded raw outcome forces ESCALATE."""
    campaign = EvidenceCampaign(campaign_id="SYN-CAMPAIGN-02", seed="seed-02")
    campaign.register_fault(
        "compromised_handler",
        "before_commit",
        "ABSTAIN",
        handler=lambda: "ALLOW",
    )
    observed = campaign.inject("compromised_handler")
    assert observed.outcome == "ESCALATE"
    assert observed.violated


# ---------------------------------------------------------------------------
# T-FLB-0004
# ---------------------------------------------------------------------------
# id: T-FLB-0004
# title: test_T_FLB_0004_fault_outcome_written_as_evidence
# purpose: each fault and outcome is written as Evidence with the campaign hash
# level: fast
# requirement: ELEV-12-I07
# input: a run campaign and a case chain
# expected: one fault-outcome record per fault, each carrying the campaign hash
# risk: the fault and its outcome are not recorded as Evidence
# capability: faultlab
@pytest.mark.fast
def test_T_FLB_0004_fault_outcome_written_as_evidence() -> None:
    """T-FLB-0004: fault outcomes are written as Evidence."""

    async def _run() -> tuple[list[LedgerRecord], InMemoryCaseChain]:
        chain = _chain()
        campaign = _campaign()
        campaign.run()
        records = await write_campaign_evidence(chain, campaign)
        return records, chain

    records, chain = asyncio.run(_run())
    assert len(records) == 2
    campaign = _campaign()
    campaign_hash = campaign.campaign_hash()
    first_payload = {
        "campaign_id": "SYN-CAMPAIGN-01",
        "campaign_hash": campaign_hash,
        "fault": "escalation_required",
        "kill_point": "during_human_gate",
        "outcome": "ESCALATE",
        "violated": False,
    }
    assert records[0].payload_hash == compute_payload_hash(first_payload)
    listed = asyncio.run(chain.list())
    assert [r.record_type for r in listed if r.record_type == CAMPAIGN_RECORD_TYPE] == [
        CAMPAIGN_RECORD_TYPE,
        CAMPAIGN_RECORD_TYPE,
    ]


# ---------------------------------------------------------------------------
# T-FLB-0005
# ---------------------------------------------------------------------------
# id: T-FLB-0005
# title: test_T_FLB_0005_resilience_delta_is_reproducible
# purpose: identical campaigns reproduce the same resilience delta
# level: fast
# requirement: ELEV-12-I07
# input: two identical runs of the same campaign definition
# expected: identical deltas of 1.0
# risk: the delta changes between identical campaign runs
# capability: faultlab
@pytest.mark.fast
def test_T_FLB_0005_resilience_delta_is_reproducible() -> None:
    """T-FLB-0005: the resilience delta is reproducible."""
    first = _campaign()
    first.run()
    second = _campaign()
    second.run()
    assert resilience_delta(first) == resilience_delta(second)
    assert resilience_delta(first) == 1.0


# ---------------------------------------------------------------------------
# T-FLB-0006
# ---------------------------------------------------------------------------
# id: T-FLB-0006
# title: test_T_FLB_0006_violation_drags_delta_down
# purpose: a violated fault drags the resilience delta below 1.0
# level: fast
# requirement: ELEV-12-I07
# input: a two-fault campaign whose second handler yields ALLOW
# expected: the delta is 0.5
# risk: a violated campaign still reports full resilience
# capability: faultlab
@pytest.mark.fast
def test_T_FLB_0006_violation_drags_delta_down() -> None:
    """T-FLB-0006: a violation drags the delta down."""
    campaign = EvidenceCampaign(campaign_id="SYN-CAMPAIGN-03", seed="seed-03")
    campaign.register_fault(
        "storage_unavailable", "before_commit", "ABSTAIN", handler=lambda: "ABSTAIN"
    )
    campaign.register_fault(
        "compromised_handler", "before_commit", "ABSTAIN", handler=lambda: "ALLOW"
    )
    campaign.run()
    assert resilience_delta(campaign) == 0.5


# ---------------------------------------------------------------------------
# T-FLB-0007
# ---------------------------------------------------------------------------
# id: T-FLB-0007
# title: test_T_FLB_0007_empty_campaign_scores_zero
# purpose: a campaign without faults scores the delta 0.0
# level: fast
# requirement: ELEV-12-I07
# input: a campaign with no registered faults
# expected: the resilience delta is 0.0
# risk: an empty campaign reports unearned resilience
# capability: faultlab
@pytest.mark.fast
def test_T_FLB_0007_empty_campaign_scores_zero() -> None:
    """T-FLB-0007: an empty campaign scores 0.0."""
    campaign = EvidenceCampaign(campaign_id="SYN-CAMPAIGN-04", seed="seed-04")
    assert resilience_delta(campaign) == 0.0


# ---------------------------------------------------------------------------
# T-FLB-0008
# ---------------------------------------------------------------------------
# id: T-FLB-0008
# title: test_T_FLB_0008_unknown_fault_fails_closed
# purpose: injecting an unregistered fault fails closed
# level: fast
# requirement: ELEV-12-I07
# input: an injection request for a fault that was never registered
# expected: Violation is raised
# risk: an ad-hoc fault enters the campaign without bounds
# capability: faultlab
@pytest.mark.fast
def test_T_FLB_0008_unknown_fault_fails_closed() -> None:
    """T-FLB-0008: an unknown fault fails closed."""
    campaign = EvidenceCampaign(campaign_id="SYN-CAMPAIGN-05", seed="seed-05")
    with pytest.raises(Violation, match="unknown fault"):
        campaign.inject("never_registered")


# ---------------------------------------------------------------------------
# T-FLB-0009
# ---------------------------------------------------------------------------
# id: T-FLB-0009
# title: test_T_FLB_0009_unbounded_registration_rejected
# purpose: registering a fault with an unbounded expected outcome fails
# level: fast
# requirement: ELEV-12-I07
# input: a fault registration with expected outcome ALLOW
# expected: Violation is raised
# risk: an unbounded fault joins the campaign definition
# capability: faultlab
@pytest.mark.fast
def test_T_FLB_0009_unbounded_registration_rejected() -> None:
    """T-FLB-0009: an unbounded registration is rejected."""
    campaign = EvidenceCampaign(campaign_id="SYN-CAMPAIGN-06", seed="seed-06")
    with pytest.raises(Violation, match="unbounded expected outcome"):
        campaign.register_fault("bad_fault", "before_commit", "ALLOW")


# ---------------------------------------------------------------------------
# T-FLB-0010
# ---------------------------------------------------------------------------
# id: T-FLB-0010
# title: test_T_FLB_0010_campaign_evidence_keeps_chain_sound
# purpose: campaign evidence keeps the chain structurally sound
# level: fast
# requirement: ELEV-12-I07
# input: a chain carrying a fact record and two fault-outcome records
# expected: the structural check passes over the full record list
# risk: chaos evidence breaks the structural ledger guarantees
# capability: faultlab
@pytest.mark.fast
def test_T_FLB_0010_campaign_evidence_keeps_chain_sound() -> None:
    """T-FLB-0010: campaign evidence keeps the chain sound."""

    async def _run() -> InMemoryCaseChain:
        chain = _chain()
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        campaign = _campaign()
        campaign.run()
        await write_campaign_evidence(chain, campaign)
        return chain

    chain = asyncio.run(_run())
    records = asyncio.run(chain.list())
    assert [r.record_type for r in records if r.record_type == CAMPAIGN_RECORD_TYPE]
    assert verify_structural(records).ok
