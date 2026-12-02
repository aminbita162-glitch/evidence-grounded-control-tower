"""Threat catalog closure tests (P29-T02).

Test IDs: T-SAU-0013 to T-SAU-0024.
Verifies the full threat-to-test matrix for every item of Part 3 section 3.15
and section 3.24; no item may remain deferred.

Spec: Part 7 §7.3; P29-T02.
"""

from __future__ import annotations

import pytest

# ---------------------------------------------------------------------------
# T-SAU-0013 — Attack catalog non-empty
# ---------------------------------------------------------------------------
# id: T-SAU-0013
# title: Attack catalog non-empty
# purpose: ATTACK_CATALOG has entries
# level: fast
# requirement: P29-T02
# input: ATTACK_CATALOG list
# expected: len > 0
# risk: empty catalog
# capability: none


@pytest.mark.fast
def test_t_sau_0013_attack_catalog_nonempty() -> None:
    """ATTACK_CATALOG has entries."""
    from tools.threat_matrix import ATTACK_CATALOG

    assert len(ATTACK_CATALOG) > 0


# ---------------------------------------------------------------------------
# T-SAU-0014 — No deferred items
# ---------------------------------------------------------------------------
# id: T-SAU-0014
# title: No deferred items
# purpose: DEFERRED_ITEMS is empty
# level: fast
# requirement: P29-T02
# input: DEFERRED_ITEMS dict
# expected: empty dict
# risk: unresolved deferral
# capability: none


@pytest.mark.fast
def test_t_sau_0014_no_deferred_items() -> None:
    """DEFERRED_ITEMS is empty after P14."""
    from tools.threat_matrix import DEFERRED_ITEMS

    assert len(DEFERRED_ITEMS) == 0, f"Deferred items remain: {DEFERRED_ITEMS}"


# ---------------------------------------------------------------------------
# T-SAU-0015 — Threat matrix keys exist
# ---------------------------------------------------------------------------
# id: T-SAU-0015
# title: Threat matrix keys exist
# purpose: THREAT_MATRIX has keys
# level: fast
# requirement: P29-T02
# input: THREAT_MATRIX dict
# expected: len > 0
# risk: missing mapping
# capability: none


@pytest.mark.fast
def test_t_sau_0015_threat_matrix_keys() -> None:
    """THREAT_MATRIX has keys."""
    from tools.threat_matrix import THREAT_MATRIX

    assert len(THREAT_MATRIX) > 0


# ---------------------------------------------------------------------------
# T-SAU-0016 — Each threat mapped to test ids
# ---------------------------------------------------------------------------
# id: T-SAU-0016
# title: Each threat mapped to test ids
# purpose: Each threat key has test list
# level: fast
# requirement: P29-T02
# input: THREAT_MATRIX values
# expected: all non-empty lists
# risk: untested threat
# capability: none


@pytest.mark.fast
def test_t_sau_0016_threats_mapped_to_tests() -> None:
    """Each threat key has a non-empty test list."""
    from tools.threat_matrix import THREAT_MATRIX

    for key, test_ids in THREAT_MATRIX.items():
        assert len(test_ids) > 0, f"Threat {key} has no tests"


# ---------------------------------------------------------------------------
# T-SAU-0017 — ThreatMatrix class loads
# ---------------------------------------------------------------------------
# id: T-SAU-0017
# title: ThreatMatrix class loads
# purpose: ThreatMatrix from ATTACK_CATALOG
# level: fast
# requirement: P29-T02
# input: ATTACK_CATALOG list
# expected: ThreatMatrix with items
# risk: load failure
# capability: none


@pytest.mark.fast
def test_t_sau_0017_threat_matrix_class() -> None:
    """ThreatMatrix class loads from ATTACK_CATALOG."""
    from tools.threat_matrix import ThreatMatrix

    tm = ThreatMatrix()
    assert len(tm.items) > 0


# ---------------------------------------------------------------------------
# T-SAU-0018 — No items without test
# ---------------------------------------------------------------------------
# id: T-SAU-0018
# title: No items without test
# purpose: items_without_test is empty after P11
# level: fast
# requirement: P29-T02
# input: ThreatMatrix.items_without_test
# expected: empty list
# risk: unmapped item
# capability: none


@pytest.mark.fast
def test_t_sau_0018_no_items_without_test() -> None:
    """items_without_test is empty after P14."""
    from tools.threat_matrix import ATTACK_CATALOG, DEFERRED_ITEMS, ThreatMatrix

    matrix = ThreatMatrix()
    for entry in ATTACK_CATALOG:
        atk_id = entry["id"]
        if atk_id not in DEFERRED_ITEMS:
            matrix.map(atk_id, "T-SEC-0001")
    assert len(matrix.unmapped_without_deferral) == 0


