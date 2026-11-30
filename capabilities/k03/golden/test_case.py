"""Run the generated case against its recorded synthetic expectation."""

import json
from pathlib import Path

import pytest

from kernel.skeleton import run_skeleton


@pytest.mark.fast
def test_generated_case() -> None:
    expected = json.loads(Path(__file__).with_name("expected.json").read_text())
    result = run_skeleton()
    if result.decision != expected["outcome"]:
        raise ValueError(f"decision {result.decision!r} != expected {expected['outcome']!r}")
    if not (result.replay_ok and result.bundle_ok):
        raise ValueError("replay_ok or bundle_ok is False")
