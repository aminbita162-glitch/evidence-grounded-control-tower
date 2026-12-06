"""Clean-clone test: follow only the quickstart in a fresh clone (P31-T09).

In an ephemeral directory the repository is cloned, installed from the lock
file and exercised with the commands of ``docs/guide/quickstart.md`` and
nothing else: start the demo stack, run the canary case and verify a bundle.
Each documented expected line must appear in the output, and the whole run
must finish within the time the quickstart documents.

Spec: P31-T09.
"""

from __future__ import annotations

import os
import re
import shlex
import shutil
import subprocess  # nosec B404 - fixed git and uv entry points
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

__all__ = [
    "QUICKSTART",
    "ALLOWED_PREFIXES",
    "QuickstartStep",
    "parse_quickstart",
    "documented_budget",
    "run_clean_clone",
]

QUICKSTART = Path("docs/guide/quickstart.md")
#: The only commands a quickstart step may run.
ALLOWED_PREFIXES = ("uv sync --frozen", "uv run python -m tools.docs.stack ")
_STEP_RE = re.compile(r"^\d+\. .*?`(uv [^`]+)`(?:.*?[Ee]xpected line: `([^`]+)`)?")
_BUDGET_RE = re.compile(r"Time budget: (\d+) seconds\.")


@dataclass(frozen=True)
class QuickstartStep:
    """One documented quickstart command with the line it must print."""

    command: str
    expected: str | None


def parse_quickstart(text: str) -> list[QuickstartStep]:
    """Return the commands of the quickstart in order."""
    steps: list[QuickstartStep] = []
    for line in text.splitlines():
        match = _STEP_RE.match(line)
        if match:
            steps.append(QuickstartStep(command=match.group(1), expected=match.group(2)))
    return steps


def documented_budget(text: str) -> int:
    """Return the time budget in seconds stated by the quickstart."""
    match = _BUDGET_RE.search(text)
    if match is None:
        raise ValueError("the quickstart states no time budget")
    return int(match.group(1))


def _environment() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    for key in ("VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT", "PYTHONPATH", "GATE_ROOT"):
        env.pop(key, None)
    return env


def run_clean_clone(root: Path) -> tuple[float, list[str]]:
    """Clone *root*, follow the quickstart and return (seconds used, problems)."""
    text = (root / QUICKSTART).read_text(encoding="utf-8")
    steps = parse_quickstart(text)
    budget = documented_budget(text)
    errors: list[str] = []
    if not steps:
        return 0.0, ["the quickstart lists no command"]
    for step in steps:
        if not step.command.startswith(ALLOWED_PREFIXES):
            errors.append(f"quickstart command not allowed: {step.command}")
    if errors:
        return 0.0, errors
    git = shutil.which("git")
    uv = shutil.which("uv")
    if git is None or uv is None:
        return 0.0, ["git and uv are required for the clean-clone test"]
    env = _environment()
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="ctc-clean-clone-") as tmp:
        clone = Path(tmp) / "clone"
        result = subprocess.run(  # noqa: S603  # nosec B603 - fixed git executable and arguments
            [git, "clone", "--quiet", "--no-hardlinks", str(root.resolve()), str(clone)],
            env=env,
            capture_output=True,
            text=True,
            timeout=budget,
            check=False,
        )
        if result.returncode != 0:
            return time.monotonic() - start, [f"git clone exited {result.returncode}"]
        for step in steps:
            remaining = budget - (time.monotonic() - start)
            if remaining <= 0:
                errors.append(f"time budget of {budget} seconds exceeded")
                break
            argv = shlex.split(step.command)
            argv[0] = uv
            try:
                result = subprocess.run(  # noqa: S603  # nosec B603 - commands limited to ALLOWED_PREFIXES
                    argv,
                    cwd=clone,
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=remaining,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                errors.append(f"time budget of {budget} seconds exceeded at: {step.command}")
                break
            if result.returncode != 0:
                tail = (result.stderr or result.stdout).strip().splitlines()[-1:]
                errors.append(f"{step.command} exited {result.returncode}: {' '.join(tail)}")
                break
            if step.expected is not None and step.expected not in result.stdout.splitlines():
                errors.append(f"{step.command}: expected line not printed: {step.expected}")
    elapsed = time.monotonic() - start
    if elapsed > budget:
        errors.append(f"clean-clone test took {elapsed:.0f} s, budget {budget} s")
    return elapsed, errors
