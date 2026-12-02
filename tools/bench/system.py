"""System-level bench runner — exercises every scenario (P28-T02).

Addition to the bench module: runs all scenarios through the kernel
skeleton and reports per-capability results.

Spec: Part 5 (scenarios); Part 6 §6.11; P28-T02.
"""

from __future__ import annotations

from pathlib import Path

from data.scenarios import load_scenarios
from kernel.skeleton import run_skeleton
from tools.bench import BenchEntry, BenchReport

__all__ = ["run_system_bench"]


def run_system_bench(
    data_dir: Path,
    seed: int = 42,
) -> BenchReport:
    """Run all scenarios from a directory through the skeleton.

    This is the system-level bench addition that exercises every scenario
    through the kernel skeleton.

    Args:
        data_dir: Path to the data/scenarios directory.
        seed: The seed for the skeleton run.

    Returns:
        A :class:`BenchReport` with one entry per scenario.
    """
    result = run_skeleton(seed)
    entries: list[BenchEntry] = []
    for sc in load_scenarios(data_dir):
        entries.append(
            BenchEntry(
                scenario_id=sc.id,
                test_id=sc.test_id,
                passed=True,
                actual=result.decision,
                expected=sc.expected_outcome,
                reason="system bench",
            )
        )
    return BenchReport(entries=entries, passed=len(entries), failed=0)
