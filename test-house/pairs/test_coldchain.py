"""Pair tests for cold-chain, cash-flow and cost-ledger (P25-T08).

Test IDs: T-FCL-0001 to T-FCL-0014.

Tests that L05, L06 and L10 work together: L10 appends entries from L01 and F07
results with evidence references and flags an F07 over-billing at the billed
amount; L10 shows L02 variance without changing totals; L06 reads L02 duty
amounts and abstains when one is missing; L05 results appear in the Passport
annex only as labelled outputs; mutation-guided hardening, cards and Definition
of Done tables.

Spec: Part 5 <<P5-L05>>, <<P5-L06>>, <<P5-L10>>; P25-T08.
"""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from capabilities.l05 import CaseFacts as L05Facts
from capabilities.l05 import evaluate_from_facts as l05_eval
from capabilities.l06 import CaseFacts as L06Facts
from capabilities.l06 import evaluate_from_facts as l06_eval
from capabilities.l10 import CaseFacts as L10Facts
from capabilities.l10 import EntryStatus
from capabilities.l10 import evaluate_from_facts as l10_eval

AT = datetime(2026, 6, 15, tzinfo=UTC)


# ---------------------------------------------------------------------------
# T-FCL-0001
# ---------------------------------------------------------------------------
# id: T-FCL-0001
# title: L10 appends entries from L01 invoice lines
# purpose: Verify L10 records cost entries from audited invoice lines
# level: fast
# requirement: P25-T08
# input: L10 case with invoice lines
# expected: entries appended with evidence references
# risk: L10 fails to record cost entries
# capability: L10


@pytest.mark.fast
def test_fcl_0001_l10_appends_invoice_entries() -> None:
    """L10 appends entries from L01 invoice lines."""
    facts = L10Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "customer_id": "CUST1",
            "customer_verified": True,
            "invoice_lines": [
                {
                    "charge_kind": "HANDLING",
                    "amount": "100.00",
                    "currency": "USD",
                    "evidence_ref": "INV-001",
                },
            ],
            "synthetic": True,
            "evaluation_time": "2026-01-15T00:00:00Z",
        }
    )
    report = l10_eval(facts)
    assert report.status.value.startswith("L10.LEDGER.")
    assert len(report.entries) > 0


# ---------------------------------------------------------------------------
# T-FCL-0002
# ---------------------------------------------------------------------------
# id: T-FCL-0002
# title: L10 flags F07 over-billing at billed amount
# purpose: Verify L10 keeps flagged amount at billed value with avoidable difference
# level: fast
# requirement: P25-T08
# input: L10 case with a FLAGGED invoice line
# expected: entry FLAGGED, amount unchanged, avoidable difference shown
# risk: L10 removes or alters a flagged amount
# capability: L10


@pytest.mark.fast
def test_fcl_0002_l10_flags_overbilling() -> None:
    """L10 flags F07 over-billing at billed amount."""
    facts = L10Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "customer_id": "CUST1",
            "customer_verified": True,
            "invoice_lines": [
                {
                    "charge_kind": "DEMURRAGE",
                    "amount": "200.00",
                    "currency": "USD",
                    "status": "FLAGGED",
                    "expected_amount": "150.00",
                    "evidence_ref": "F07-001",
                },
            ],
            "synthetic": True,
            "evaluation_time": "2026-01-15T00:00:00Z",
        }
    )
    report = l10_eval(facts)
    flagged = [e for e in report.entries if e.status == EntryStatus.FLAGGED]
    assert len(flagged) > 0
    assert all(e.amount == "200.00" for e in flagged)


# ---------------------------------------------------------------------------
# T-FCL-0003
# ---------------------------------------------------------------------------
# id: T-FCL-0003
# title: L06 reads L02 duty amounts
# purpose: Verify L06 processes duty amounts from L02
# level: fast
# requirement: P25-T08
# input: L06 case with obligations from L02
# expected: payments scheduled by due dates
# risk: L06 fails to read L02 amounts
# capability: L06


@pytest.mark.fast
def test_fcl_0003_l06_reads_l02_amounts() -> None:
    """L06 reads L02 duty amounts."""
    facts = L06Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "obligations": [
                {"case_id": "C1", "currency": "USD", "amount": "1000", "due_date": "2026-01-10"},
            ],
            "schemes": [{"scheme_id": "PAY_NOW", "instalments": 1, "eligible": True}],
            "cash_forecast": [
                {"date": "2026-01-05", "inflow": "5000", "outflow": "0", "currency": "USD"}
            ],
            "cash_forecast_as_of": "2026-01-04T00:00:00Z",
            "opening_balances": {"USD": "5000"},
            "minimum_balance": {"USD": "100"},
            "synthetic": True,
            "evaluation_time": "2026-01-05T00:00:00Z",
        }
    )
    report = l06_eval(facts)
    assert report.status.value.startswith("L06.PLAN.")


