"""Final audit pass tests (P32-T04).

Test IDs: T-SAU-0252 to T-SAU-0255.
Covers: the candidate tree hash equals the P29 and P30 stamps; a changed
production file fails the binding check; the rerun of the audit tools shows no
difference in findings; a datum stale by the release month is listed and
blocks ALLOW.

Spec: P32-T04; P30-T05 (freshness).
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from kernel.types.decision import DecisionValue
from tools.release.audit_pass import (
    STAMPED_FILES,
    allow_with_freshness,
    binding_errors,
    comparison_errors,
    stale_sources,
)

ROOT = Path(__file__).resolve().parents[2]


def _stamped_copy(tmp_path: Path) -> Path:
    """Copy the production tree and the stamped audit files to *tmp_path*."""
    from tools.audit import PRODUCTION_DIRS, PRODUCTION_FILES

    root = tmp_path / "candidate"
    for directory in PRODUCTION_DIRS:
        source = ROOT / directory
        if source.is_dir():
            shutil.copytree(source, root / directory, ignore=shutil.ignore_patterns("__pycache__"))
    for name in (*PRODUCTION_FILES, *(str(p) for p in STAMPED_FILES)):
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    return root


# ---------------------------------------------------------------------------
# T-SAU-0252 — The candidate equals the audited tree
# ---------------------------------------------------------------------------
# id: T-SAU-0252
# title: The candidate equals the audited tree
# purpose: the candidate tree hash equals every P29 and P30 stamp
# level: fast
# requirement: P32-T04
# input: the repository production tree and the stamped audit files
# expected: no binding error
# risk: a release that differs from the audited code
# capability: none


@pytest.mark.fast
def test_t_sau_0252_candidate_bound_to_audit() -> None:
    """The release candidate carries the audited tree hash."""
    assert binding_errors(ROOT) == []


# ---------------------------------------------------------------------------
# T-SAU-0253 — A changed production file fails the binding
# ---------------------------------------------------------------------------
# id: T-SAU-0253
# title: A changed production file fails the binding
# purpose: one changed production byte breaks the binding to the audit stamps
# level: slow
# requirement: P32-T04
# input: a copy of the candidate with one production file edited
# expected: one binding error per stamped file
# risk: a changed candidate passes as audited
# capability: none


@pytest.mark.slow
def test_t_sau_0253_changed_file_fails_binding(tmp_path: Path) -> None:
    """Editing a production file after the audit is detected."""
    root = _stamped_copy(tmp_path)
    assert binding_errors(root) == []
    target = root / "kernel" / "__init__.py"
    target.write_text(target.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert len(binding_errors(root)) == len(STAMPED_FILES)


# ---------------------------------------------------------------------------
# T-SAU-0254 — The audit rerun shows no difference in findings
# ---------------------------------------------------------------------------
# id: T-SAU-0254
# title: The audit rerun shows no difference in findings
# purpose: the regenerated P29 and P30 reports equal the committed reports
# level: fast
# requirement: P32-T04
# input: the security register and the conformance results
# expected: no comparison error
# risk: a new or reopened finding is missed at release
# capability: none


@pytest.mark.fast
def test_t_sau_0254_no_finding_difference() -> None:
    """Rerunning the audit tools reproduces the committed reports."""
    assert comparison_errors(ROOT) == []


# ---------------------------------------------------------------------------
# T-SAU-0255 — A datum stale by the release month is listed and blocks ALLOW
# ---------------------------------------------------------------------------
# id: T-SAU-0255
# title: A datum stale by the release month is listed and blocks ALLOW
# purpose: freshness against the release month lists and weakens stale data
# level: fast
# requirement: P32-T04
# input: an OFFICIAL source retrieved 2026-10 with a one-month limit, at December 2026
# expected: listed as stale; ALLOW evaluation abstains; a fresh datum allows
# risk: stale reference data supports ALLOW
# capability: none


@pytest.mark.fast
def test_t_sau_0255_stale_datum_blocks_allow() -> None:
    """A stale OFFICIAL datum is listed and its ALLOW abstains."""
    sources: list[dict[str, object]] = [
        {
            "source_id": "SRC-A",
            "label": "OFFICIAL",
            "retrieved_month": "2026-10",
            "max_age_months": 1,
        },
        {
            "source_id": "SRC-B",
            "label": "OFFICIAL",
            "retrieved_month": "2026-11",
            "max_age_months": 1,
        },
    ]
    stale = stale_sources(sources, "December 2026")
    assert [s["source_id"] for s in stale] == ["SRC-A"]
    blocked = allow_with_freshness("fact", "OFFICIAL", "2026-10", 1, "December 2026")
    assert blocked.value == DecisionValue.ABSTAIN
    assert blocked.reason_codes == ["WEAK_LABEL:fact:SECONDARY"]
    fresh = allow_with_freshness("fact", "OFFICIAL", "2026-11", 1, "December 2026")
    assert fresh.value == DecisionValue.ALLOW
