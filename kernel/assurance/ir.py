"""Intermediate representation for proof-carrying decisions (A1).

The IR node is a frozen dataclass with a closed operator set and
leaf arguments (fact ids or literals).  No method performs I/O; the
evaluator is pure.  The same semantics are re-implemented offline in
``tools/verify-proof`` (which imports nothing from kernel), so the two
interpreters must stay in lock-step.
"""

from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass
from dataclasses import replace as _dc_replace
from typing import Literal

__all__ = ["IRNode", "IROperation", "evaluate_ir", "referenced_facts"]

#: The closed operator set (no other operators exist).
IROperation = Literal[
    "and",
    "or",
    "not",
    "eq",
    "ne",
    "lt",
    "le",
    "gt",
    "ge",
    "in",
    "exists",
    "date_before",
    "date_after",
]


@dataclass(frozen=True)
class IRNode:
    """One IR node: an operator over evaluated arguments.

    A ``str`` argument resolves to a fact when the id is present in the
    fact mapping, otherwise it is a literal string (used for ISO date
    literals).  ``int``/``float``/``bool`` arguments are literals.  Child
    nodes are evaluated recursively.
    """

    op: IROperation
    args: tuple[IRNode | str | int | float | bool, ...]


def _resolve(
    arg: IRNode | str | int | float | bool,
    facts: dict[str, object],
) -> object:
    """Resolve one argument: child node, fact id, or literal."""
    if isinstance(arg, IRNode):
        return evaluate_ir(arg, facts)
    if isinstance(arg, str):
        return facts.get(arg, arg)
    return arg


def evaluate_ir(node: IRNode, facts: dict[str, object]) -> object:
    """Evaluate *node* against *facts* (pure, no I/O).

    Comparison operators evaluate their arguments pairwise left to
    right.  ``in`` evaluates the first argument and tests membership in
    the remaining evaluated arguments.  ``exists`` tests fact presence.
    Date operators compare ISO-8601 date strings.
    """
    values = [_resolve(a, facts) for a in node.args]
    op = node.op
    if op == "and":
        return all(bool(v) for v in values)
    if op == "or":
        return any(bool(v) for v in values)
    if op == "not":
        return not bool(values[0]) if values else False
    if op == "eq":
        return values[0] == values[1]
    if op == "ne":
        return values[0] != values[1]
    if op == "lt":
        return values[0] < values[1]  # type: ignore[operator]
    if op == "le":
        return values[0] <= values[1]  # type: ignore[operator]
    if op == "gt":
        return values[0] > values[1]  # type: ignore[operator]
    if op == "ge":
        return values[0] >= values[1]  # type: ignore[operator]
    if op == "in":
        return values[0] in tuple(values[1:])
    if op == "exists":
        return bool(values[0]) if values else False
    if op == "date_before":
        return _to_date(values[0]) < _to_date(values[1])
    if op == "date_after":
        return _to_date(values[0]) > _to_date(values[1])
    raise ValueError(f"unsupported operator: {op}")


def _to_date(value: object) -> _dt.date:
    """Parse an ISO-8601 date string."""
    if isinstance(value, _dt.date):
        return value
    if isinstance(value, str):
        return _dt.date.fromisoformat(value[:10])
    raise ValueError(f"not a date: {value!r}")


def referenced_facts(node: IRNode) -> tuple[str, ...]:
    """Return the sorted fact ids referenced by *node* (pure)."""
    found: set[str] = set()
    _collect(node, found)
    return tuple(sorted(found))


def _collect(node: IRNode, found: set[str]) -> None:
    for arg in node.args:
        if isinstance(arg, IRNode):
            _collect(arg, found)
        elif isinstance(arg, str):
            found.add(arg)


def canonical_ir(node: IRNode) -> str:
    """Canonical serialization of *node* (pure, deterministic)."""
    parts: list[str] = [node.op]
    for arg in node.args:
        if isinstance(arg, IRNode):
            parts.append(f"({canonical_ir(arg)})")
        else:
            parts.append(repr(arg))
    return " ".join(parts)


def clone(node: IRNode, **overrides: object) -> IRNode:
    """Return a copy of *node* with field overrides (test helper)."""
    return _dc_replace(node, **overrides)  # type: ignore[arg-type]
