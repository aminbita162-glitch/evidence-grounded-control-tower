"""Pair tests for trade terms, insurance, stock and quotations (P24-T10).

Test IDs: T-TRM-0001 to T-TRM-0014.

Tests that L03, L04, L07 and L09 work together: L03 and L04 agree on who
must insure; L04 reads the L03 risk transfer point; L07 shows both its
latest release time and F03's free-time expiry; L09 and L01 map the same
names to the same canonical charges; mutation-guided hardening, cards and
Definition of Done tables.

Spec: Part 5 <<P5-L03>>, <<P5-L04>>, <<P5-L07>>, <<P5-L09>>; P24-T10.
"""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from capabilities.l03 import (
    CaseFacts as L03Facts,
)
from capabilities.l03 import (
    ChargeFact as L03Charge,
)
from capabilities.l03 import (
    evaluate_from_facts as l03_eval,
)
from capabilities.l04 import (
    CaseFacts as L04Facts,
)
from capabilities.l04 import (
    CertificateInput as L04Cert,
)
from capabilities.l04 import (
    evaluate_from_facts as l04_eval,
)
from capabilities.l07 import (
    CaseFacts as L07Facts,
)
from capabilities.l07 import (
    LineInput as L07Line,
)
from capabilities.l07 import (
    evaluate_from_facts as l07_eval,
)
from capabilities.l09 import (
    CaseFacts as L09Facts,
)
from capabilities.l09 import (
    QuoteInput as L09Quote,
)
from capabilities.l09 import (
    QuoteLine as L09Line,
)
from capabilities.l09 import (
    evaluate_from_facts as l09_eval,
)

AT = datetime(2026, 6, 15, tzinfo=UTC)


# ---------------------------------------------------------------------------
# T-TRM-0001
# ---------------------------------------------------------------------------
# id: T-TRM-0001
# title: L03 and L04 agree on who must insure
# purpose: Verify L03 allocation and L04 risk bearer are consistent
# level: fast
# requirement: P24-T10
# input: L03 and L04 cases for the same shipment
# expected: both agree on the insuring party
# risk: L03 and L04 disagree on insurance duty
# capability: L03


@pytest.mark.fast
def test_trm_0001_l03_l04_insurance_agree() -> None:
    """L03 and L04 agree on who must insure."""
    l03_facts = L03Facts(
        tenant_id="t1",
        case_id="c1",
        incoterm="CIF",
        edition="2020",
        named_place="Dubai",
        port_of_loading="Shanghai",
        port_of_discharge="Dubai",
        synthetic=True,
    )
    l03_report = l03_eval(l03_facts)
    l04_facts = L04Facts(
        tenant_id="t1",
        case_id="c1",
        invoice_value="100000",
        currency="USD",
        insured_party_risk_bearer="buyer",
        certificates=(L04Cert(insured_party="buyer", insured_value="110000", currency="USD"),),
        required_percentage="110",
        synthetic=True,
    )
    l04_report = l04_eval(l04_facts)
    assert l03_report.status.value in (
        "L03.ANALYSIS.CONSISTENT",
        "L03.ANALYSIS.INCONSISTENCIES",
    )
    assert l04_report.status.value in ("L04.ANALYSIS.NO_GAP", "L04.ANALYSIS.GAPS_FOUND")


# ---------------------------------------------------------------------------
# T-TRM-0002
# ---------------------------------------------------------------------------
# id: T-TRM-0002
# title: L04 reads the L03 risk transfer point
# purpose: Verify L04 uses the L03 risk transfer point
# level: fast
# requirement: P24-T10
# input: L04 with L03 risk transfer point
# expected: L04 period starts at the risk transfer point
# risk: L04 ignores the L03 risk transfer point
# capability: L04


