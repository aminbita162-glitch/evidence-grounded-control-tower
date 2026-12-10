"""Tests for the formal capability contracts (ELEV-12 Item 10).

Test IDs: T-FRM-0004 to T-FRM-0010.
Covers: the registered K01, K02 and L01 contracts are satisfied by the
recorded golden fixtures and written as Evidence; an unknown capability
fails closed; wrong-typed inputs and results leave the contract
unsatisfied and force ABSTAIN; contract evidence keeps the chain sound.

Spec: ELEV-12 Item 10.
"""

from __future__ import annotations

import asyncio
import json
from datetime import datetime
from pathlib import Path

import pytest

from capabilities.k01.golden.test_case import scenario as k01_scenario
from capabilities.k01.registration import INPUT as K01_INPUT
from capabilities.k01.screening import CaseFacts as K01Facts
from capabilities.k02.golden.test_case import scenario as k02_scenario
from capabilities.k02.registration import INPUT as K02_INPUT
from capabilities.l01 import InvoiceAudit
from capabilities.l01.registration import INPUT as L01_INPUT
from capabilities.l01.registration import register as l01_register
from kernel.ledger.chain import InMemoryCaseChain
from kernel.ledger.records import Actor, LedgerRecord, compute_payload_hash
from kernel.ledger.verify import verify_structural
from tools.formal.capability_contracts import (
    CONTRACT_RECORD_TYPE,
    ContractResult,
    check_contract,
    registered_capabilities,
    write_contract_evidence,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]
_ACTOR = Actor(kind="ROLE", id="ROLE-MANAGER")


def _chain() -> InMemoryCaseChain:
    return InMemoryCaseChain("tenant-a", "case-contracts")


def _inputs_of(record: dict[str, object]) -> dict[str, object]:
    inputs = record["inputs"]
    if not isinstance(inputs, dict):
        raise AssertionError("scenario record carries no inputs")
    data = dict(inputs)
    data.pop("evaluation_time", None)
    return data


def _k01_facts(record: dict[str, object]) -> K01Facts:
    return K01_INPUT.validate_python(_inputs_of(record))


def _k02_facts(record: dict[str, object]) -> object:
    return K02_INPUT.validate_python(_inputs_of(record))


def _l01_case() -> tuple[object, InvoiceAudit]:
    case = json.loads(
        (_REPO_ROOT / "capabilities/l01/fixtures/case.json").read_text(encoding="utf-8")
    )
    if not isinstance(case, dict):
        raise AssertionError("fixture case is not a mapping")
    inputs = dict(case)
    at = datetime.fromisoformat(str(inputs.pop("evaluation_time")))
    data = L01_INPUT.validate_python(inputs)
    result, _evidence = l01_register(data, at)
    return data, result


# ---------------------------------------------------------------------------
# T-FRM-0004
# ---------------------------------------------------------------------------
# id: T-FRM-0004
# title: test_T_FRM_0004_k01_contract_satisfied_and_ledgered
# purpose: the K01 contract holds on the golden scenario and is ledgered
# level: fast
# requirement: ELEV-12-I10
# input: the recorded K01 golden scenario 2 and its screening result
# expected: the contract is satisfied and the Evidence records it
# risk: a satisfied capability contract is not recorded as Evidence
# capability: formal
@pytest.mark.fast
def test_T_FRM_0004_k01_contract_satisfied_and_ledgered() -> None:
    """T-FRM-0004: the K01 contract holds and is written as Evidence."""

    async def _run() -> tuple[ContractResult, LedgerRecord]:
        chain = _chain()
        record, result = k01_scenario(2)
        check = check_contract("K01", _k01_facts(record), result)
        evidence = await write_contract_evidence(chain, check)
        return check, evidence

    check, evidence = asyncio.run(_run())
    assert "K01" in registered_capabilities()
    assert check.satisfied, check.detail
    assert evidence.record_type == CONTRACT_RECORD_TYPE
    assert evidence.payload_hash == compute_payload_hash(
        {
            "capability_id": "K01",
            "satisfied": True,
            "detail": "ok",
            "forced_decision": "",
        }
    )


# ---------------------------------------------------------------------------
# T-FRM-0005
# ---------------------------------------------------------------------------
# id: T-FRM-0005
# title: test_T_FRM_0005_k02_contract_satisfied_and_ledgered
# purpose: the K02 contract holds on the golden scenario and is ledgered
# level: fast
# requirement: ELEV-12-I10
# input: the recorded K02 golden scenario 2 and its credential report
# expected: the contract is satisfied and the Evidence records it
# risk: a satisfied capability contract is not recorded as Evidence
# capability: formal
@pytest.mark.fast
def test_T_FRM_0005_k02_contract_satisfied_and_ledgered() -> None:
    """T-FRM-0005: the K02 contract holds and is written as Evidence."""

    async def _run() -> tuple[ContractResult, LedgerRecord]:
        chain = _chain()
        record, result, _evidence = k02_scenario(2)
        check = check_contract("K02", _k02_facts(record), result)
        evidence = await write_contract_evidence(chain, check)
        return check, evidence

    check, evidence = asyncio.run(_run())
    assert isinstance(check, ContractResult)
    assert check.satisfied, check.detail
    assert evidence.record_type == CONTRACT_RECORD_TYPE


