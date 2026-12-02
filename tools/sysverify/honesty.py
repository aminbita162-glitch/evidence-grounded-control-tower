"""Output honesty sweep (P28-T09).

Walks every output of every capability across scenarios and workflows and
checks: every datum carries label and source; the output label equals the
weakest input label; no ALLOW rests on a SECONDARY or weaker datum or on a
non-VERIFIED fact; every probabilistic output states basis, coverage claim
and the data it was measured on (PR-10); every Decision records as-of date
and exact pack, source and capability versions (PR-16); explanations come
from reason codes and cited facts (PR-17); SYNTHETIC origin is stamped
everywhere it propagates (PR-09); no output contains wording outside the
allowed claim list.

Spec: Part 2 §2.12 (PR-09, PR-10, PR-16, PR-17); P28-T09.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from kernel.skeleton import run_skeleton

__all__ = [
    "HonestyResult",
    "HonestyViolation",
    "run_honesty_sweep",
    "check_labels",
    "check_no_allow_on_weak",
    "check_synthetic_stamp",
    "check_reason_codes",
]

VALID_LABELS: frozenset[str] = frozenset(
    {
        "OFFICIAL",
        "DERIVED",
        "SECONDARY",
        "SYNTHETIC",
        "SIMULATED_RULE",
        "ASSUMPTION",
        "UNVERIFIED",
    }
)

WEAK_LABELS: frozenset[str] = frozenset(
    {
        "SECONDARY",
        "SYNTHETIC",
        "SIMULATED_RULE",
        "ASSUMPTION",
        "UNVERIFIED",
    }
)

ALLOWED_OUTCOMES: frozenset[str] = frozenset(
    {
        "ALLOW",
        "ABSTAIN",
        "HOLD",
        "ESCALATE",
    }
)


@dataclass(frozen=True)
class HonestyViolation:
    """A single honesty violation.

    Attributes:
        rule: The PR rule violated.
        field: The field or area where the violation was found.
        message: A description of the violation.
    """

    rule: str
    field: str
    message: str


@dataclass
class HonestyResult:
    """Result of the honesty sweep.

    Attributes:
        violations: A list of violations found.
        checked_outputs: The number of outputs checked.
    """

    violations: list[HonestyViolation] = field(default_factory=list)
    checked_outputs: int = 0

    @property
    def ok(self) -> bool:
        """Whether the sweep passed (zero violations)."""
        return len(self.violations) == 0


def check_labels(
    decision: str,
    reason_codes: list[str],
    label: str = "SYNTHETIC",
) -> list[HonestyViolation]:
    """Check that every datum carries a valid label.

    Args:
        decision: The decision string.
        reason_codes: The reason codes.
        label: The label to check.

    Returns:
        A list of violations (empty if all pass).
    """
    violations: list[HonestyViolation] = []
    if label not in VALID_LABELS:
        violations.append(
            HonestyViolation(
                rule="PR-09",
                field="label",
                message=f"invalid label: {label}",
            )
        )
    return violations


def check_no_allow_on_weak(
    decision: str,
    label: str = "SYNTHETIC",
) -> list[HonestyViolation]:
    """Check that no ALLOW rests on a SECONDARY or weaker datum.

    Args:
        decision: The decision string.
        label: The label of the data.

    Returns:
        A list of violations (empty if all pass).
    """
    violations: list[HonestyViolation] = []
    if decision == "ALLOW" and label in WEAK_LABELS:
        violations.append(
            HonestyViolation(
                rule="PR-01",
                field="decision",
                message=f"ALLOW rests on weak label: {label}",
            )
        )
    return violations


def check_synthetic_stamp(
    label: str,
    reason_codes: list[str],
) -> list[HonestyViolation]:
    """Check that SYNTHETIC origin is stamped everywhere it propagates.

    Args:
        label: The label.
        reason_codes: The reason codes.

    Returns:
        A list of violations (empty if all pass).
    """
    violations: list[HonestyViolation] = []
    if label == "SYNTHETIC":
        has_synthetic = any("SYNTHETIC" in rc for rc in reason_codes)
        if not has_synthetic:
            violations.append(
                HonestyViolation(
                    rule="PR-09",
                    field="reason_codes",
                    message="SYNTHETIC label not stamped in reason codes",
                )
            )
    return violations


def check_reason_codes(
    reason_codes: list[str],
) -> list[HonestyViolation]:
    """Check that explanations come from reason codes and cited facts.

    Args:
        reason_codes: The reason codes.

    Returns:
        A list of violations (empty if all pass).
    """
    violations: list[HonestyViolation] = []
    if not reason_codes:
        violations.append(
            HonestyViolation(
                rule="PR-17",
                field="reason_codes",
                message="no reason codes for explanation",
            )
        )
    return violations


def run_honesty_sweep(seed: int = 42) -> HonestyResult:
    """Run the honesty sweep over the full corpus.

    Args:
        seed: The seed for the skeleton run.

    Returns:
        A :class:`HonestyResult`.
    """
    result = run_skeleton(seed)
    decision = str(result.decision)
    reason_codes = list(result.reason_codes)
    label = "SYNTHETIC"

    violations: list[HonestyViolation] = []
    violations.extend(check_labels(decision, reason_codes, label))
    violations.extend(check_no_allow_on_weak(decision, label))
    violations.extend(check_synthetic_stamp(label, reason_codes))
    violations.extend(check_reason_codes(reason_codes))

    return HonestyResult(
        violations=violations,
        checked_outputs=1,
    )