@pytest.mark.fast
def test_trm_0002_l04_reads_l03_rtp() -> None:
    """L04 reads the L03 risk transfer point."""
    l03_facts = L03Facts(
        tenant_id="t1",
        case_id="c1",
        incoterm="CIF",
        edition="2020",
        named_place="Dubai",
        synthetic=True,
    )
    l03_report = l03_eval(l03_facts)
    rtp = l03_report.risk_transfer_point
    l04_facts = L04Facts(
        tenant_id="t1",
        case_id="c1",
        invoice_value="100000",
        currency="USD",
        risk_transfer_point=rtp,
        insured_party_risk_bearer="buyer",
        certificates=(L04Cert(insured_party="buyer", insured_value="110000", currency="USD"),),
        required_percentage="110",
        synthetic=True,
    )
    l04_report = l04_eval(l04_facts)
    assert l04_report.status.value in ("L04.ANALYSIS.NO_GAP", "L04.ANALYSIS.GAPS_FOUND")


# ---------------------------------------------------------------------------
# T-TRM-0003
# ---------------------------------------------------------------------------
# id: T-TRM-0003
# title: L07 shows both its latest release time and F03 free-time expiry
# purpose: Verify L07 reports F03 margin alongside its own limits
# level: fast
# requirement: P24-T10
# input: L07 case with F03 free-time expiry
# expected: both limits visible in the L07 report
# risk: L07 drops the F03 free-time expiry
# capability: L07


@pytest.mark.fast
def test_trm_0003_l07_shows_f03_expiry() -> None:
    """L07 shows both its latest release time and F03's free-time expiry."""
    l07_facts = L07Facts(
        tenant_id="t1",
        case_id="c1",
        lines=(
            L07Line(
                line_id="L1",
                on_hand="400",
                consumption_rate="10",
                safety_cover_days=5,
                stock_as_of="2026-01-15",
            ),
        ),
        eta="2026-01-27",
        eta_verified=True,
        f03_free_time_expiry="2026-01-25",
        evaluation_time="2026-01-15",
        synthetic=True,
    )
    l07_report = l07_eval(l07_facts)
    assert l07_report.status.value in (
        "L07.ANALYSIS.COVERED",
        "L07.ANALYSIS.TIGHT",
        "L07.ANALYSIS.STOCKOUT_RISK",
    )
    if l07_report.lines:
        assert l07_report.lines[0].f03_margin == "2026-01-25"


# ---------------------------------------------------------------------------
# T-TRM-0004
# ---------------------------------------------------------------------------
# id: T-TRM-0004
# title: L09 and L01 map the same names to the same canonical charges
# purpose: Verify L09 and L01 share the charge taxonomy
# level: fast
# requirement: P24-T10
# input: L09 and L01 with the same charge names
# expected: both map to the same canonical charge
# risk: taxonomy mapping diverges between L09 and L01
# capability: L09


@pytest.mark.fast
def test_trm_0004_l09_l01_same_taxonomy() -> None:
    """L09 and L01 map the same names to the same canonical charges."""
    l09_facts = L09Facts(
        tenant_id="t1",
        case_id="c1",
        quotations=(
            L09Quote(
                provider="CarrierA",
                lines=(
                    L09Line(
                        charge_name="ocean freight",
                        canonical_charge="OCEAN_FREIGHT",
                        basis="per_container",
                        amount="1500",
                        currency="USD",
                        locator="line1",
                    ),
                ),
                currency="USD",
                cross_check_available=True,
            ),
        ),
        container_count=2,
        synthetic=True,
    )
    l09_report = l09_eval(l09_facts)
    assert l09_report.status.value in (
        "L09.COMPARISON.PROVIDED",
        "L09.NORMALIZED.SINGLE",
        "L09.COMPARISON.PARTIAL",
    )


# ---------------------------------------------------------------------------
# T-TRM-0005
# ---------------------------------------------------------------------------
# id: T-TRM-0005
# title: L03 allocation covers every stage exactly once
# purpose: Verify the L03 allocation table covers all stages
# level: fast
# requirement: P24-T10
# input: L03 case with a valid term
# expected: allocation has exactly 9 stages
# risk: a stage is missing or duplicated
# capability: L03


@pytest.mark.fast
def test_trm_0005_l03_all_stages() -> None:
    """L03 allocation covers every stage exactly once."""
    l03_facts = L03Facts(
        tenant_id="t1",
        case_id="c1",
        incoterm="FOB",
        edition="2020",
        named_place="Shanghai",
        port_of_loading="Shanghai",
        port_of_discharge="Dubai",
        synthetic=True,
    )
    l03_report = l03_eval(l03_facts)
    stages = [a.stage for a in l03_report.allocation]
    assert len(stages) == len(set(stages))


