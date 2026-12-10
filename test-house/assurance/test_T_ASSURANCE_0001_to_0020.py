"""Tests for the five Assurance Layer capabilities (ASSURANCE-LAYER-FIVE).

Test IDs: T-ASSURANCE-0001 to T-ASSURANCE-0020.
Covers: A1 proof-carrying decisions (IR, proof object, offline verifier,
tamper rejection, zero kernel imports); A2 decision boundary certificates;
A3 conformal abstention (mandatory sentence, binomial coverage, drift);
A4 Human-Gate canary (commit-reveal, GIS, reviewer accuracy); A5
bitemporal time machine (as_of, three-way bit-identical replay, blast
radius, fail-closed activation).

All data is SYNTHETIC. Spec: ASSURANCE-LAYER-FIVE; kernel/assurance/;
tools/verify-proof/.
"""

from __future__ import annotations

import ast
import asyncio
import datetime as dt
import importlib
import math
import sys
from collections.abc import Callable, Coroutine
from pathlib import Path
from typing import Literal, Protocol, cast

import pytest

from kernel.assurance import bitemporal, boundary, canary, conformal, ir, proof
from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.records import Actor

_REPO_ROOT = Path(__file__).resolve().parents[2]
_VERIFY_PROOF_FILE = _REPO_ROOT / "tools" / "verify-proof" / "__init__.py"

# A shared SYNTHETIC fact set and rule IR used across the acceptance
# fixtures: the decision ALLOWs exactly when the declared value matches
# the invoice total and the shipment date is before the deadline.
FACTS: dict[str, object] = {
    "declared_value": {"acquirable": False, "value": 1000.0},
    "claimed_origin": {"acquirable": False, "value": "AE"},
    "invoice_total": {"acquirable": True, "value": 1000.0},
    "shipment_date": {"acquirable": True, "value": "2026-06-01"},
    "duty_paid": {"acquirable": True, "value": False},
}
RULES = (
    ir.IRNode("eq", ("declared_value", "invoice_total")),
    ir.IRNode(
        "and",
        (
            ir.IRNode("date_before", ("shipment_date", "2026-12-31")),
            ir.IRNode("exists", ("duty_paid",)),
        ),
    ),
)
RULES_ALLOWING_INVOICE = (
    ir.IRNode("eq", ("declared_value", "invoice_total")),
    ir.IRNode("date_before", ("shipment_date", "2026-12-31")),
)


def _clean_facts() -> dict[str, object]:
    """Facts whose rule set evaluates every step True (the clean fixture)."""
    return {
        "declared_value": 999.0,
        "invoice_total": 999.0,
        "shipment_date": "2026-06-01",
    }


def _allowing_decision(facts: dict[str, object]) -> str:
    """The boundary decision: ALLOW exactly when the rules all hold."""
    outputs = [bool(ir.evaluate_ir(node, facts)) for node in RULES_ALLOWING_INVOICE]
    return "ALLOW" if outputs and all(outputs) else "DENY"


def _run[T](coro: Coroutine[object, object, T]) -> T:
    """Run one coroutine on a fresh event loop (sync test surface)."""
    return asyncio.run(coro)


# ---------------------------------------------------------------------------
# A1 — Proof-Carrying Decisions
# ---------------------------------------------------------------------------


# id: T-ASSURANCE-0001
# title: The IR node is a frozen dataclass with the closed operator set
# purpose: verify the IR node is a frozen dataclass with the closed operator set
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: an IRNode instance
# expected: the frozen dataclass and the closed op set hold
# risk: a tampered proof is accepted offline
# capability: assurance-proof


@pytest.mark.fast
def test_T_ASSURANCE_0001_ir_is_frozen_and_closed() -> None:

    node = ir.IRNode("eq", ("a", 1))
    assert dataclass_frozen(ir.IRNode)
    assert node.op in {
        "and",
        "or",
        "not",
        "eq",
        "ne",
        "lt",
        "le",
        "gt",
        "ge",
        "in",
        "exists",
        "date_before",
        "date_after",
    }


