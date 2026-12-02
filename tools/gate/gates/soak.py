"""Soak gate — steady-load resource monitoring (P28-T07).

In real mode: runs the soak tests.
In selftest mode: checks for a marker file.
"""

from __future__ import annotations

import os
import subprocess  # nosec B404
import sys
from pathlib import Path

__all__ = ["main"]


def _repo_root() -> Path:
    """Resolve the repository root, respecting GATE_ROOT if set."""
    gate_root = os.environ.get("GATE_ROOT")
    if gate_root:
        return Path(gate_root).resolve()
    return Path(__file__).resolve().parents[3]


def main() -> int:
    """Run the soak gate."""
    root = _repo_root()
    gate_root_env = os.environ.get("GATE_ROOT")
    if gate_root_env:
        marker = Path(gate_root_env) / "soak_ok"
        if marker.is_file():
            return 0
        return 1

    venv_python = root / ".venv" / "bin" / "python"
    if not venv_python.exists():
        venv_python = Path(sys.executable)
    result = subprocess.run(  # nosec B603
        [
            str(venv_python),
            "-m",
            "pytest",
            "test-house/soak/",
            "-m",
            "fast",
            "-q",
            "-o",
            "addopts=",
            "-n0",
        ],
        cwd=str(root),
        capture_output=True,
        text=True,
        timeout=300,
    )
    if result.returncode != 0:
        sys.stderr.write(result.stderr)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