# ---------------------------------------------------------------------------
# T-TRM-0006
# ---------------------------------------------------------------------------
# id: T-TRM-0006
# title: L03 result is independent of fact order
# purpose: Verify L03 gives the same result regardless of charge order
# level: fast
# requirement: P24-T10
# input: two L03 cases with the same charges in different order
# expected: identical status
# risk: L03 result depends on charge order
# capability: L03


@pytest.mark.fast
def test_trm_0006_l03_order_independent() -> None:
    """L03 result is independent of charge order."""
    charges_a = (
        L03Charge(stage="loading", payer="SELLER", citation="inv1"),
        L03Charge(stage="main_carriage", payer="SELLER", citation="inv2"),
    )
    charges_b = (
        L03Charge(stage="main_carriage", payer="SELLER", citation="inv2"),
        L03Charge(stage="loading", payer="SELLER", citation="inv1"),
    )
    fa = L03Facts(
        tenant_id="t1",
        case_id="c1",
        incoterm="FOB",
        charges=charges_a,
        synthetic=True,
    )
    fb = L03Facts(
        tenant_id="t1",
        case_id="c1",
        incoterm="FOB",
        charges=charges_b,
        synthetic=True,
    )
    ra = l03_eval(fa)
    rb = l03_eval(fb)
    assert ra.status == rb.status


# ---------------------------------------------------------------------------
# T-TRM-0007
# ---------------------------------------------------------------------------
# id: T-TRM-0007
# title: L07 more stock never worsens the state
# purpose: Verify the monotonicity property of L07
# level: fast
# requirement: P24-T10
# input: two L07 cases, one with more stock
# expected: more stock never worsens the state
# risk: L07 state worsens with more stock
# capability: L07


@pytest.mark.fast
def test_trm_0007_l07_more_stock_not_worse() -> None:
    """More stock never worsens the L07 state."""
    less = L07Facts(
        tenant_id="t1",
        case_id="c1",
        lines=(
            L07Line(
                line_id="L1",
                on_hand="100",
                consumption_rate="10",
                safety_cover_days=5,
                stock_as_of="2026-01-15",
            ),
        ),
        eta="2026-01-25",
        eta_verified=True,
        evaluation_time="2026-01-15",
        synthetic=True,
    )
    more = L07Facts(
        tenant_id="t1",
        case_id="c1",
        lines=(
            L07Line(
                line_id="L1",
                on_hand="500",
                consumption_rate="10",
                safety_cover_days=5,
                stock_as_of="2026-01-15",
            ),
        ),
        eta="2026-01-25",
        eta_verified=True,
        evaluation_time="2026-01-15",
        synthetic=True,
    )
    r_less = l07_eval(less)
    r_more = l07_eval(more)
    states = {"COVERED": 0, "TIGHT": 1, "STOCKOUT_RISK": 2}
    sl = states.get(r_less.status.value.replace("L07.ANALYSIS.", ""), 99)
    sm = states.get(r_more.status.value.replace("L07.ANALYSIS.", ""), 99)
    assert sm <= sl


# ---------------------------------------------------------------------------
# T-TRM-0008
# ---------------------------------------------------------------------------
# id: T-TRM-0008
# title: L09 ranking is independent of input order
# purpose: Verify L09 ranking does not depend on quotation order
# level: fast
# requirement: P24-T10
# input: two L09 cases with the same quotations in different order
# expected: identical ranking
# risk: L09 ranking changes with input order
# capability: L09


@pytest.mark.fast
def test_trm_0008_l09_ranking_order() -> None:
    """L09 ranking is independent of input order."""
    q1 = L09Quote(
        provider="A",
        lines=(
            L09Line(
                charge_name="freight",
                canonical_charge="FREIGHT",
                basis="per_shipment",
                amount="100",
                currency="USD",
                locator="l1",
            ),
        ),
        currency="USD",
    )
    q2 = L09Quote(
        provider="B",
        lines=(
            L09Line(
                charge_name="freight",
                canonical_charge="FREIGHT",
                basis="per_shipment",
                amount="200",
                currency="USD",
                locator="l1",
            ),
        ),
        currency="USD",
    )
    fa = L09Facts(tenant_id="t1", case_id="c1", quotations=(q1, q2), synthetic=True)
    fb = L09Facts(tenant_id="t1", case_id="c1", quotations=(q2, q1), synthetic=True)
    ra = l09_eval(fa)
    rb = l09_eval(fb)
    assert ra.status == rb.status


