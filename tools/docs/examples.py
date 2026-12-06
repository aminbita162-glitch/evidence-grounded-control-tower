"""Collect and run the documented examples (P31-T03, P31-T04, P31-T09).

A documented example is a fenced block whose first line is a shell prompt
followed by a command, and whose remaining lines are the exact output that the
command prints::

    $ python -m tools.docs.stack rb-01-start-stop
    stack: started

Only commands of the form ``python -m tools.docs.stack <procedure>`` are
accepted; any other command in an example block fails, so a document cannot
carry a command that the docs gate does not execute.  Each command is run
against the in-process demo stack and its printed lines must equal the
documented lines exactly.  An unknown procedure (a stale command) and a
changed result both fail.

Spec: Part 4 §4.8; P31-T03; P31-T04; P31-T09.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from tools.docs.stack import StackError, run_procedure

__all__ = [
    "COMMAND_PREFIX",
    "Example",
    "collect_examples",
    "check_examples",
    "run_example",
]

COMMAND_PREFIX = "python -m tools.docs.stack "

_FENCE_RE = re.compile(r"^```[A-Za-z0-9_-]*\s*$")
_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


@dataclass(frozen=True)
class Example:
    """One documented command with its documented output."""

    path: Path
    line: int
    command: str
    expected: tuple[str, ...]


def collect_examples(path: Path) -> list[Example]:
    """Return every example block of the Markdown file *path*."""
    lines = path.read_text(encoding="utf-8").splitlines()
    examples: list[Example] = []
    index = 0
    while index < len(lines):
        if not _FENCE_RE.match(lines[index]):
            index += 1
            continue
        start = index + 1
        end = start
        while end < len(lines) and lines[end].strip() != "```":
            end += 1
        body = lines[start:end]
        if body and body[0].startswith("$ "):
            examples.append(
                Example(
                    path=path,
                    line=start + 1,
                    command=body[0][2:].strip(),
                    expected=tuple(body[1:]),
                )
            )
        index = end + 1
    return examples


def run_example(example: Example) -> list[str]:
    """Run *example* and return the problems found (empty when it matches)."""
    where = f"{example.path.as_posix()}:{example.line}"
    if not example.command.startswith(COMMAND_PREFIX):
        return [f"{where}: command is not executable by the docs gate: {example.command}"]
    name = example.command[len(COMMAND_PREFIX) :].strip()
    if not _NAME_RE.match(name):
        return [f"{where}: malformed procedure name: {name}"]
    try:
        actual = run_procedure(name)
    except StackError as exc:
        return [f"{where}: stale command: {exc}"]
    except Exception as exc:  # a documented procedure that crashes is a failure
        return [f"{where}: command failed: {type(exc).__name__}: {exc}"]
    if tuple(actual) != example.expected:
        return [
            f"{where}: output differs for {name}: expected {list(example.expected)}, got {actual}"
        ]
    return []


def check_examples(paths: list[Path]) -> tuple[int, list[str]]:
    """Run every example of every file in *paths*.

    Returns the number of examples run and the list of problems.
    """
    count = 0
    errors: list[str] = []
    for path in paths:
        for example in collect_examples(path):
            count += 1
            errors.extend(run_example(example))
    return count, errors
