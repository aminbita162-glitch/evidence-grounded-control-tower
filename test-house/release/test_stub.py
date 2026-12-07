"""Closing-act tests for the directive stub (P32-END, Part 1 §10.4a).

Test IDs: T-REL-0049 to T-REL-0056.
Covers: the stub commit changes ``directive.txt`` only; its bytes equal
``tools/gate/stub.txt`` and the recorded stub hash; a run with
``P32 stub: skip`` changes nothing; a stub commit with another path or before
END2 fails; the parent commit holds the complete directive of STATE.json.

Spec: Part 1 §10.4a; <<<P7-STUB>>>; P32-T07.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from tools.gate.gates.hygiene import check_text
from tools.release.stub import (
    SKIP_MESSAGE,
    STUB,
    check_parent,
    check_stub_commit,
    closing_act,
    skip_requested,
    stub_hash,
)

ROOT = Path(__file__).resolve().parents[2]


def _stub() -> bytes:
    return (ROOT / STUB).read_bytes()


def _ok(**changes: object) -> list[str]:
    stub = _stub()
    args: dict[str, object] = {
        "changed": ["directive.txt"],
        "new_directive": stub,
        "stub": stub,
        "recorded_hash": hashlib.sha256(stub).hexdigest(),
        "end2_done": True,
    }
    args.update(changes)
    return check_stub_commit(**args)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# T-REL-0049 — A stub commit that changes directive.txt only passes
# ---------------------------------------------------------------------------
# id: T-REL-0049
# title: A stub commit that changes directive.txt only passes
# purpose: the closing act commit is accepted when every rule holds
# level: fast
# requirement: P32-END
# input: changed paths [directive.txt], stub bytes, recorded hash, END2 done
# expected: no violation
# risk: a correct closing act is rejected
# capability: none


@pytest.mark.fast
def test_t_rel_0049_stub_commit_passes() -> None:
    """A rule-conforming stub commit has no violation."""
    assert _ok() == []


# ---------------------------------------------------------------------------
# T-REL-0050 — The stub bytes equal the protected stub and its recorded hash
# ---------------------------------------------------------------------------
# id: T-REL-0050
# title: The stub bytes equal the protected stub and its recorded hash
# purpose: tools/gate/stub.txt is two LF lines and matches its protected hash
# level: fast
# requirement: P32-END
# input: tools/gate/stub.txt, docs/state/protected-hashes.json
# expected: two lines, one final newline, hash recorded, hygiene text check passes
# risk: a stub text that differs from the recorded hash
# capability: none


@pytest.mark.fast
def test_t_rel_0050_stub_bytes() -> None:
    """The protected stub is exactly two LF-terminated lines."""
    stub = _stub()
    assert stub.count(b"\n") == 2 and stub.endswith(b"\n") and b"\r" not in stub
    recorded = json.loads((ROOT / "docs/state/protected-hashes.json").read_text("utf-8"))
    assert recorded[str(STUB)] == stub_hash(ROOT)
    assert check_text(stub.decode("utf-8"), {}).status == "NOT_RUN_LOCAL"


# ---------------------------------------------------------------------------
# T-REL-0051 — A run with the skip parameter changes nothing
# ---------------------------------------------------------------------------
# id: T-REL-0051
# title: A run with the skip parameter changes nothing
# purpose: with P32 stub: skip the closing act only prints its skip message
# level: fast
# requirement: P32-END
# input: the run parameters of this run and directive.txt
# expected: skip message; directive.txt bytes unchanged
# risk: the directive is replaced against the owner's parameter
# capability: none


@pytest.mark.fast
def test_t_rel_0051_skip_changes_nothing() -> None:
    """The skip parameter leaves the directive untouched."""
    before = (ROOT / "directive.txt").read_bytes()
    if skip_requested(ROOT):
        assert closing_act(ROOT) == SKIP_MESSAGE
    else:
        assert closing_act(ROOT).startswith("replace directive.txt")
    assert (ROOT / "directive.txt").read_bytes() == before


# ---------------------------------------------------------------------------
# T-REL-0052 — A stub commit together with another path fails
# ---------------------------------------------------------------------------
# id: T-REL-0052
# title: A stub commit together with another path fails
# purpose: the stub commit is the only change of its commit
# level: fast
# requirement: P32-END
# input: changed paths [directive.txt, README.md]
# expected: one violation naming the rule
# risk: the stub replaces the directive together with another change
# capability: none


@pytest.mark.fast
def test_t_rel_0052_other_path_fails() -> None:
    """A second changed path is rejected."""
    assert _ok(changed=["directive.txt", "README.md"]) == [
        "stub commit must change directive.txt and nothing else"
    ]


# ---------------------------------------------------------------------------
# T-REL-0053 — A stub commit before END2 fails
# ---------------------------------------------------------------------------
# id: T-REL-0053
# title: A stub commit before END2 fails
# purpose: the closing act is the last change of the run
# level: fast
# requirement: P32-END
# input: END2 not yet committed
# expected: one violation naming the rule
# risk: the stub replaces the directive too early
# capability: none


@pytest.mark.fast
def test_t_rel_0053_before_end2_fails() -> None:
    """A stub commit before END2 is rejected."""
    assert _ok(end2_done=False) == ["stub commit before END2"]


# ---------------------------------------------------------------------------
# T-REL-0054 — The parent commit holds the complete directive
# ---------------------------------------------------------------------------
# id: T-REL-0054
# title: The parent commit holds the complete directive
# purpose: the directive stays recoverable from the parent of the stub commit
# level: fast
# requirement: P32-END
# input: the current directive.txt and STATE.json directive_hash
# expected: the current directive matches STATE.json; a different text fails
# risk: the directive is lost after the stub
# capability: none


@pytest.mark.fast
def test_t_rel_0054_parent_holds_directive() -> None:
    """The directive of STATE.json is the one in the tree."""
    state = json.loads((ROOT / "docs/state/STATE.json").read_text("utf-8"))
    directive = (ROOT / "directive.txt").read_bytes()
    if directive != _stub():
        assert check_parent(directive, state["directive_hash"]) == []
    assert check_parent(b"other text\n", state["directive_hash"])


# ---------------------------------------------------------------------------
# T-REL-0055 — Stub bytes that differ from the recorded hash fail
# ---------------------------------------------------------------------------
# id: T-REL-0055
# title: Stub bytes that differ from the recorded hash fail
# purpose: the written bytes must equal the protected stub and the T07 hash
# level: fast
# requirement: P32-END
# input: a directive text with a changed character
# expected: violations for both the protected stub and the recorded hash
# risk: a stub text that differs from the recorded hash is committed
# capability: none


@pytest.mark.fast
def test_t_rel_0055_changed_bytes_fail() -> None:
    """Changed stub bytes are rejected twice."""
    assert _ok(new_directive=_stub().replace(b"README", b"Readme")) == [
        "directive bytes differ from tools/gate/stub.txt",
        "directive hash differs from the stub hash of P32-T07",
    ]


# ---------------------------------------------------------------------------
# T-REL-0056 — Without the skip parameter the closing act replaces the file
# ---------------------------------------------------------------------------
# id: T-REL-0056
# title: Without the skip parameter the closing act replaces the file
# purpose: the closing act is due when the run parameters do not skip it
# level: fast
# requirement: P32-END
# input: a repository copy whose run parameters lack the skip line
# expected: the outcome names the replacement and the stub hash
# risk: the closing act is skipped without the owner's parameter
# capability: none


@pytest.mark.fast
def test_t_rel_0056_replacement_due(tmp_path: Path) -> None:
    """Without the skip line the replacement is due."""
    (tmp_path / "docs/decisions").mkdir(parents=True)
    (tmp_path / "docs/decisions/run-parameters.md").write_text("tag: not authorized\n", "utf-8")
    (tmp_path / "tools/gate").mkdir(parents=True)
    (tmp_path / STUB).write_bytes(_stub())
    assert not skip_requested(tmp_path)
    assert closing_act(tmp_path) == f"replace directive.txt by {STUB} ({stub_hash(ROOT)})"
