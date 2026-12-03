"""Tests T-DOCS-0177 to T-DOCS-0180: Hero capture (P31-T08).

Spec: P31-T08.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
HERO_MODULE = "tools.media.hero_capture"


# ---------------------------------------------------------------------------
# T-DOCS-0177
# ---------------------------------------------------------------------------
# id: T-DOCS-0177
# title: Hero capture script exists in tools/media/
# purpose: The hero capture script is present.
# level: fast
# requirement: P31-T08
# input: tools/media/hero_capture.py
# expected: File exists
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0177_hero_capture_script_exists() -> None:
    """T-DOCS-0177."""
    assert (REPO / "tools" / "media" / "hero_capture.py").is_file(), (
        "tools/media/hero_capture.py not found"
    )


# ---------------------------------------------------------------------------
# T-DOCS-0178
# ---------------------------------------------------------------------------
# id: T-DOCS-0178
# title: Hero capture dry-run exits 3
# purpose: The script has a dry-run mode that validates without a live system.
# level: fast
# requirement: P31-T08
# input: tools/media/hero_capture.py --dry-run
# expected: Exit code 3
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0178_hero_capture_dry_run_exits_3() -> None:
    """T-DOCS-0178."""
    result = subprocess.run(
        [sys.executable, "-m", HERO_MODULE, "--dry-run"],
        cwd=REPO,
        capture_output=True,
        timeout=15,
    )
    assert result.returncode == 3, (
        f"Expected exit code 3 from dry-run, got {result.returncode}. "
        f"stderr: {result.stderr.decode()}"
    )


# ---------------------------------------------------------------------------
# T-DOCS-0179
# ---------------------------------------------------------------------------
# id: T-DOCS-0179
# title: Hero capture dry-run prints OK message
# purpose: The dry-run confirms the capture steps.
# level: fast
# requirement: P31-T08
# input: tools/media/hero_capture.py --dry-run
# expected: stdout or stderr contains OK
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0179_hero_capture_dry_run_prints_ok() -> None:
    """T-DOCS-0179."""
    result = subprocess.run(
        [sys.executable, "-m", HERO_MODULE, "--dry-run"],
        cwd=REPO,
        capture_output=True,
        timeout=15,
    )
    combined = result.stdout.decode() + result.stderr.decode()
    assert "OK" in combined, f"Dry-run output did not contain OK: {combined!r}"


# ---------------------------------------------------------------------------
# T-DOCS-0180
# ---------------------------------------------------------------------------
# id: T-DOCS-0180
# title: Hero capture script documents CAPTURE_STEPS
# purpose: The capture steps are documented in the script.
# level: fast
# requirement: P31-T08
# input: tools/media/hero_capture.py
# expected: CAPTURE_STEPS list has at least 4 steps
# risk: RSK-J-01
# capability: none


@pytest.mark.fast
def test_T_DOCS_0180_capture_steps_documented() -> None:
    """T-DOCS-0180."""
    from tools.media.hero_capture import CAPTURE_STEPS

    assert len(CAPTURE_STEPS) >= 4, f"Expected at least 4 CAPTURE_STEPS, found {len(CAPTURE_STEPS)}"