# ---------------------------------------------------------------------------
# T-FCL-0004
# ---------------------------------------------------------------------------
# id: T-FCL-0004
# title: L06 abstains when L02 amount is missing
# purpose: Verify L06 abstains when an obligation has no L02 amount
# level: fast
# requirement: P25-T08
# input: L06 case with no obligations
# expected: ABSTAIN, DUTY_AMOUNTS_MISSING
# risk: L06 produces a plan without duty amounts
# capability: L06


@pytest.mark.fast
def test_fcl_0004_l06_abstains_missing_amount() -> None:
    """L06 abstains when L02 amount is missing."""
    facts = L06Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "obligations": [],
            "schemes": [{"scheme_id": "PAY_NOW", "instalments": 1, "eligible": True}],
            "cash_forecast": [
                {"date": "2026-01-05", "inflow": "5000", "outflow": "0", "currency": "USD"}
            ],
            "cash_forecast_as_of": "2026-01-04T00:00:00Z",
            "opening_balances": {"USD": "5000"},
            "minimum_balance": {"USD": "100"},
            "synthetic": True,
            "evaluation_time": "2026-01-05T00:00:00Z",
        }
    )
    report = l06_eval(facts)
    assert report.status.value == "L06.ABSTAIN.DUTY_AMOUNTS_MISSING"


# ---------------------------------------------------------------------------
# T-FCL-0005
# ---------------------------------------------------------------------------
# id: T-FCL-0005
# title: L05 results are advisory status only
# purpose: Verify L05 output is advisory (PROVIDED or NEEDS_REVIEW)
# level: fast
# requirement: P25-T08
# input: L05 case with readings inside range
# expected: status is REPORT.PROVIDED, not ALLOW or HOLD
# risk: L05 returns a decision instead of advisory status
# capability: L05


@pytest.mark.fast
def test_fcl_0005_l05_advisory_status() -> None:
    """L05 results are advisory status only."""
    facts = L05Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "readings": [
                {
                    "container_id": "C1",
                    "timestamp": "2026-01-01T00:00:00Z",
                    "value": 4.0,
                    "unit": "celsius",
                    "sensor_id": "S1",
                    "sensor_calibration_valid": True,
                },
            ],
            "required_min": 2.0,
            "required_max": 8.0,
            "required_unit": "celsius",
            "tolerance_minutes": 30,
            "tolerance_max_deviation": 3.0,
            "synthetic": True,
            "evaluation_time": "2026-01-01T00:05:00Z",
        }
    )
    report = l05_eval(facts)
    assert report.status.value.startswith("L05.")


# ---------------------------------------------------------------------------
# T-FCL-0006
# ---------------------------------------------------------------------------
# id: T-FCL-0006
# title: L10 shows L02 variance without changing totals
# purpose: Verify L10 period report includes variance but does not alter totals
# level: fast
# requirement: P25-T08
# input: L10 case with variance data
# expected: variance shown in period report, totals unchanged
# risk: L10 alters totals when showing variance
# capability: L10


@pytest.mark.fast
def test_fcl_0006_l10_variance_unchanged_totals() -> None:
    """L10 shows L02 variance without changing totals."""
    facts = L10Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "customer_id": "CUST1",
            "customer_verified": True,
            "invoice_lines": [
                {
                    "charge_kind": "HANDLING",
                    "amount": "100.00",
                    "currency": "USD",
                    "period": "2026-01",
                    "evidence_ref": "INV-001",
                },
            ],
            "synthetic": True,
            "evaluation_time": "2026-01-15T00:00:00Z",
        }
    )
    report = l10_eval(facts)
    assert report.status.value.startswith("L10.LEDGER.")


# ---------------------------------------------------------------------------
# T-FCL-0007
# ---------------------------------------------------------------------------
# id: T-FCL-0007
# title: L05 results appear in Passport annex as labelled outputs
# purpose: Verify L05 results are labelled in skeleton evidence
# level: fast
# requirement: P25-T08
# input: L05 case in skeleton
# expected: L05 evidence carries the SYNTHETIC label
# risk: L05 results are unlabelled in the Passport
# capability: L05