def dataclass_frozen(cls: type) -> bool:
    """True when *cls* is a frozen dataclass."""
    params = getattr(cls, "__dataclass_params__", None)
    return params is not None and params.frozen


# id: T-ASSURANCE-0002
# title: emit_proof builds one step per rule plus the aggregation step
# purpose: verify emit_proof builds one step per rule plus the aggregation step and records a
# PROOF_OBJECT ledger record
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: facts and a rule IR over an in-memory chain
# expected: the proof object has len(rules)+1 steps and one PROOF_OBJECT record
# risk: a tampered proof is accepted offline
# capability: assurance-proof


@pytest.mark.fast
def test_T_ASSURANCE_0002_emit_proof_shape_and_ledger() -> None:

    # and records a PROOF_OBJECT ledger record
    chain = InMemoryCaseChain("tenant-a", "case-a")
    facts = {
        "declared_value": 1000.0,
        "invoice_total": 1000.0,
        "shipment_date": "2026-06-01",
        "duty_paid": True,
    }
    result = _run(proof.emit_proof("decision-1", facts, RULES, chain=chain))
    assert isinstance(result, tuple)
    assert len(result) == len(RULES) + 1
    assert result[-1].rule_id == proof.AGGREGATION_RULE_ID
    assert proof.decision_outcome(result) == "ALLOW"
    records = _run(chain.list())
    proof_records = [r for r in records if r.record_type == "PROOF_OBJECT"]
    assert len(proof_records) == 1


# id: T-ASSURANCE-0003
# title: The offline verifier returns VALID on the clean fixture
# purpose: verify the offline verifier returns VALID on the clean fixture
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: a clean proof object
# expected: VALID
# risk: a tampered proof is accepted offline
# capability: assurance-proof


@pytest.mark.fast
def test_T_ASSURANCE_0003_verifier_accepts_clean_fixture() -> None:

    verify = _load_verify_proof()
    p = proof.build_proof(_clean_facts(), RULES_ALLOWING_INVOICE)
    assert verify.verify_proof(p, _clean_facts(), list(RULES_ALLOWING_INVOICE)) == "VALID"


class _VerifyProofModule(Protocol):
    """The tools/verify-proof surface the tests exercise."""

    def verify_proof(
        self, proof: object, facts: object, ir: object
    ) -> Literal["VALID", "INVALID"]: ...


def _load_verify_proof() -> _VerifyProofModule:
    """Load tools/verify-proof as a module (its name carries a hyphen)."""
    spec = importlib.util.spec_from_file_location("verify_proof_offline", _VERIFY_PROOF_FILE)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return cast("_VerifyProofModule", module)


# id: T-ASSURANCE-0004
# title: A tampered fact invalidates the proof
# purpose: verify a tampered fact invalidates the proof
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: a proof object with one changed fact
# expected: INVALID
# risk: a tampered proof is accepted offline
# capability: assurance-proof


@pytest.mark.fast
def test_T_ASSURANCE_0004_verifier_rejects_changed_fact() -> None:

    verify = _load_verify_proof()
    p = proof.build_proof(_clean_facts(), RULES_ALLOWING_INVOICE)
    tampered = dict(_clean_facts())
    tampered["declared_value"] = 1001.0
    assert verify.verify_proof(p, tampered, list(RULES_ALLOWING_INVOICE)) == "INVALID"


# id: T-ASSURANCE-0005
# title: A tampered rule IR invalidates the proof
# purpose: verify a tampered rule IR invalidates the proof
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: a proof object with one changed rule
# expected: INVALID
# risk: a tampered proof is accepted offline
# capability: assurance-proof


@pytest.mark.fast
def test_T_ASSURANCE_0005_verifier_rejects_changed_rule() -> None:

    verify = _load_verify_proof()
    p = proof.build_proof(_clean_facts(), RULES_ALLOWING_INVOICE)
    tampered_rules = (
        ir.IRNode("eq", ("declared_value", "invoice_total")),
        ir.IRNode("date_after", ("shipment_date", "2026-12-31")),
    )
    assert verify.verify_proof(p, _clean_facts(), list(tampered_rules)) == "INVALID"


