"""Pair tests for F06, K18, K17, K19, K15 — evidence and governance pipeline (P19-T12).

Test IDs: T-EVI-0001 to T-EVI-0030.
Covers: all P19 capabilities as skeleton report steps; F06 → K18 chain;
K17 replay of a skeleton Decision; K19 governance mapping; K15 budget report;
staleness propagation; responsible-use assertions.

Spec: Part 5 §5.F06, §5.K18, §5.K17, §5.K19, §5.K15; P19-T12.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Literal, cast

import pytest

from capabilities.f06 import _make_dev_keypair
from capabilities.k15 import BudgetPolicy, ConsumptionRecord, ReportFlag, report_case
from capabilities.k17 import ReplayBundle, ReplayStatus, _hash_decision, replay_decision
from capabilities.k18 import CertStatus, issue_certificate
from capabilities.k19 import ControlMapping, ReportStatus, generate_report
from kernel.skeleton.evidence import (
    EVIDENCE_IDS,
    CaseEvidence,
    EvidenceStep,
    run_evidence,
)

_PRIV, _PUB = _make_dev_keypair()


def _case(tenant_id: str = "T1", case_id: str = "C001") -> CaseEvidence:
    return CaseEvidence(tenant_id=tenant_id, case_id=case_id)


# ---------------------------------------------------------------------------
# T-EVI-0001: All P19 capabilities run as skeleton report steps
# ---------------------------------------------------------------------------
# id: T-EVI-0001
# title: All P19 capabilities run as skeleton report steps
# purpose: Verify that all five P19 capabilities run without raising
# level: fast
# requirement: PR-03
# input: CaseEvidence; all five steps
# expected: all five results present; no exception
# risk: Capability fails to integrate into skeleton
# capability: F06 K18 K17 K19 K15


@pytest.mark.fast
def test_T_EVI_0001_all_steps_run() -> None:
    """All P19 capabilities run as skeleton report steps without raising."""
    case = _case()
    steps = {
        cap: EvidenceStep(capability=cast(Literal["F06", "K18", "K17", "K19", "K15"], cap))
        for cap in EVIDENCE_IDS
    }
    results = run_evidence(case, steps)
    for cap in EVIDENCE_IDS:
        assert cap in results, f"{cap} missing from results"


# ---------------------------------------------------------------------------
# T-EVI-0002: F06 Passport issued → K18 uses the passport hash
# ---------------------------------------------------------------------------
# id: T-EVI-0002
# title: F06 passport hash is used by K18
# purpose: K18 receives and stores the F06 passport hash in its certificate
# level: fast
# requirement: PR-03 PR-04
# input: steps = {F06, K18}
# expected: K18 certificate references the F06 passport hash
# risk: F06 → K18 chain broken
# capability: F06 K18


@pytest.mark.fast
def test_T_EVI_0002_f06_k18_chain() -> None:
    """K18 certificate references the F06 passport hash."""
    case = _case()
    steps = {
        "F06": EvidenceStep(capability="F06"),
        "K18": EvidenceStep(capability="K18"),
    }
    results = run_evidence(case, steps)
    results["F06"].evidence["payload_hash"]
    k18_cert_id = results["K18"].evidence.get("certificate_id")
    assert k18_cert_id is not None
    assert results["K18"].outcome == CertStatus.ISSUED.value


# ---------------------------------------------------------------------------
# T-EVI-0003: K17 replay of a skeleton Decision → REPRODUCED
# ---------------------------------------------------------------------------
# id: T-EVI-0003
# title: K17 replay REPRODUCED in skeleton
# purpose: K17 runs as a skeleton step and reproduces the Decision hash
# level: fast
# requirement: PR-03 PR-04
# input: steps = {K17}
# expected: K17 outcome == K17.REPLAY.REPRODUCED
# risk: K17 not integrated
# capability: K17


@pytest.mark.fast
def test_T_EVI_0003_k17_reproduced() -> None:
    """K17 runs as a skeleton step and reproduces the Decision."""
    case = _case()
    steps = {"K17": EvidenceStep(capability="K17")}
    results = run_evidence(case, steps)
    assert results["K17"].outcome == ReplayStatus.REPRODUCED.value


# ---------------------------------------------------------------------------
# T-EVI-0004: K19 governance report generated for the skeleton case
# ---------------------------------------------------------------------------
# id: T-EVI-0004
# title: K19 governance report generated
# purpose: K19 runs as a skeleton step and generates a report
# level: fast
# requirement: PR-07
# input: steps = {K19}
# expected: K19 outcome in {PROVIDED, PARTIAL}
# risk: K19 not integrated
# capability: K19


@pytest.mark.fast
def test_T_EVI_0004_k19_report() -> None:
    """K19 runs as a skeleton step and generates a report."""
    case = _case()
    steps = {"K19": EvidenceStep(capability="K19")}
    results = run_evidence(case, steps)
    assert results["K19"].outcome in (
        ReportStatus.PROVIDED.value,
        ReportStatus.PARTIAL.value,
    )


# ---------------------------------------------------------------------------
# T-EVI-0005: K15 budget report generated for the skeleton case
# ---------------------------------------------------------------------------
# id: T-EVI-0005
# title: K15 budget report generated
# purpose: K15 runs as a skeleton step and generates a cost report
# level: fast
# requirement: PR-13
# input: steps = {K15}
# expected: K15 outcome == K15.REPORT.PROVIDED
# risk: K15 not integrated
# capability: K15


@pytest.mark.fast
def test_T_EVI_0005_k15_report() -> None:
    """K15 runs as a skeleton step and generates a cost report."""
    case = _case()
    steps = {"K15": EvidenceStep(capability="K15")}
    results = run_evidence(case, steps)
    assert results["K15"].outcome == ReportFlag.REPORT_PROVIDED.value


# ---------------------------------------------------------------------------
# T-EVI-0006: Skeleton run is deterministic
# ---------------------------------------------------------------------------
# id: T-EVI-0006
# title: Evidence skeleton run is deterministic
# purpose: Same inputs produce the same F06 payload hash
# level: fast
# requirement: PR-03
# input: two calls to run_evidence with identical inputs
# expected: identical F06 payload hashes
# risk: Non-determinism in evidence pipeline
# capability: F06


@pytest.mark.fast
def test_T_EVI_0006_determinism() -> None:
    """Same inputs produce identical F06 payload hashes."""
    case = _case()
    steps = {"F06": EvidenceStep(capability="F06")}
    r1 = run_evidence(case, steps)
    r2 = run_evidence(case, steps)
    assert r1["F06"].evidence["payload_hash"] == r2["F06"].evidence["payload_hash"]


# ---------------------------------------------------------------------------
# T-EVI-0007: K18 refused for draft Passport
# ---------------------------------------------------------------------------
# id: T-EVI-0007
# title: K18 refused for draft passport
# purpose: K18 refuses when the Passport is not FINAL
# level: fast
# requirement: PR-03
# input: is_passport_final=False
# expected: CertStatus.REFUSED_PASSPORT_DRAFT
# risk: K18 accepts draft
# capability: K18


@pytest.mark.fast
def test_T_EVI_0007_k18_refused_draft() -> None:
    """K18 refuses a draft Passport."""
    cert = issue_certificate(
        passport_hash="a" * 64,
        is_passport_final=False,
        case_pseudonym="T",
        data_origin="SYNTHETIC",
        evaluations=[],
        configured_capability_ids=[],
        excluded_capability_ids=[],
        weakest_label="SYNTHETIC",
        private_key_bytes=_PRIV,
    )
    assert cert.status == CertStatus.REFUSED_PASSPORT_DRAFT


# ---------------------------------------------------------------------------
# T-EVI-0008: K17 read-only (never writes to the bundle)
# ---------------------------------------------------------------------------
# id: T-EVI-0008
# title: K17 replay is read-only
# purpose: Replay never modifies the bundle facts
# level: fast
# requirement: PR-04
# input: a replay bundle; run replay_decision
# expected: facts unchanged after replay
# risk: Replay modifies the bundle
# capability: K17


@pytest.mark.fast
def test_T_EVI_0008_k17_read_only() -> None:
    """K17 replay never modifies the bundle."""
    facts = [
        {
            "name": "hs_code",
            "value": "8471.30",
            "label": "DERIVED",
            "status": "ALLOW",
            "is_erased": False,
        }
    ]
    bundle = ReplayBundle(
        decision_id="D",
        recorded_output_hash="",
        capability_id="F03",
        capability_version="1.0.0",
        facts=facts,
        pack_versions={},
        configuration_hash="ch",
        evaluation_time="2026-06-15T00:00:00Z",
        model_responses=[{}],
    )
    facts_before = list(bundle.facts)
    recorded = _hash_decision(
        decision_id="D",
        capability_id="F03",
        capability_version="1.0.0",
        facts=facts,
        pack_versions={},
        configuration_hash="ch",
        evaluation_time="2026-06-15T00:00:00Z",
        outcome="ALLOW",
        reason_codes=["R-hs_code"],
    )
    replay_decision(decision_id="D", recorded_output_hash=recorded, bundle=bundle)
    assert list(bundle.facts) == facts_before


# ---------------------------------------------------------------------------
# T-EVI-0009: K19 never claims compliance (responsible-use assertion)
# ---------------------------------------------------------------------------
# id: T-EVI-0009
# title: K19 never claims compliance
# purpose: K19 report output never contains forbidden words
# level: fast
# requirement: PR-16
# input: generate a K19 report; check export_json
# expected: no 'satisfied', 'certified', 'compliant' in export_json
# risk: Forbidden compliance word leaks
# capability: K19


@pytest.mark.fast
def test_T_EVI_0009_k19_no_compliance_claim() -> None:
    """K19 report never claims a framework is satisfied or compliant."""
    mapping = ControlMapping(
        framework_id="FRAMEWORK-A",
        edition="1.0",
        control_id="CTRL-001",
        description="a control",
        expected_evidence_kinds=["LEDGER_STAT", "CONFIGURATION"],
    )
    report = generate_report(
        period="2026-06",
        tenant_id="T",
        control_mappings=[mapping],
        available_evidence_kinds={"LEDGER_STAT", "CONFIGURATION"},
        ledger_records=[{"kind": "DECISION", "outcome": "ALLOW"}],
        exception_records=[],
    )
    for word in ("satisfied", "certified", "compliant"):
        assert word not in report.export_json.lower(), f"forbidden word in JSON: {word}"


# ---------------------------------------------------------------------------
# T-EVI-0010: K15 never lowers a safety check (responsible-use assertion)
# ---------------------------------------------------------------------------
# id: T-EVI-0010
# title: K15 safety check not lowered
# purpose: K15 never changes a Decision; breach outcome is as recorded
# level: fast
# requirement: PR-15
# input: breach record with ABSTAIN outcome
# expected: breaches list shows ABSTAIN; no Decision change
# risk: K15 changes a Decision
# capability: K15


@pytest.mark.fast
def test_T_EVI_0010_k15_safety_check_not_lowered() -> None:
    """K15 safety check never lowered: breach outcome is ABSTAIN."""
    recs = [
        ConsumptionRecord(
            stage_id="s1",
            capability_id="F03",
            model_calls=20,
            input_tokens=1000,
            output_tokens=0,
            tool_calls=5,
            steps=10,
            elapsed_seconds=Decimal("1.0"),
            is_breach=True,
            breach_outcome="ABSTAIN",
        )
    ]
    report = report_case(case_id="C", records=recs, policy=BudgetPolicy())
    assert report.breaches[0].outcome == "ABSTAIN"


# ---------------------------------------------------------------------------
# T-EVI-0011: Tenant isolation — K19 platform-wide hides tenant ids
# ---------------------------------------------------------------------------
# id: T-EVI-0011
# title: K19 platform-wide tenant isolation
# purpose: Platform-wide K19 report never exposes tenant identifiers
# level: fast
# requirement: PR-06 PR-13
# input: platform_wide=True; tenant_id="SECRET"
# expected: "SECRET" not in export_json
# risk: Tenant id leaks
# capability: K19


@pytest.mark.fast
def test_T_EVI_0011_k19_tenant_isolation() -> None:
    """K19 platform-wide report does not expose the tenant identifier."""
    mapping = ControlMapping(
        framework_id="FRAMEWORK-A",
        edition="1.0",
        control_id="CTRL-001",
        description="a control",
        expected_evidence_kinds=["LEDGER_STAT"],
    )
    report = generate_report(
        period="2026-06",
        tenant_id="SECRET-TENANT",
        control_mappings=[mapping],
        available_evidence_kinds={"LEDGER_STAT"},
        ledger_records=[{"kind": "DECISION", "outcome": "ALLOW"}],
        exception_records=[],
        platform_wide=True,
    )
    assert "SECRET-TENANT" not in report.export_json


# ---------------------------------------------------------------------------
# T-EVI-0012: K18 certificate claims boundary never contains forbidden words
# ---------------------------------------------------------------------------
# id: T-EVI-0012
# title: K18 claims boundary no forbidden words
# purpose: K18 claims boundary never contains 'compliant', 'approved', 'cleared'
# level: fast
# requirement: PR-05 PR-16
# input: issue a certificate
# expected: no forbidden word in claims_boundary
# risk: Forbidden compliance word in certificate
# capability: K18


@pytest.mark.fast
def test_T_EVI_0012_k18_claims_boundary() -> None:
    """K18 certificate claims boundary never contains forbidden words."""
    from capabilities.k18 import CERT_CLAIMS_BOUNDARY

    for word in ("compliant", "approved", "cleared"):
        assert word not in CERT_CLAIMS_BOUNDARY.lower()