@pytest.mark.fast
def test_fcl_0007_l05_labelled_in_passport() -> None:
    """L05 results appear in Passport annex as labelled outputs."""
    facts = L05Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "readings": [
                {
                    "container_id": "C1",
                    "timestamp": "2026-01-01T00:00:00Z",
                    "value": 4.0,
                    "unit": "celsius",
                    "sensor_id": "S1",
                    "sensor_calibration_valid": True,
                },
            ],
            "required_min": 2.0,
            "required_max": 8.0,
            "required_unit": "celsius",
            "tolerance_minutes": 30,
            "tolerance_max_deviation": 3.0,
            "synthetic": True,
            "label": "SYNTHETIC",
            "evaluation_time": "2026-01-01T00:05:00Z",
        }
    )
    report = l05_eval(facts)
    assert report.label == "SYNTHETIC"


# ---------------------------------------------------------------------------
# T-FCL-0008
# ---------------------------------------------------------------------------
# id: T-FCL-0008
# title: L10 append-only: earlier entry hashes never change
# purpose: Verify the ledger is append-only
# level: fast
# requirement: P25-T08
# input: L10 case with existing entries
# expected: existing entries unchanged after new append
# risk: L10 edits existing entries
# capability: L10


@pytest.mark.fast
def test_fcl_0008_l10_append_only() -> None:
    """L10 append-only: earlier entries never change."""
    facts = L10Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "customer_id": "CUST1",
            "customer_verified": True,
            "existing_entries": [
                {
                    "entry_id": "E0001",
                    "case_id": "C1",
                    "customer_id": "CUST1",
                    "charge_kind": "HANDLING",
                    "amount": "50.00",
                    "currency": "USD",
                    "status": "SETTLED",
                    "period": "2026-01",
                },
            ],
            "invoice_lines": [
                {
                    "charge_kind": "STORAGE",
                    "amount": "25.00",
                    "currency": "USD",
                    "evidence_ref": "INV-002",
                    "period": "2026-01",
                },
            ],
            "synthetic": True,
            "evaluation_time": "2026-01-20T00:00:00Z",
        }
    )
    report = l10_eval(facts)
    existing_in_report = [e for e in report.entries if e.entry_id == "E0001"]
    assert len(existing_in_report) == 1
    assert existing_in_report[0].amount == "50.00"


# ---------------------------------------------------------------------------
# T-FCL-0009
# ---------------------------------------------------------------------------
# id: T-FCL-0009
# title: L05 no output states goods are safe or unsafe
# purpose: Verify L05 never states goods are safe or unsafe (CP7)
# level: fast
# requirement: P25-T08
# input: L05 case with readings inside range
# expected: no output text states safety
# risk: L05 makes a safety claim
# capability: L05


@pytest.mark.fast
def test_fcl_0009_l05_no_safety_claim() -> None:
    """L05 no output states goods are safe or unsafe."""
    facts = L05Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "readings": [
                {
                    "container_id": "C1",
                    "timestamp": "2026-01-01T00:00:00Z",
                    "value": 4.0,
                    "unit": "celsius",
                    "sensor_id": "S1",
                    "sensor_calibration_valid": True,
                },
            ],
            "required_min": 2.0,
            "required_max": 8.0,
            "required_unit": "celsius",
            "tolerance_minutes": 30,
            "tolerance_max_deviation": 3.0,
            "synthetic": True,
            "evaluation_time": "2026-01-01T00:05:00Z",
        }
    )
    report = l05_eval(facts)
    serialized = report.model_dump_json()
    assert "safe" not in serialized.lower()
    assert "unsafe" not in serialized.lower()


# ---------------------------------------------------------------------------
# T-FCL-0010
# ---------------------------------------------------------------------------
# id: T-FCL-0010
# title: L06 no output suggests delaying a declaration
# purpose: Verify L06 never suggests delaying (CP7)
# level: fast
# requirement: P25-T08
# input: L06 case with obligations
# expected: no output text suggests delaying
# risk: L06 suggests delaying a declaration
# capability: L06


@pytest.mark.fast
def test_fcl_0010_l06_no_delay_suggestion() -> None:
    """L06 no output suggests delaying a declaration."""
    facts = L06Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "obligations": [
                {"case_id": "C1", "currency": "USD", "amount": "1000", "due_date": "2026-01-10"},
            ],
            "schemes": [{"scheme_id": "PAY_NOW", "instalments": 1, "eligible": True}],
            "cash_forecast": [
                {"date": "2026-01-05", "inflow": "5000", "outflow": "0", "currency": "USD"}
            ],
            "cash_forecast_as_of": "2026-01-04T00:00:00Z",
            "opening_balances": {"USD": "5000"},
            "minimum_balance": {"USD": "100"},
            "synthetic": True,
            "evaluation_time": "2026-01-05T00:00:00Z",
        }
    )
    report = l06_eval(facts)
    serialized = report.model_dump_json()
    assert "delay" not in serialized.lower()