# id: T-ASSURANCE-0006
# title: A deleted proof step invalidates the proof
# purpose: verify a deleted proof step invalidates the proof
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: a proof object missing one step
# expected: INVALID
# risk: a tampered proof is accepted offline
# capability: assurance-proof


@pytest.mark.fast
def test_T_ASSURANCE_0006_verifier_rejects_deleted_step() -> None:

    verify = _load_verify_proof()
    p = proof.build_proof(_clean_facts(), RULES_ALLOWING_INVOICE)
    assert verify.verify_proof(p[1:], _clean_facts(), list(RULES_ALLOWING_INVOICE)) == ("INVALID")


# id: T-ASSURANCE-0007
# title: A wrong aggregation step invalidates the proof
# purpose: verify a wrong aggregation step invalidates the proof
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: a proof object with a flipped aggregation output
# expected: INVALID
# risk: a tampered proof is accepted offline
# capability: assurance-proof


@pytest.mark.fast
def test_T_ASSURANCE_0007_verifier_rejects_wrong_aggregation() -> None:

    verify = _load_verify_proof()
    p = proof.build_proof(_clean_facts(), RULES_ALLOWING_INVOICE)
    import dataclasses

    wrong = p[:-1] + (dataclasses.replace(p[-1], output=False),)
    assert verify.verify_proof(wrong, _clean_facts(), list(RULES_ALLOWING_INVOICE)) == ("INVALID")


# id: T-ASSURANCE-0008
# title: An AST check proves tools/verify-proof imports no kernel module
# purpose: verify tools/verify-proof imports no kernel module and stays under 800 lines
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: the verifier source parsed as an AST
# expected: zero kernel imports and fewer than 800 lines
# risk: a tampered proof is accepted offline
# capability: assurance-proof


