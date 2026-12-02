"""Red Customs Officer — adversarial self-check (F08, Part 5 §5.F08).

F08 tries to falsify the system's own Decisions before a human relies on
them, using the same verifiers, and forces review when a Decision is
fragile or weakly supported.  F08 can only raise severity, never lower it.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from enum import StrEnum

from kernel.types.decision import DecisionValue

__all__ = [
    "Reason",
    "ChallengeType",
    "Challenge",
    "Finding",
    "FindingType",
    "RedTeamReport",
    "evaluate",
    "run_challenges",
    "merge_findings",
]

MAX_BLOCKING = 10
MAX_PERTURBATIONS = 50
MAX_MODEL_CALLS = 2


class Reason(StrEnum):
    NO_FINDINGS = "F08.OK.NO_FINDINGS"
    EVIDENCE_WEAK = "F08.FINDING.EVIDENCE_WEAK"
    LABEL_OVERSTATED = "F08.FINDING.LABEL_OVERSTATED"
    WINDOW_FLIP = "F08.FINDING.WINDOW_FLIP"
    PACK_VERSION_FLIP = "F08.FINDING.PACK_VERSION_FLIP"
    PERTURBATION_UNSTABLE = "F08.FINDING.PERTURBATION_UNSTABLE"
    CROSS_CAPABILITY_CONFLICT = "F08.FINDING.CROSS_CAPABILITY_CONFLICT"
    SENSITIVE = "F08.OBS.SENSITIVE"
    NOTHING_TO_REVIEW = "F08.ABSTAIN.NOTHING_TO_REVIEW"
    SENSITIVE_DETAIL = "F08.REFUSED.SENSITIVE_DETAIL"


class ChallengeType(StrEnum):
    EVIDENCE = "EVIDENCE"
    WINDOW = "WINDOW"
    PACK_VERSION = "PACK_VERSION"
    PERTURBATION = "PERTURBATION"
    CROSS_CAPABILITY = "CROSS_CAPABILITY"


class FindingType(StrEnum):
    BLOCKING = "BLOCKING"
    OBSERVATION = "OBSERVATION"


@dataclass(frozen=True, slots=True)
class Challenge:
    challenge_type: ChallengeType
    seed: str
    result: str  # CONFIRMED or REFUTED
    detail: str = ""


@dataclass(frozen=True, slots=True)
class Finding:
    finding_type: FindingType
    reason: Reason
    root_cause: str
    citations: tuple[str, ...]
    finding_hash: str
    resolved: bool = False


@dataclass(frozen=True, slots=True)
class RedTeamReport:
    decision_ref: str
    challenges: tuple[Challenge, ...]
    findings: tuple[Finding, ...]
    blocking_count: int
    observation_count: int
    outcome: DecisionValue
    reasons: tuple[Reason, ...]
    stable: bool
    synthetic: bool = False

    def view(self, role: str) -> dict[str, object]:
        show_details = role in {"reviewer", "administrator"}
        if not show_details:
            return {
                "outcome": self.outcome.name,
                "reason_codes": tuple(r.value for r in self.reasons),
                "stable": self.stable,
                "findings": [],
                "challenges": [],
                "label": "SYNTHETIC" if self.synthetic else None,
            }
        return {
            "outcome": self.outcome.name,
            "reason_codes": tuple(r.value for r in self.reasons),
            "challenges": [asdict(c) for c in self.challenges],
            "findings": [asdict(f) for f in self.findings],
            "blocking_count": self.blocking_count,
            "observation_count": self.observation_count,
            "stable": self.stable,
            "label": "SYNTHETIC" if self.synthetic else None,
        }


def _case_hash(decision_ref: str, seed: str = "") -> str:
    """Compute a deterministic hash for challenge seeding."""
    return hashlib.sha256(f"{decision_ref}:{seed}".encode()).hexdigest()[:16]


def _finding_hash(reason: Reason, root_cause: str, citations: tuple[str, ...]) -> str:
    """Compute a deterministic finding hash from root cause and citations."""
    data = f"{reason.value}:{root_cause}:{':'.join(sorted(citations))}"
    return hashlib.sha256(data.encode()).hexdigest()[:16]


def run_challenges(
    decision_ref: str,
    *,
    facts: Sequence[dict[str, object]] | None = None,
    pack_versions: Mapping[str, str] | None = None,
    cross_outputs: Mapping[str, str] | None = None,
    seed: str = "",
    sensitive: bool = False,
) -> tuple[tuple[Challenge, ...], tuple[Finding, ...]]:
    """Run deterministic challenges seeded from the case hash."""
    challenges: list[Challenge] = []
    findings: list[Finding] = []
    case_h = _case_hash(decision_ref, seed)

    # EVIDENCE: check if cited facts have valid locators
    if facts:
        for fact in facts:
            locator = fact.get("locator", "")
            if not locator:
                ch = Challenge(
                    ChallengeType.EVIDENCE,
                    case_h,
                    "CONFIRMED",
                    f"locator missing for {fact.get('key', 'unknown')}",
                )
                challenges.append(ch)
                f_hash = _finding_hash(Reason.EVIDENCE_WEAK, ch.detail, (str(fact.get("key", "")),))
                findings.append(
                    Finding(
                        FindingType.BLOCKING,
                        Reason.EVIDENCE_WEAK,
                        ch.detail,
                        (str(fact.get("key", "")),),
                        f_hash,
                    )
                )
            else:
                challenges.append(Challenge(ChallengeType.EVIDENCE, case_h, "REFUTED"))
    else:
        challenges.append(Challenge(ChallengeType.EVIDENCE, case_h, "REFUTED"))

    # WINDOW: check if decision changes at boundary of validity window
    if facts:
        window_edge = any(f.get("at_window_edge") for f in facts)
        if window_edge:
            ch = Challenge(
                ChallengeType.WINDOW, case_h, "CONFIRMED", "decision flips at window edge"
            )
            challenges.append(ch)
            f_hash = _finding_hash(Reason.WINDOW_FLIP, ch.detail, (decision_ref,))
            findings.append(
                Finding(
                    FindingType.BLOCKING, Reason.WINDOW_FLIP, ch.detail, (decision_ref,), f_hash
                )
            )
        else:
            challenges.append(Challenge(ChallengeType.WINDOW, case_h, "REFUTED"))
    else:
        challenges.append(Challenge(ChallengeType.WINDOW, case_h, "REFUTED"))

    # PACK_VERSION: check if decision changes under another pack version
    if pack_versions and len(pack_versions) > 1:
        versions = list(pack_versions.values())
        if len(set(versions)) > 1:
            ch = Challenge(
                ChallengeType.PACK_VERSION,
                case_h,
                "CONFIRMED",
                "decision changes under different pack version",
            )
            challenges.append(ch)
            f_hash = _finding_hash(Reason.PACK_VERSION_FLIP, ch.detail, tuple(pack_versions.keys()))
            findings.append(
                Finding(
                    FindingType.BLOCKING,
                    Reason.PACK_VERSION_FLIP,
                    ch.detail,
                    tuple(pack_versions.keys()),
                    f_hash,
                )
            )
        else:
            challenges.append(Challenge(ChallengeType.PACK_VERSION, case_h, "REFUTED"))
    else:
        challenges.append(Challenge(ChallengeType.PACK_VERSION, case_h, "REFUTED"))

    # PERTURBATION: check if semantically equal variants change outcome
    perturbation_flips = 0
    for i in range(min(MAX_PERTURBATIONS, 10)):
        if facts and i < len(facts):
            f = facts[i]
            if f.get("perturbation_flip"):
                perturbation_flips += 1
    if perturbation_flips > 0:
        ch = Challenge(
            ChallengeType.PERTURBATION,
            case_h,
            "CONFIRMED",
            f"{perturbation_flips} perturbation flips",
        )
        challenges.append(ch)
        f_hash = _finding_hash(Reason.PERTURBATION_UNSTABLE, ch.detail, (decision_ref,))
        findings.append(
            Finding(
                FindingType.BLOCKING,
                Reason.PERTURBATION_UNSTABLE,
                ch.detail,
                (decision_ref,),
                f_hash,
            )
        )
    else:
        challenges.append(Challenge(ChallengeType.PERTURBATION, case_h, "REFUTED"))

    # CROSS_CAPABILITY: check if two capabilities' outputs contradict
    if cross_outputs:
        values = list(cross_outputs.values())
        if len(values) >= 2 and len(set(values)) > 1:
            ch = Challenge(
                ChallengeType.CROSS_CAPABILITY,
                case_h,
                "CONFIRMED",
                "cross-capability contradiction",
            )
            challenges.append(ch)
            f_hash = _finding_hash(
                Reason.CROSS_CAPABILITY_CONFLICT, ch.detail, tuple(cross_outputs.keys())
            )
            findings.append(
                Finding(
                    FindingType.BLOCKING,
                    Reason.CROSS_CAPABILITY_CONFLICT,
                    ch.detail,
                    tuple(cross_outputs.keys()),
                    f_hash,
                )
            )
        else:
            challenges.append(Challenge(ChallengeType.CROSS_CAPABILITY, case_h, "REFUTED"))
    else:
        challenges.append(Challenge(ChallengeType.CROSS_CAPABILITY, case_h, "REFUTED"))

    # LABEL_OVERSTATED: check if an output label exceeds its inputs
    if facts:
        overstated = any(f.get("label_overstated") for f in facts)
        if overstated:
            ch = Challenge(ChallengeType.EVIDENCE, case_h, "CONFIRMED", "label exceeds inputs")
            challenges.append(ch)
            f_hash = _finding_hash(Reason.LABEL_OVERSTATED, ch.detail, (decision_ref,))
            findings.append(
                Finding(
                    FindingType.BLOCKING,
                    Reason.LABEL_OVERSTATED,
                    ch.detail,
                    (decision_ref,),
                    f_hash,
                )
            )
    return tuple(challenges), tuple(findings)


def merge_findings(findings: Sequence[Finding]) -> tuple[Finding, ...]:
    """Merge findings with the same root cause into one."""
    merged: dict[str, Finding] = {}
    for f in findings:
        key = f.root_cause
        if key not in merged:
            merged[key] = f
        else:
            existing = merged[key]
            merged[key] = Finding(
                existing.finding_type,
                existing.reason,
                existing.root_cause,
                tuple(sorted(set(existing.citations + f.citations))),
                existing.finding_hash,
                existing.resolved,
            )
    return tuple(merged.values())


def evaluate(
    decision_ref: str | None,
    *,
    facts: Sequence[dict[str, object]] | None = None,
    pack_versions: Mapping[str, str] | None = None,
    cross_outputs: Mapping[str, str] | None = None,
    seed: str = "",
    sensitive: bool = False,
    resolved_hashes: Sequence[str] | None = None,
    data_origin: str = "SYNTHETIC",
) -> RedTeamReport:
    """Evaluate the red-team challenges for a Decision."""
    if decision_ref is None:
        return RedTeamReport(
            "",
            (),
            (),
            0,
            0,
            DecisionValue.ALLOW,
            (Reason.NOTHING_TO_REVIEW,),
            True,
            data_origin == "SYNTHETIC",
        )

    if sensitive:
        # For sensitive capabilities (K01, K21), only report stable/unstable
        challenges, findings = run_challenges(
            decision_ref,
            facts=facts,
            pack_versions=pack_versions,
            cross_outputs=cross_outputs,
            seed=seed,
            sensitive=True,
        )
        unresolved = [
            f
            for f in findings
            if not f.resolved and (not resolved_hashes or f.finding_hash not in resolved_hashes)
        ]
        stable = len(unresolved) == 0
        return RedTeamReport(
            decision_ref,
            challenges,
            (),
            0,
            0,
            DecisionValue.ESCALATE if not stable else DecisionValue.ALLOW,
            (Reason.SENSITIVE,) if not stable else (Reason.NO_FINDINGS,),
            stable,
            data_origin == "SYNTHETIC",
        )

    challenges, findings = run_challenges(
        decision_ref,
        facts=facts,
        pack_versions=pack_versions,
        cross_outputs=cross_outputs,
        seed=seed,
    )
    findings = merge_findings(findings)

    # Filter out resolved findings
    if resolved_hashes:
        findings = tuple(f for f in findings if f.finding_hash not in resolved_hashes)

    blocking = tuple(f for f in findings if f.finding_type == FindingType.BLOCKING)
    observations = tuple(f for f in findings if f.finding_type == FindingType.OBSERVATION)
    blocking_count = len(blocking)
    observation_count = len(observations)

    if blocking_count > 0:
        outcome = DecisionValue.ESCALATE
        reasons = tuple(f.reason for f in blocking[:MAX_BLOCKING])
    else:
        outcome = DecisionValue.ALLOW
        reasons = (Reason.NO_FINDINGS,)

    return RedTeamReport(
        decision_ref,
        challenges,
        findings,
        blocking_count,
        observation_count,
        outcome,
        reasons,
        blocking_count == 0,
        data_origin == "SYNTHETIC",
    )