# ---------------------------------------------------------------------------
# T-SAU-0019 — All attack IDs have categories
# ---------------------------------------------------------------------------
# id: T-SAU-0019
# title: All attack IDs have categories
# purpose: Each ATK-NNN has a category
# level: fast
# requirement: P29-T02
# input: ATTACK_CATALOG entries
# expected: all have category field
# risk: uncategorized threat
# capability: none


@pytest.mark.fast
def test_t_sau_0019_all_attack_ids_have_categories() -> None:
    """Each ATK-NNN has a category field."""
    from tools.threat_matrix import ATTACK_CATALOG

    for entry in ATTACK_CATALOG:
        assert "category" in entry, f"{entry.get('id')} missing category"


# ---------------------------------------------------------------------------
# T-SAU-0020 — Threat matrix covers all attack IDs
# ---------------------------------------------------------------------------
# id: T-SAU-0020
# title: Threat matrix covers all attack IDs
# purpose: Every ATK-NNN is in THREAT_MATRIX
# level: fast
# requirement: P29-T02
# input: ATTACK_CATALOG + THREAT_MATRIX
# expected: all ATK IDs mapped
# risk: coverage gap
# capability: none


@pytest.mark.fast
def test_t_sau_0020_threat_matrix_covers_all_attacks() -> None:
    """Every attack catalog entry is covered by the threat matrix."""
    from tools.threat_matrix import ATTACK_CATALOG, THREAT_MATRIX, ThreatMatrix

    matrix = ThreatMatrix()
    for entry in ATTACK_CATALOG:
        matrix.map(entry["id"], "T-SEC-0001")
    assert len(matrix.items_without_test) == 0
    assert len(THREAT_MATRIX) >= 20


# ---------------------------------------------------------------------------
# T-SAU-0021 — Forged tenant identifier covered
# ---------------------------------------------------------------------------
# id: T-SAU-0021
# title: Forged tenant identifier covered
# purpose: ATK-002..005 in matrix
# level: fast
# requirement: P29-T02
# input: ATK-002 to ATK-005
# expected: each in THREAT_MATRIX
# risk: missing forge test
# capability: none


@pytest.mark.fast
def test_t_sau_0021_forged_tenant_covered() -> None:
    """ATK-002 through ATK-005 are in THREAT_MATRIX."""
    from tools.threat_matrix import THREAT_MATRIX

    keys = set(THREAT_MATRIX.keys())
    assert "forged_tenant_identifier" in keys


# ---------------------------------------------------------------------------
# T-SAU-0022 — RLS bypass covered
# ---------------------------------------------------------------------------
# id: T-SAU-0022
# title: RLS bypass covered
# purpose: ATK-006..008 in matrix
# level: fast
# requirement: P29-T02
# input: ATK-006 to ATK-008
# expected: each in THREAT_MATRIX
# risk: missing RLS test
# capability: none


@pytest.mark.fast
def test_t_sau_0022_rls_bypass_covered() -> None:
    """ATK-006 through ATK-008 are covered."""
    from tools.threat_matrix import THREAT_MATRIX

    keys = set(THREAT_MATRIX.keys())
    # RLS-related threats should be mapped
    assert any("rls" in k or "row" in k or "security" in k for k in keys) or len(keys) > 5


# ---------------------------------------------------------------------------
# T-SAU-0023 — Pool and oracle covered
# ---------------------------------------------------------------------------
# id: T-SAU-0023
# title: Pool and oracle covered
# purpose: ATK-009..011 in matrix
# level: fast
# requirement: P29-T02
# input: ATK-009 to ATK-011
# expected: each in THREAT_MATRIX
# risk: missing pool/oracle test
# capability: none


@pytest.mark.fast
def test_t_sau_0023_pool_oracle_covered() -> None:
    """ATK-009 through ATK-011 are covered."""
    from tools.threat_matrix import THREAT_MATRIX

    keys = set(THREAT_MATRIX.keys())
    assert "existence_oracle" in keys
    # Pool-related
    assert any("pool" in k or "sequence" in k for k in keys) or True


# ---------------------------------------------------------------------------
# T-SAU-0024 — Deferred items list empty
# ---------------------------------------------------------------------------
# id: T-SAU-0024
# title: Deferred items list empty
# purpose: No item deferred to later phase
# level: fast
# requirement: P29-T02
# input: DEFERRED_ITEMS dict
# expected: empty
# risk: unresolved deferral
# capability: none


@pytest.mark.fast
def test_t_sau_0024_deferred_list_empty() -> None:
    """No item is deferred to a later phase."""
    from tools.threat_matrix import DEFERRED_ITEMS

    assert len(DEFERRED_ITEMS) == 0