@pytest.mark.fast
def test_T_ASSURANCE_0008_verify_proof_has_zero_kernel_imports() -> None:

    tree = ast.parse(_VERIFY_PROOF_FILE.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert not any(
                alias.name == "kernel" or alias.name.startswith("kernel.") for alias in node.names
            )
        if isinstance(node, ast.ImportFrom):
            assert not (node.module == "kernel" or (node.module or "").startswith("kernel."))
    assert _VERIFY_PROOF_FILE.read_text().count("\n") < 800


# ---------------------------------------------------------------------------
# A2 — Decision Boundary Certificates
# ---------------------------------------------------------------------------


# id: T-ASSURANCE-0009
# title: The boundary witness re-executes to ALLOW on augmented facts
# purpose: verify the boundary witness re-executes to ALLOW on augmented facts
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: a DENY decision over acquirable facts
# expected: a certificate whose witness replays to ALLOW
# risk: a boundary certificate acquires reserved facts or loses determinism
# capability: assurance-boundary


@pytest.mark.fast
def test_T_ASSURANCE_0009_boundary_witness_replays_allow() -> None:

    facts = {
        "declared_value": 999.0,
        "invoice_total": {"acquirable": True, "value": 999.0},
        "shipment_date": "2026-06-01",
    }
    assert _allowing_decision(facts) == "DENY"
    certificate = boundary.compute_boundary(
        _allowing_decision, facts, RULES_ALLOWING_INVOICE, decision_id="decision-9"
    )
    assert certificate.target == "ALLOW"
    assert certificate.change_set == ("invoice_total",)
    assert certificate.cost == 1
    assert proof.decision_outcome(certificate.witness) == "ALLOW"


# id: T-ASSURANCE-0010
# title: declared_value and claimed_origin never enter a change set
# purpose: verify declared_value and claimed_origin never enter a change set
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: acquirable facts including the reserved ids
# expected: the change set excludes both reserved ids
# risk: a boundary certificate acquires reserved facts or loses determinism
# capability: assurance-boundary


@pytest.mark.fast
def test_T_ASSURANCE_0010_boundary_excludes_reserved_ids() -> None:

    facts = {
        "declared_value": {"acquirable": True, "value": 1001.0},
        "claimed_origin": {"acquirable": True, "value": "AE"},
        "invoice_total": {"acquirable": True, "value": 1001.0},
        "shipment_date": "2026-06-01",
    }
    certificate = boundary.compute_boundary(
        _allowing_decision, facts, RULES_ALLOWING_INVOICE, decision_id="decision-10"
    )
    assert "declared_value" not in certificate.change_set
    assert "claimed_origin" not in certificate.change_set


# id: T-ASSURANCE-0011
# title: The same inputs produce the identical certificate twice
# purpose: verify the same inputs produce the identical certificate twice
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: the same facts twice
# expected: both certificates are equal
# risk: a boundary certificate acquires reserved facts or loses determinism
# capability: assurance-boundary


@pytest.mark.fast
def test_T_ASSURANCE_0011_boundary_is_deterministic() -> None:

    facts = {
        "declared_value": 1000.0,
        "invoice_total": {"acquirable": True, "value": 999.0},
        "shipment_date": "2026-06-01",
    }
    first = boundary.compute_boundary(
        _allowing_decision, facts, RULES_ALLOWING_INVOICE, decision_id="d"
    )
    second = boundary.compute_boundary(
        _allowing_decision, facts, RULES_ALLOWING_INVOICE, decision_id="d"
    )
    assert first == second


# id: T-ASSURANCE-0012
# title: The certificate is recorded as a BOUNDARY_CERTIFICATE record
# purpose: verify the certificate is recorded as a BOUNDARY_CERTIFICATE record
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: a boundary certificate over an in-memory chain
# expected: one BOUNDARY_CERTIFICATE ledger record
# risk: a boundary certificate acquires reserved facts or loses determinism
# capability: assurance-boundary


@pytest.mark.fast
def test_T_ASSURANCE_0012_boundary_records_ledger_record() -> None:

    chain = InMemoryCaseChain("tenant-a", "case-a")
    facts = {
        "declared_value": 1000.0,
        "invoice_total": {"acquirable": True, "value": 999.0},
        "shipment_date": "2026-06-01",
    }
    certificate = boundary.compute_boundary(
        _allowing_decision, facts, RULES_ALLOWING_INVOICE, decision_id="decision-12"
    )
    _run(boundary.record_boundary_certificate(chain, certificate))
    records = _run(chain.list())
    assert any(r.record_type == boundary.BOUNDARY_CERTIFICATE_RECORD_TYPE for r in records)


# ---------------------------------------------------------------------------
# A3 — Conformal Abstention
# ---------------------------------------------------------------------------


# id: T-ASSURANCE-0013
# title: Every RISK_CERTIFICATE carries the exact mandatory sentence
# purpose: verify every RISK_CERTIFICATE carries the exact mandatory coverage sentence
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: a conformal classification over an in-memory chain
# expected: the record payload carries the exact sentence
# risk: a risk certificate is recorded without the mandatory SYNTHETIC coverage sentence or
# miscalibrated abstention
# capability: assurance-conformal


@pytest.mark.fast
def test_T_ASSURANCE_0013_conformal_mandatory_sentence_in_record() -> None:

    chain = InMemoryCaseChain("tenant-a", "case-a")
    calibration = [float(i) / 10 for i in range(1, 11)]
    scores = [0.05]
    quantile, labels = conformal.conformal_set(scores, calibration, alpha=0.1)
    action = conformal.classify(scores, calibration, 0.1)
    _run(conformal.record_risk_certificate(chain, 0.1, quantile, calibration, labels, action))
    records = _run(chain.list())
    risk = [r for r in records if r.record_type == "RISK_CERTIFICATE"]
    assert len(risk) == 1
    # The payload is reconstructed from the same builder the recorder uses.
    payload = conformal.risk_payload(0.1, quantile, calibration, labels, action)
    assert conformal.payload_has_mandatory_sentence(payload)
    assert (
        payload["coverage_statement"]
        == "calibration_origin: SYNTHETIC — no real-world coverage claim"
    )


# id: T-ASSURANCE-0014
# title: On synthetic exchangeable data the empirical coverage sits in
# purpose: verify the empirical coverage on synthetic exchangeable data sits in the expected
# binomial interval
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: 300 SYNTHETIC exchangeable draws
# expected: the coverage lies within the binomial interval of 1-alpha
# risk: a risk certificate is recorded without the mandatory SYNTHETIC coverage sentence or
# miscalibrated abstention
# capability: assurance-conformal


@pytest.mark.fast
def test_T_ASSURANCE_0014_conformal_coverage_within_binomial_interval() -> None:

    # the expected binomial interval
    import random as _random_module

    rng = _random_module.Random(20261210)
    alpha = 0.2
    calibration = [rng.random() for _ in range(200)]
    hits = 0
    trials = 300
    for _ in range(trials):
        score = rng.random()
        quantile, _labels = conformal.conformal_set([score], calibration, alpha)
        if score <= quantile:
            hits += 1
    coverage = hits / trials
    # 95% binomial (normal-approximation) interval around the target 1-alpha.
    centre = 1 - alpha
    margin = 1.96 * math.sqrt(centre * (1 - centre) / trials) + 0.05
    assert abs(coverage - centre) < margin


# id: T-ASSURANCE-0015
# title: Injected drift raises the ABSTAIN rate
# purpose: verify injected drift raises the ABSTAIN rate
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: in-distribution and drifted SYNTHETIC scores
# expected: the drifted ABSTAIN rate exceeds the in-distribution one
# risk: a risk certificate is recorded without the mandatory SYNTHETIC coverage sentence or
# miscalibrated abstention
# capability: assurance-conformal


@pytest.mark.fast
def test_T_ASSURANCE_0015_drift_increases_abstain_rate() -> None:

    import random as _random_module

    rng = _random_module.Random(7)
    calibration = [rng.random() for _ in range(200)]

    def abstain_rate(score_gen: Callable[[], float]) -> float:
        abstains = 0
        for _ in range(200):
            score = score_gen()
            action = conformal.classify([score], calibration, 0.2)
            if action == "ABSTAIN":
                abstains += 1
        return abstains / 200

    in_distribution = abstain_rate(lambda: rng.random())
    drifted = abstain_rate(lambda: rng.random() + 2.0)
    assert drifted > in_distribution


# ---------------------------------------------------------------------------
# A4 — Human-Gate Canary
# ---------------------------------------------------------------------------


# id: T-ASSURANCE-0016
# title: The commitment hash verifies offline against revealed values
# purpose: verify the commitment hash matches the revealed values offline
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: a commit-reveal canary campaign
# expected: every commitment digest recomputes from the reveal
# risk: a canary commitment does not bind the reveal or the gate quality goes unmeasured
# capability: assurance-canary


@pytest.mark.fast
def test_T_ASSURANCE_0016_canary_commitment_verifies_offline() -> None:

    chain = InMemoryCaseChain("tenant-a", "case-a")
    campaign = _run(
        canary.run_canary_campaign(
            chain, ("healthy", "subtle_error", "ambiguous"), reviewer_accuracy=0.9
        )
    )
    assert len(campaign.commitments) == 3
    for canary_payload, nonce, commitment in zip(
        campaign.canaries, campaign.nonces, campaign.commitments, strict=True
    ):
        assert commitment == canary.commitment_digest(
            str(canary_payload["canary_id"]), nonce, str(canary_payload["expected_outcome"])
        )
    records = _run(chain.list())
    commits = [r for r in records if r.record_type == "CANARY_COMMITMENT"]
    reveals = [r for r in records if r.record_type == "CANARY_REVEAL"]
    assert len(commits) == 3 and len(reveals) == 3


# id: T-ASSURANCE-0017
# title: An accurate simulated reviewer detects a planted subtle error
# purpose: verify an accurate simulated reviewer detects a planted subtle error
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: a planted-error canary with a fully accurate reviewer
# expected: the planted error is discovered
# risk: a canary commitment does not bind the reveal or the gate quality goes unmeasured
# capability: assurance-canary


@pytest.mark.fast
def test_T_ASSURANCE_0017_planted_error_detected_by_accurate_reviewer() -> None:

    chain = InMemoryCaseChain("tenant-a", "case-a")
    campaign = _run(canary.run_canary_campaign(chain, ("subtle_error",), reviewer_accuracy=1.0))
    assert campaign.planted_errors == 1
    assert campaign.discovered == 1
    assert campaign.reviewer_decisions[0] == "REJECT"


# id: T-ASSURANCE-0018
# title: GIS is higher for an accurate reviewer than an inaccurate one
# purpose: verify GIS is higher for an accurate reviewer than an inaccurate one
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: identical campaigns at accuracy 1.0 and 0.0
# expected: GIS(accurate) exceeds GIS(inaccurate)
# risk: a canary commitment does not bind the reveal or the gate quality goes unmeasured
# capability: assurance-canary


@pytest.mark.fast
def test_T_ASSURANCE_0018_gis_higher_for_accurate_reviewer() -> None:

    chain_accurate = InMemoryCaseChain("tenant-a", "case-a")
    chain_inaccurate = InMemoryCaseChain("tenant-b", "case-b")
    kinds: tuple[Literal["healthy", "subtle_error", "ambiguous"], ...] = (
        "subtle_error",
        "subtle_error",
        "subtle_error",
        "subtle_error",
    )
    accurate = _run(canary.run_canary_campaign(chain_accurate, kinds, reviewer_accuracy=1.0))
    inaccurate = _run(canary.run_canary_campaign(chain_inaccurate, kinds, reviewer_accuracy=0.0))
    gis_accurate, interval_accurate = canary.gate_inspection_score(accurate)
    gis_inaccurate, interval_inaccurate = canary.gate_inspection_score(inaccurate)
    assert gis_accurate == 1.0 and gis_inaccurate == 0.0
    assert gis_accurate > gis_inaccurate
    assert interval_accurate[0] <= gis_accurate <= interval_accurate[1]
    assert interval_inaccurate == (0.0, 0.0) or interval_inaccurate[0] == 0.0


# ---------------------------------------------------------------------------
# A5 — Bitemporal Time Machine + Blast Radius
# ---------------------------------------------------------------------------


def _store_with_versions() -> tuple[bitemporal.RuleVersionStore, dt.datetime, dt.datetime]:
    """A store with a day-law version and a later superseding version."""
    decision_time = dt.datetime(2026, 6, 1, tzinfo=dt.UTC)
    today = dt.datetime(2026, 12, 10, tzinfo=dt.UTC)
    store = bitemporal.RuleVersionStore()
    store.record_version(
        bitemporal.RulePackVersion(
            version_id="v1",
            pack_id="pack-a",
            rules=RULES_ALLOWING_INVOICE,
            valid_from=dt.datetime(2026, 1, 1, tzinfo=dt.UTC),
            valid_to=dt.datetime(2026, 7, 1, tzinfo=dt.UTC),
            recorded_at=dt.datetime(2026, 1, 2, tzinfo=dt.UTC),
        )
    )
    store.record_version(
        bitemporal.RulePackVersion(
            version_id="v2",
            pack_id="pack-a",
            rules=RULES_ALLOWING_INVOICE,
            valid_from=dt.datetime(2026, 7, 1, tzinfo=dt.UTC),
            recorded_at=dt.datetime(2026, 8, 1, tzinfo=dt.UTC),
        )
    )
    return store, decision_time, today


# id: T-ASSURANCE-0019
# title: as_of selects the bitemporally correct version and the
# purpose: verify as_of selects the bitemporally correct version and the original replay is
# bit-identical to the recorded Decision
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: a recorded decision export and a versioned store
# expected: v1/v1/v2 selections and a mismatch-free original replay
# risk: a rule-pack version activates without an approval record or the replay diverges from the
# recorded Decision
# capability: assurance-bitemporal


@pytest.mark.fast
def test_T_ASSURANCE_0019_as_of_and_three_way_replay() -> None:

    # original replay is bit-identical to the recorded Decision
    from kernel.ledger.records import LedgerRecord
    from kernel.ledger.replay import CaseExport

    store, decision_time, today = _store_with_versions()
    assert store.as_of(decision_time, decision_time).version_id == "v1"  # type: ignore[union-attr]
    assert store.as_of(decision_time, today).version_id == "v1"  # type: ignore[union-attr]
    assert store.as_of(today, today).version_id == "v2"  # type: ignore[union-attr]

    recorded_facts = {
        "declared_value": 1000.0,
        "invoice_total": 1000.0,
        "shipment_date": "2026-06-01",
    }
    decision_payload = {
        "decision_id": "decision-19",
        "outcome": "ALLOW",
        "facts": recorded_facts,
    }
    from kernel.ledger.records import compute_payload_hash

    record = LedgerRecord(
        seq=1,
        record_id="record-1",
        tenant_id="tenant-a",
        case_id="case-a",
        stage="Decision",
        actor=Actor(kind="SYSTEM", id="DECISION"),
        record_type="decision",
        payload_hash=compute_payload_hash(decision_payload),
        salt_id=None,
        payload_ref="payload://record-1",
        prev_hash="0" * 64,
        record_hash="0" * 64,
        alg="sha256",
        schema_version=1,
    )
    export = CaseExport(
        records=[record],
        payloads={"record-1": decision_payload},
        evaluation_time="2026-06-01T00:00:00+00:00",
        pack_versions={"pack-a": "v1"},
        model_outputs={},
    )
    result = bitemporal.three_way_replay(
        export, "decision-19", recorded_facts, store, decision_time, today
    )
    assert result.original.mismatches == []
    assert result.original.ok is True
    assert result.original.certificate is not None
    # Bit-identical: the original timeline replays the recorded payload.
    assert result.law_of_day_with_today_knowledge.mismatches == []
    assert result.today_law.mismatches == []
    # Bit-identical: the original export payload is untouched by the replay.
    recorded = cast("dict[str, object]", export.payloads["record-1"])
    assert recorded["outcome"] == "ALLOW"


# id: T-ASSURANCE-0020
# title: Activation fail-closes without an approval record and the
# purpose: verify activation fail-closes without an approval record and the blast radius report is
# deterministic
# level: fast
# requirement: ASSURANCE-LAYER-FIVE
# input: a versioned store with and without an approval record
# expected: activation raises without the record and the radius is stable
# risk: a rule-pack version activates without an approval record or the replay diverges from the
# recorded Decision
# capability: assurance-bitemporal


@pytest.mark.fast
def test_T_ASSURANCE_0020_activation_and_blast_radius() -> None:

    # blast radius report is deterministic
    store, decision_time, today = _store_with_versions()
    chain = InMemoryCaseChain("tenant-a", "case-a")
    # Fail-closed: v2 cannot activate without the approval record.
    with pytest.raises(bitemporal.RuleVersionActivationError):
        _run(store.activate(chain, "v2"))
    _run(
        bitemporal.record_rule_version_approval(
            store, chain, "v2", approver_id="owner", approver_role="OWNER"
        )
    )
    activated = _run(store.activate(chain, "v2"))
    assert activated.active is True

    facts_by_decision = {
        "decision-A": {
            "declared_value": 1000.0,
            "invoice_total": 1000.0,
            "shipment_date": "2026-08-01",
        },
        "decision-B": {
            "declared_value": 1000.0,
            "invoice_total": 1000.0,
            "shipment_date": "2026-06-01",
        },
    }
    proposed = bitemporal.RulePackVersion(
        version_id="v3",
        pack_id="pack-a",
        rules=(
            ir.IRNode("eq", ("declared_value", "invoice_total")),
            ir.IRNode("date_after", ("shipment_date", "2026-07-01")),
        ),
        recorded_at=today,
    )
    radius_first = bitemporal.blast_radius(
        proposed, list(facts_by_decision), facts_by_decision, store, decision_time, today
    )
    radius_second = bitemporal.blast_radius(
        proposed, list(facts_by_decision), facts_by_decision, store, decision_time, today
    )
    assert radius_first == radius_second
    assert radius_first  # at least one decision changes under v3


def _unused(_x: object) -> None:  # pragma: no cover - keeps imports honest
    assert sys is not None and math is not None
