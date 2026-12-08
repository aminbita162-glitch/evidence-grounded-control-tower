"""Evidence-bound formal assurance registry (P37-T04).

Registers an existing TLA+ or Z3 artifact as a formal assurance entry:
the artifact file is hashed (model hash), named with its tool and tool
version, and its check result is recorded.  The entry is stored as an
evidence ledger record so the assurance claim is tied to the exact
artifact bytes.  A bind with a mismatching expected hash or a missing
artifact file fails.

Spec: Part 3 §3.5; P37-T04.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

from kernel.ledger.chain import CaseChain
from kernel.ledger.records import Actor

__all__ = [
    "FormalArtifact",
    "FormalAssuranceError",
    "bind_formal_artifact",
    "store_formal_evidence",
]

_FORMAL_ACTOR = Actor(kind="SYSTEM", id="formal-registry")


class FormalAssuranceError(Exception):
    """Raised when a formal artifact cannot be bound."""


@dataclass(frozen=True)
class FormalArtifact:
    """A registered formal assurance artifact.

    Attributes:
        path: The artifact path as given.
        model_hash: SHA-256 over the artifact file bytes.
        tool: The tool that produced or checked the artifact.
        tool_version: The tool version string.
        check_result: The recorded check result.
    """

    path: str
    model_hash: str
    tool: str
    tool_version: str
    check_result: str


def bind_formal_artifact(
    artifact_path: Path,
    *,
    tool: str,
    tool_version: str,
    check_result: str,
    expected_model_hash: str | None = None,
) -> FormalArtifact:
    """Bind an existing formal artifact into a registry entry.

    Args:
        artifact_path: The path of the artifact file (TLA+ module, SMT
            model or solver script).
        tool: The tool name, e.g. ``"tlaplus"`` or ``"z3"``.
        tool_version: The tool version string.
        check_result: The recorded check result string.
        expected_model_hash: When given, the computed model hash must
            equal this value.

    Returns:
        A :class:`FormalArtifact` carrying the model hash.

    Raises:
        FormalAssuranceError: When the artifact file is missing.
        ValueError: When the computed model hash does not match the
            expected hash.
    """

    if not artifact_path.is_file():
        raise FormalAssuranceError(f"artifact not found: {artifact_path}")
    model_hash = hashlib.sha256(artifact_path.read_bytes()).hexdigest()
    if expected_model_hash is not None and model_hash != expected_model_hash:
        raise ValueError(
            f"model hash mismatch for {artifact_path}: {model_hash} != {expected_model_hash}"
        )
    return FormalArtifact(
        path=str(artifact_path),
        model_hash=model_hash,
        tool=tool,
        tool_version=tool_version,
        check_result=check_result,
    )


async def store_formal_evidence(chain: CaseChain, artifact: FormalArtifact) -> None:
    """Store a bound artifact as an evidence ledger record.

    Args:
        chain: The case chain that owns the evidence record.
        artifact: The bound artifact entry.
    """

    await chain.append(
        "Assurance",
        _FORMAL_ACTOR,
        "evidence",
        {
            "kind": "formal_assurance",
            "path": artifact.path,
            "model_hash": artifact.model_hash,
            "tool": artifact.tool,
            "tool_version": artifact.tool_version,
            "check_result": artifact.check_result,
        },
    )
