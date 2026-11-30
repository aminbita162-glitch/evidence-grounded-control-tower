"""Typed ports for the evidence and governance stages (P19-T12).

This module exposes lightweight adapters for F06, K18, K17, K19 and K15 so
the walking skeleton can include them as report steps without importing
capability internals.

Spec: Part 6 §6.11, §6.19; P19-T12.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Literal

from capabilities.f06 import (
    ApprovalRecord,
    DecisionRecord,
    SignedCheckpoint,
    _make_dev_keypair,
    compute_merkle_root,
    issue_passport,
)
from capabilities.k15 import (
    BudgetPolicy,
    ConsumptionRecord,
    report_case,
)
from capabilities.k17 import ReplayBundle, replay_decision
from capabilities.k18 import EvaluationRecord, issue_certificate

EVIDENCE_IDS = ("F06", "K18", "K17", "K19", "K15")

# DEV key pair for the skeleton; never persisted
_SKEL_PRIV, _SKEL_PUB = _make_dev_keypair()


@dataclass(frozen=True)
class EvidenceStep:
    """A single evidence or governance step in the skeleton."""

    capability: Literal["F06", "K18", "K17", "K19", "K15"]
    label: str = "SYNTHETIC"


@dataclass(frozen=True)
class CaseEvidence:
    """Case inputs for the evidence steps."""

    tenant_id: str
    case_id: str
    record_hashes: list[str] = field(default_factory=list)
    decisions: list[DecisionRecord] = field(default_factory=list)
    approvals: list[ApprovalRecord] = field(default_factory=list)
    capability_versions: dict[str, str] = field(default_factory=dict)
    pack_versions: dict[str, str] = field(default_factory=dict)
    configuration_hash: str = "skel-conf-hash"
    evaluation_time: str = "2026-06-15T00:00:00Z"


@dataclass(frozen=True)
class EvidenceStepResult:
    """Result of a single evidence or governance step."""

    capability: str
    outcome: str
    evidence: dict[str, object]


def run_evidence(
    case: CaseEvidence,
    steps: dict[str, EvidenceStep],
) -> dict[str, EvidenceStepResult]:
    """Run the evidence steps for a case and return results per capability.

    None of these steps changes a Decision; all are advisory report steps.
    """
    import hashlib

    results: dict[str, EvidenceStepResult] = {}

    for cap_id, _step in steps.items():
        if cap_id == "F06":
            rec_hashes = case.record_hashes or [
                hashlib.sha256(f"skel-r{i}".encode()).hexdigest() for i in range(2)
            ]
            root = compute_merkle_root(rec_hashes)
            cp = SignedCheckpoint(
                chain_id="skel-chain",
                tree_size=len(rec_hashes),
                root_hash=root,
                system_chain_position=0,
                recorded_instant=case.evaluation_time,
                key_id="skel-key",
                signature="skel-sig",
            )
            passport = issue_passport(
                case_id=case.case_id,
                tenant_pseudonym=f"pseu-{case.tenant_id}",
                data_origin="SYNTHETIC",
                is_draft=False,
                record_hashes=rec_hashes,
                checkpoint=cp,
                decisions=case.decisions,
                approvals=case.approvals,
                capability_versions=case.capability_versions,
                pack_versions=case.pack_versions,
                configuration_hash=case.configuration_hash,
                personal_field_commitments={},
                private_key_bytes=_SKEL_PRIV,
            )
            results[cap_id] = EvidenceStepResult(
                capability=cap_id,
                outcome=passport.status.value,
                evidence={
                    "passport_id": passport.payload.passport_id,
                    "payload_hash": passport.payload_hash,
                    "is_draft": passport.payload.is_draft,
                },
            )

        elif cap_id == "K18":
            # Need the F06 passport hash; use a fixed one if F06 not in steps
            ph = results.get("F06")
            passport_hash = ph.evidence["payload_hash"] if ph else "a" * 64
            evs = [
                EvaluationRecord(
                    capability_id="F03",
                    capability_version="1.0.0",
                    evaluation_time=case.evaluation_time,
                    pack_versions={},
                    outcome="ALLOW",
                    record_hash="rec-hash-k18",
                    stale=False,
                )
            ]
            cert = issue_certificate(
                passport_hash=str(passport_hash),
                is_passport_final=True,
                case_pseudonym=f"pseu-{case.case_id}",
                data_origin="SYNTHETIC",
                evaluations=evs,
                configured_capability_ids=["F03"],
                excluded_capability_ids=[],
                weakest_label="SYNTHETIC",
                private_key_bytes=_SKEL_PRIV,
                issue_time=case.evaluation_time,
            )
            results[cap_id] = EvidenceStepResult(
                capability=cap_id,
                outcome=cert.status.value,
                evidence={"certificate_id": cert.payload.certificate_id},
            )

        elif cap_id == "K17":
            import hashlib

            facts: list[dict[str, object]] = [
                {
                    "name": "hs_code",
                    "value": "8471.30",
                    "label": "SYNTHETIC",
                    "status": "ALLOW",
                    "is_erased": False,
                }
            ]
            from capabilities.k17 import _hash_decision

            outcome = "ALLOW"
            reason_codes = ["R-hs_code"]
            rec_hash = _hash_decision(
                decision_id=case.case_id,
                capability_id="F03",
                capability_version="1.0.0",
                facts=facts,
                pack_versions={},
                configuration_hash=case.configuration_hash,
                evaluation_time=case.evaluation_time,
                outcome=outcome,
                reason_codes=reason_codes,
            )
            bundle = ReplayBundle(
                decision_id=case.case_id,
                recorded_output_hash=rec_hash,
                capability_id="F03",
                capability_version="1.0.0",
                facts=facts,
                pack_versions={},
                configuration_hash=case.configuration_hash,
                evaluation_time=case.evaluation_time,
                model_responses=[{}],
            )
            replay = replay_decision(
                decision_id=case.case_id,
                recorded_output_hash=rec_hash,
                bundle=bundle,
            )
            results[cap_id] = EvidenceStepResult(
                capability=cap_id,
                outcome=replay.status.value,
                evidence={
                    "ledger_verified": replay.ledger_verified,
                    "view_record_id": replay.view_record_id,
                },
            )

        elif cap_id == "K19":
            from capabilities.k19 import ControlMapping, generate_report

            mapping = ControlMapping(
                framework_id="FRAMEWORK-SKEL",
                edition="1.0",
                control_id="CTRL-001",
                description="skeleton control",
                expected_evidence_kinds=["LEDGER_STAT"],
            )
            ledger_records: list[dict[str, object]] = [{"kind": "DECISION", "outcome": "ALLOW"}]
            report = generate_report(
                period="2026-06",
                tenant_id=case.tenant_id,
                control_mappings=[mapping],
                available_evidence_kinds={"LEDGER_STAT"},
                ledger_records=ledger_records,
                exception_records=[],
            )
            results[cap_id] = EvidenceStepResult(
                capability=cap_id,
                outcome=report.status.value,
                evidence={"gaps": report.gaps},
            )

        elif cap_id == "K15":
            recs = [
                ConsumptionRecord(
                    stage_id="s1",
                    capability_id="F03",
                    model_calls=2,
                    input_tokens=5000,
                    output_tokens=2000,
                    tool_calls=5,
                    steps=10,
                    elapsed_seconds=Decimal("1.0"),
                )
            ]
            cr = report_case(
                case_id=case.case_id,
                records=recs,
                policy=BudgetPolicy(),
            )
            results[cap_id] = EvidenceStepResult(
                capability=cap_id,
                outcome=cr.status.value,
                evidence={
                    "flags": [f.value for f in cr.flags],
                    "cost": str(cr.cost) if cr.cost is not None else None,
                },
            )

    return results
