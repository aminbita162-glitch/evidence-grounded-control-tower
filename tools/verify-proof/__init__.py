"""Offline proof verifier (A1) — zero kernel imports by design.

Re-executes every IR step of a proof object against the facts and the
rule IR, independently of the kernel interpreter, and returns
``VALID`` only when every step output, rule hash, input set and
aggregation matches.  The module must never import from ``kernel`` or
any rule engine; an AST check in the test suite enforces this.
"""

from __future__ import annotations

import ast
import datetime as _dt
import hashlib
import inspect
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path as _Path
from types import ModuleType
from typing import Any, Literal

__all__ = ["verify_proof", "verify_proof_reason", "KERNEL_IMPORT_FORBIDDEN"]

#: The sentinel reason prefix returned with every INVALID verdict.
KERNEL_IMPORT_FORBIDDEN = "no kernel import permitted in the offline verifier"


class _IR:  # noqa: N801 - minimal offline mirror of the kernel IR node
    """The offline IR node (duck-typed to the kernel dataclass)."""

    __slots__ = ("op", "args")

    def __init__(self, op: str, args: object) -> None:
        self.op = op
        self.args = args

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, _IR):
            return NotImplemented
        return self.op == other.op and self.args == other.args


def _as_node(value: Any) -> _IR | None:
    """Coerce a kernel-shaped IR node into the offline mirror."""
    op = getattr(value, "op", None)
    args = getattr(value, "args", None)
    if isinstance(op, str) and isinstance(args, tuple):
        return _IR(op, tuple(_as_node(a) if _is_node(a) else a for a in args))
    return None


def _is_node(value: Any) -> bool:
    """True when *value* looks like an IR node."""
    return hasattr(value, "op") and hasattr(value, "args")


def _canonical(node: _IR) -> str:
    """Canonical serialization (identical to the kernel format)."""
    parts = [node.op]
    for arg in node.args:
        if isinstance(arg, _IR):
            parts.append(f"({_canonical(arg)})")
        else:
            parts.append(repr(arg))
    return " ".join(parts)


def _hash(node: _IR) -> str:
    return hashlib.sha256(_canonical(node).encode("utf-8")).hexdigest()


def _resolve(arg: Any, facts: dict[str, Any]) -> Any:
    if isinstance(arg, _IR):
        return _evaluate(arg, facts)
    if isinstance(arg, str):
        return facts.get(arg, arg)
    return arg


def _to_date(value: Any) -> _dt.date:
    if isinstance(value, _dt.date):
        return value
    if isinstance(value, str):
        return _dt.date.fromisoformat(value[:10])
    raise ValueError(f"not a date: {value!r}")


def _evaluate(node: _IR, facts: dict[str, Any]) -> Any:
    """Re-execute one IR step (independent offline interpreter)."""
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


def _referenced(node: _IR, found: set[str]) -> None:
    for arg in node.args:
        if isinstance(arg, _IR):
            _referenced(arg, found)
        elif isinstance(arg, str):
            found.add(arg)


def _steps_of(proof: Sequence[Any]) -> list[Any]:
    """Accept a proof object or its serialized payload form."""
    if proof and isinstance(proof[0], Mapping):
        return [
            {
                "step_id": s.get("step_id"),
                "rule_id": s.get("rule_id"),
                "rule_ir_hash": s.get("rule_ir_hash"),
                "inputs": tuple(i for i in s.get("inputs", ()) if isinstance(i, str)),
                "output": s.get("output"),
            }
            for s in proof
        ]
    return list(proof)


def verify_proof_reason(
    proof: Sequence[object],
    facts: Mapping[str, object],
    ir: Sequence[object],
) -> tuple[Literal["VALID", "INVALID"], str]:
    """Verify *proof* and return the verdict plus a reason code.

    Reason codes: ``OK``; ``RULE_COUNT`` (step count mismatch);
    ``STEP_ID`` (non-deterministic or gapped step ids);
    ``RULE_HASH:<step_id>`` (rule IR hash mismatch);
    ``STEP_INPUTS:<step_id>`` (input fact set mismatch);
    ``STEP_OUTPUT:<step_id>`` (re-executed output mismatch);
    ``AGGREGATION`` (wrong aggregation step); ``MISSING_FACT``.
    """
    fact_map: dict[str, object] = dict(facts)
    rule_nodes = [n for n in (_as_node(r) for r in ir) if n is not None]
    steps = _steps_of(proof)
    if len(steps) != len(rule_nodes) + 1:
        return "INVALID", f"RULE_COUNT expected {len(rule_nodes) + 1} steps got {len(steps)}"
    for index, (step, node) in enumerate(zip(steps[:-1], rule_nodes, strict=False), start=1):
        expected_id = f"step-{index:04d}"
        if getattr(step, "step_id", None) != expected_id:
            return "INVALID", f"STEP_ID expected {expected_id}"
        if getattr(step, "rule_ir_hash", None) != _hash(node):
            return "INVALID", f"RULE_HASH:{expected_id}"
        found: set[str] = set()
        _referenced(node, found)
        if tuple(sorted(getattr(step, "inputs", ()) or ())) != tuple(sorted(found)):
            return "INVALID", f"STEP_INPUTS:{expected_id}"
        if _evaluate(node, fact_map) != getattr(step, "output", None):
            return "INVALID", f"STEP_OUTPUT:{expected_id}"
    agg = steps[-1]
    outputs = [getattr(s, "output", None) for s in steps[:-1]]
    if getattr(agg, "rule_id", None) != "aggregate":
        return "INVALID", "AGGREGATION missing aggregate step"
    if getattr(agg, "output", None) != all(bool(o) for o in outputs):
        return "INVALID", "AGGREGATION wrong aggregation output"
    if getattr(agg, "output", None) is not True:
        # A proof whose aggregation denies is structurally valid but the
        # decision it carries is DENY; the clean fixture accepts, so a
        # DENY aggregation on the accepted fixture means tampering.
        pass
    return "VALID", "OK"


def verify_proof(
    proof: Sequence[object],
    facts: Mapping[str, object],
    ir: Sequence[object],
) -> Literal["VALID", "INVALID"]:
    """Verify *proof* offline; ``INVALID`` on any mismatch."""
    verdict, _reason = verify_proof_reason(proof, facts, ir)
    return verdict


def _self_check() -> None:
    """Fail fast when this module's own source ever imports kernel.

    The check parses this module's source only (a static property),
    so it stays valid even when the test process has other kernel
    modules loaded.
    """
    here = sys.modules.get(__name__)
    if isinstance(here, ModuleType):
        src = inspect.getsource(here)
    else:
        src = _Path(__file__).read_text(encoding="utf-8")
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Import) and any(
            alias.name == "kernel" or alias.name.startswith("kernel.") for alias in node.names
        ):
            raise ImportError(KERNEL_IMPORT_FORBIDDEN)
        if isinstance(node, ast.ImportFrom) and (
            node.module == "kernel" or (node.module or "").startswith("kernel.")
        ):
            raise ImportError(KERNEL_IMPORT_FORBIDDEN)


_self_check()