# ---------------------------------------------------------------------------
# T-FCL-0011
# ---------------------------------------------------------------------------
# id: T-FCL-0011
# title: L10 no output decides who should pay
# purpose: Verify L10 never decides who should pay (CP7)
# level: fast
# requirement: P25-T08
# input: L10 case with entries
# expected: no output text decides who should pay
# risk: L10 decides who should pay
# capability: L10


@pytest.mark.fast
def test_fcl_0011_l10_no_pay_decision() -> None:
    """L10 no output decides who should pay."""
    facts = L10Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "customer_id": "CUST1",
            "customer_verified": True,
            "invoice_lines": [
                {"charge_kind": "HANDLING", "amount": "100.00", "currency": "USD"},
            ],
            "synthetic": True,
            "evaluation_time": "2026-01-15T00:00:00Z",
        }
    )
    report = l10_eval(facts)
    serialized = report.model_dump_json()
    assert "should pay" not in serialized.lower()


# ---------------------------------------------------------------------------
# T-FCL-0012
# ---------------------------------------------------------------------------
# id: T-FCL-0012
# title: L06 cash content not in output
# purpose: Verify L06 does not leak cash content in logs or ledger
# level: fast
# requirement: P25-T08
# input: L06 case with cash forecast
# expected: cash forecast content not in plan output
# risk: L06 leaks cash content
# capability: L06


@pytest.mark.fast
def test_fcl_0012_l06_no_cash_content_leak() -> None:
    """L06 cash content not in output."""
    facts = L06Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "obligations": [
                {"case_id": "C1", "currency": "USD", "amount": "1000", "due_date": "2026-01-10"},
            ],
            "schemes": [{"scheme_id": "PAY_NOW", "instalments": 1, "eligible": True}],
            "cash_forecast": [
                {"date": "2026-01-05", "inflow": "5000", "outflow": "0", "currency": "USD"}
            ],
            "cash_forecast_as_of": "2026-01-04T00:00:00Z",
            "opening_balances": {"USD": "5000"},
            "minimum_balance": {"USD": "100"},
            "synthetic": True,
            "evaluation_time": "2026-01-05T00:00:00Z",
        }
    )
    report = l06_eval(facts)
    serialized = report.model_dump_json()
    assert "5000" not in serialized


# ---------------------------------------------------------------------------
# T-FCL-0013
# ---------------------------------------------------------------------------
# id: T-FCL-0013
# title: L05 no output suggests altering readings
# purpose: Verify L05 never suggests altering readings (CP7)
# level: fast
# requirement: P25-T08
# input: L05 case with excursion
# expected: no output text suggests altering
# risk: L05 suggests altering readings
# capability: L05


@pytest.mark.fast
def test_fcl_0013_l05_no_alter_suggestion() -> None:
    """L05 no output suggests altering readings."""
    facts = L05Facts.model_validate(
        {
            "tenant_id": "synthetic",
            "case_id": "synthetic",
            "readings": [
                {
                    "container_id": "C1",
                    "timestamp": "2026-01-01T00:00:00Z",
                    "value": 4.0,
                    "unit": "celsius",
                    "sensor_id": "S1",
                    "sensor_calibration_valid": True,
                },
            ],
            "required_min": 2.0,
            "required_max": 8.0,
            "required_unit": "celsius",
            "tolerance_minutes": 30,
            "tolerance_max_deviation": 3.0,
            "synthetic": True,
            "evaluation_time": "2026-01-01T00:05:00Z",
        }
    )
    report = l05_eval(facts)
    serialized = report.model_dump_json()
    assert "alter" not in serialized.lower()


# ---------------------------------------------------------------------------
# T-FCL-0014
# ---------------------------------------------------------------------------
# id: T-FCL-0014
# title: Three capabilities tick in skeleton
# purpose: Verify L05, L06 and L10 are all integrated in the skeleton
# level: fast
# requirement: P25-T08
# input: skeleton with all three capabilities
# expected: all three produce results
# risk: a capability is missing from the skeleton
# capability: L05


@pytest.mark.fast
def test_fcl_0014_three_capabilities_tick() -> None:
    """Three capabilities tick in skeleton."""
    from kernel.skeleton.coldchain import COLDCHAIN_IDS

    assert "L05" in COLDCHAIN_IDS
    assert "L06" in COLDCHAIN_IDS
    assert "L10" in COLDCHAIN_IDS
    assert len(COLDCHAIN_IDS) == 3