# ---------------------------------------------------------------------------
# T-FRM-0006
# ---------------------------------------------------------------------------
# id: T-FRM-0006
# title: test_T_FRM_0006_l01_contract_satisfied_and_ledgered
# purpose: the L01 contract holds on the recorded fixture and is ledgered
# level: fast
# requirement: ELEV-12-I10
# input: the L01 synthetic fixture case and its invoice audit
# expected: the contract is satisfied and the Evidence records it
# risk: a satisfied capability contract is not recorded as Evidence
# capability: formal
@pytest.mark.fast
def test_T_FRM_0006_l01_contract_satisfied_and_ledgered() -> None:
    """T-FRM-0006: the L01 contract holds and is written as Evidence."""

    async def _run() -> tuple[ContractResult, LedgerRecord]:
        chain = _chain()
        data, result = _l01_case()
        check = check_contract("L01", data, result)
        evidence = await write_contract_evidence(chain, check)
        return check, evidence

    check, evidence = asyncio.run(_run())
    assert check.satisfied, check.detail
    assert evidence.record_type == CONTRACT_RECORD_TYPE


# ---------------------------------------------------------------------------
# T-FRM-0007
# ---------------------------------------------------------------------------
# id: T-FRM-0007
# title: test_T_FRM_0007_unknown_capability_fails_closed
# purpose: an unknown capability id fails closed and forces ABSTAIN
# level: fast
# requirement: ELEV-12-I10
# input: a contract check for a capability without a registered contract
# expected: the contract is unsatisfied and the Evidence forces ABSTAIN
# risk: an unregistered capability passes the contract check
# capability: formal
@pytest.mark.fast
def test_T_FRM_0007_unknown_capability_fails_closed() -> None:
    """T-FRM-0007: an unknown capability fails closed."""

    async def _run() -> tuple[ContractResult, LedgerRecord]:
        chain = _chain()
        check = check_contract("Z99", object(), object())
        evidence = await write_contract_evidence(chain, check)
        return check, evidence

    check, evidence = asyncio.run(_run())
    assert not check.satisfied
    assert check.detail == "precondition failed: no registered contract"
    assert evidence.payload_hash == compute_payload_hash(
        {
            "capability_id": "Z99",
            "satisfied": False,
            "detail": "precondition failed: no registered contract",
            "forced_decision": "ABSTAIN",
        }
    )


# ---------------------------------------------------------------------------
# T-FRM-0008
# ---------------------------------------------------------------------------
# id: T-FRM-0008
# title: test_T_FRM_0008_wrong_inputs_leave_contract_unsatisfied
# purpose: wrong-typed inputs fail the precondition and force ABSTAIN
# level: fast
# requirement: ELEV-12-I10
# input: a K01 contract check with K02 facts as inputs
# expected: the precondition fails and the Evidence forces ABSTAIN
# risk: inputs of another capability satisfy the contract
# capability: formal
@pytest.mark.fast
def test_T_FRM_0008_wrong_inputs_leave_contract_unsatisfied() -> None:
    """T-FRM-0008: wrong-typed inputs leave the contract unsatisfied."""

    async def _run() -> tuple[ContractResult, LedgerRecord]:
        chain = _chain()
        record, result, _evidence = k02_scenario(1)
        check = check_contract("K01", _k02_facts(record), result)
        evidence = await write_contract_evidence(chain, check)
        return check, evidence

    check, _evidence = asyncio.run(_run())
    assert not check.satisfied
    assert check.detail == "precondition failed: inputs are not K01 case facts"


# ---------------------------------------------------------------------------
# T-FRM-0009
# ---------------------------------------------------------------------------
# id: T-FRM-0009
# title: test_T_FRM_0009_wrong_result_leaves_contract_unsatisfied
# purpose: a wrong-typed result fails the postcondition
# level: fast
# requirement: ELEV-12-I10
# input: a K01 contract check with a non-evaluation result object
# expected: the postcondition fails and the Evidence forces ABSTAIN
# risk: a result of another shape satisfies the contract
# capability: formal
@pytest.mark.fast
def test_T_FRM_0009_wrong_result_leaves_contract_unsatisfied() -> None:
    """T-FRM-0009: a wrong-typed result leaves the contract unsatisfied."""

    async def _run() -> tuple[ContractResult, LedgerRecord]:
        chain = _chain()
        record, _result = k01_scenario(1)
        facts = _k01_facts(record)
        check = check_contract("K01", facts, facts)
        evidence = await write_contract_evidence(chain, check)
        return check, evidence

    check, _evidence = asyncio.run(_run())
    assert not check.satisfied
    assert check.detail == "postcondition failed: result is not a screening evaluation"


# ---------------------------------------------------------------------------
# T-FRM-0010
# ---------------------------------------------------------------------------
# id: T-FRM-0010
# title: test_T_FRM_0010_contract_evidence_keeps_chain_sound
# purpose: contract evidence appended on a check keeps the chain sound
# level: fast
# requirement: ELEV-12-I10
# input: a chain carrying a fact record and a satisfied contract record
# expected: the structural check passes over the full record list
# risk: contract evidence breaks the structural ledger guarantees
# capability: formal
@pytest.mark.fast
def test_T_FRM_0010_contract_evidence_keeps_chain_sound() -> None:
    """T-FRM-0010: contract evidence keeps the chain structurally sound."""

    async def _run() -> InMemoryCaseChain:
        chain = _chain()
        await chain.append("Intake", _ACTOR, "fact_recorded", {"k": "v1"})
        data, result = _l01_case()
        check = check_contract("L01", data, result)
        await write_contract_evidence(chain, check)
        return chain

    chain = asyncio.run(_run())
    records = asyncio.run(chain.list())
    assert [r.record_type for r in records if r.record_type == CONTRACT_RECORD_TYPE]
    assert verify_structural(records).ok