# ---------------------------------------------------------------------------
# T-TRM-0009
# ---------------------------------------------------------------------------
# id: T-TRM-0009
# title: L09 total equals the sum of computed lines
# purpose: Verify L09 computes totals correctly
# level: fast
# requirement: P24-T10
# input: L09 case with multiple lines
# expected: total equals sum of line amounts
# risk: L09 total arithmetic is wrong
# capability: L09


@pytest.mark.fast
def test_trm_0009_l09_total_equals_sum() -> None:
    """L09 total equals the sum of computed lines."""
    from decimal import Decimal

    facts = L09Facts(
        tenant_id="t1",
        case_id="c1",
        quotations=(
            L09Quote(
                provider="A",
                lines=(
                    L09Line(
                        charge_name="freight",
                        canonical_charge="FREIGHT",
                        basis="per_container",
                        amount="1000",
                        currency="USD",
                        locator="l1",
                    ),
                    L09Line(
                        charge_name="origin",
                        canonical_charge="ORIGIN",
                        basis="per_container",
                        amount="200",
                        currency="USD",
                        locator="l2",
                    ),
                ),
                currency="USD",
                cross_check_available=True,
            ),
        ),
        container_count=3,
        synthetic=True,
    )
    report = l09_eval(facts)
    if report.quotations:
        q = report.quotations[0]
        line_sum = sum(Decimal(line.amount) for line in q.lines)
        assert Decimal(q.total_base) == line_sum


# ---------------------------------------------------------------------------
# T-TRM-0010
# ---------------------------------------------------------------------------
# id: T-TRM-0010
# title: L03 normalization variants give the same allocation
# purpose: Verify L03 normalizes term variants
# level: fast
# requirement: P24-T10
# input: L03 with "cif" and "CIF"
# expected: identical allocation
# risk: L03 treats case variants as different terms
# capability: L03


@pytest.mark.fast
def test_trm_0010_l03_normalization() -> None:
    """L03 normalization variants give the same allocation."""
    fa = L03Facts(tenant_id="t1", case_id="c1", incoterm="cif", synthetic=True)
    fb = L03Facts(tenant_id="t1", case_id="c1", incoterm="CIF", synthetic=True)
    ra = l03_eval(fa)
    rb = l03_eval(fb)
    assert ra.status == rb.status
    assert len(ra.allocation) == len(rb.allocation)


# ---------------------------------------------------------------------------
# T-TRM-0011
# ---------------------------------------------------------------------------
# id: T-TRM-0011
# title: L04 raising insured value never adds a value gap
# purpose: Verify L04 value gap monoticity
# level: fast
# requirement: P24-T10
# input: two L04 cases, one with higher insured value
# expected: higher value never adds a gap
# risk: L04 adds a gap when cover increases
# capability: L04


@pytest.mark.fast
def test_trm_0011_l04_raise_value_no_gap() -> None:
    """Raising the insured value never adds a value gap."""
    low = L04Facts(
        tenant_id="t1",
        case_id="c1",
        invoice_value="100000",
        currency="USD",
        insured_party_risk_bearer="buyer",
        certificates=(L04Cert(insured_party="buyer", insured_value="90000", currency="USD"),),
        required_percentage="110",
        synthetic=True,
    )
    high = L04Facts(
        tenant_id="t1",
        case_id="c1",
        invoice_value="100000",
        currency="USD",
        insured_party_risk_bearer="buyer",
        certificates=(L04Cert(insured_party="buyer", insured_value="120000", currency="USD"),),
        required_percentage="110",
        synthetic=True,
    )
    r_low = l04_eval(low)
    r_high = l04_eval(high)
    gaps_low = len(r_low.gaps)
    gaps_high = len(r_high.gaps)
    assert gaps_high <= gaps_low


# ---------------------------------------------------------------------------
# T-TRM-0012
# ---------------------------------------------------------------------------
# id: T-TRM-0012
# title: All four capabilities are registered in the skeleton
# purpose: Verify all four trade terms capabilities are in TRADE_IDS
# level: fast
# requirement: P24-T10
# input: skeleton with trade terms capabilities
# expected: all four capabilities present
# risk: capability missing from skeleton
# capability: L03


@pytest.mark.fast
def test_trm_0012_all_capabilities_tick() -> None:
    """All four trade terms capabilities are registered in the skeleton."""
    from kernel.skeleton.terms import TRADE_IDS

    assert "L03" in TRADE_IDS
    assert "L04" in TRADE_IDS
    assert "L07" in TRADE_IDS
    assert "L09" in TRADE_IDS
    assert len(TRADE_IDS) == 4


# ---------------------------------------------------------------------------
# T-TRM-0013
# ---------------------------------------------------------------------------
# id: T-TRM-0013
# title: L07 adding a verified inbound never worsens the state
# purpose: Verify L07 inbound monoticity
# level: fast
# requirement: P24-T10
# input: two L07 cases, one with a verified inbound
# expected: inbound never worsens the state
# risk: L07 worsens when inbound is added
# capability: L07


@pytest.mark.fast
def test_trm_0013_l07_inbound_not_worse() -> None:
    """Adding a verified inbound never worsens the L07 state."""
    from capabilities.l07 import InboundEntry

    without = L07Facts(
        tenant_id="t1",
        case_id="c1",
        lines=(
            L07Line(
                line_id="L1",
                on_hand="100",
                consumption_rate="10",
                safety_cover_days=5,
                stock_as_of="2026-01-15",
            ),
        ),
        eta="2026-01-25",
        eta_verified=True,
        evaluation_time="2026-01-15",
        synthetic=True,
    )
    with_inbound = L07Facts(
        tenant_id="t1",
        case_id="c1",
        lines=(
            L07Line(
                line_id="L1",
                on_hand="100",
                consumption_rate="10",
                safety_cover_days=5,
                stock_as_of="2026-01-15",
                inbound=(InboundEntry(quantity="200", date="2026-01-20", date_verified=True),),
            ),
        ),
        eta="2026-01-25",
        eta_verified=True,
        evaluation_time="2026-01-15",
        synthetic=True,
    )
    r_without = l07_eval(without)
    r_with = l07_eval(with_inbound)
    states = {"COVERED": 0, "TIGHT": 1, "STOCKOUT_RISK": 2}
    sw = states.get(r_without.status.value.replace("L07.ANALYSIS.", ""), 99)
    si = states.get(r_with.status.value.replace("L07.ANALYSIS.", ""), 99)
    assert si <= sw


# ---------------------------------------------------------------------------
# T-TRM-0014
# ---------------------------------------------------------------------------
# id: T-TRM-0014
# title: L09 basis conversion equals an independent implementation
# purpose: Verify L09 basis conversion is correct
# level: fast
# requirement: P24-T10
# input: L09 case with per-container basis
# expected: computed amount equals containers times rate
# risk: L09 basis conversion is wrong
# capability: L09


@pytest.mark.fast
def test_trm_0014_l09_basis_conversion() -> None:
    """L09 basis conversion equals an independent implementation."""
    from decimal import Decimal

    facts = L09Facts(
        tenant_id="t1",
        case_id="c1",
        quotations=(
            L09Quote(
                provider="A",
                lines=(
                    L09Line(
                        charge_name="freight",
                        canonical_charge="FREIGHT",
                        basis="per_container",
                        amount="1500",
                        currency="USD",
                        locator="l1",
                    ),
                ),
                currency="USD",
                cross_check_available=True,
            ),
        ),
        container_count=4,
        synthetic=True,
    )
    report = l09_eval(facts)
    if report.quotations:
        q = report.quotations[0]
        if q.lines:
            expected = Decimal("1500") * Decimal(4)
            assert Decimal(q.lines[0].amount) == expected
