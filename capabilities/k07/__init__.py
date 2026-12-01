"""Sequence release and delivery-order steps respecting blockers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]


class Status(StrEnum):
    PROVIDED = "K07.PLAN.PROVIDED"
    BLOCKED = "K07.PLAN.BLOCKED"
    INDICATIVE = "K07.PLAN.INDICATIVE"
    NO_FEASIBLE_SCHEDULE = "K07.NEEDS_REVIEW.NO_FEASIBLE_SCHEDULE"
    VERIFIER_MISMATCH = "K07.NEEDS_REVIEW.VERIFIER_MISMATCH"
    TEMPLATE_MISSING = "K07.ABSTAIN.TEMPLATE_MISSING"
    CLOCK_MISSING = "K07.ABSTAIN.CLOCK_MISSING"
    INPUT_NOT_VERIFIED = "K07.ABSTAIN.INPUT_NOT_VERIFIED"


class CaseOutcome(StrEnum):
    ALLOW = "ALLOW"
    HOLD = "HOLD"
    ESCALATE = "ESCALATE"
    ABSTAIN = "ABSTAIN"


class Record(BaseModel):  # type: ignore[explicit-any]
    model_config = ConfigDict(frozen=True, extra="forbid")


class WorkflowStep(Record):  # type: ignore[explicit-any]
    step_id: Text
    actor: Text
    duration: int
    is_release: bool = False
    is_delivery: bool = False
    prerequisites: tuple[Text, ...] = ()
    cut_off: int | None = None


class ReleaseTemplate(Record):  # type: ignore[explicit-any]
    template_id: Text
    version: Text
    label: Text = "DERIVED"
    valid_from: date
    valid_until: date
    steps: tuple[WorkflowStep, ...]


class Blocker(Record):  # type: ignore[explicit-any]
    capability: Text
    kind: Text
    description: Text
    resolved: bool = False


class CredentialStatus(Record):  # type: ignore[explicit-any]
    kind: Text
    valid: bool
    evaluated: bool = True


class CaseFacts(Record):  # type: ignore[explicit-any]
    tenant_id: Text
    case_id: Text
    case_outcome: CaseOutcome = CaseOutcome.ALLOW
    blockers: tuple[Blocker, ...] = ()
    credentials: tuple[CredentialStatus, ...] = ()
    f03_clock_available: bool = True
    f07_evaluated: bool = True
    k02_evaluated: bool = True
    upstream_present: bool = True
    synthetic: bool = False
    evaluation_time: str = ""


@dataclass(frozen=True, slots=True)
class ScheduledStep:
    step_id: str
    actor: str
    start_day: int
    end_day: int
    slack: int


class ReleaseSchedule(BaseModel):  # type: ignore[explicit-any]
    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Status
    steps: tuple[dict[str, object], ...] = ()
    critical_path: tuple[str, ...] = ()
    blockers: tuple[dict[str, object], ...] = ()
    next_actions: tuple[dict[str, object], ...] = ()
    optional_absent: tuple[str, ...] = ()
    relaxation_set: tuple[dict[str, object], ...] = ()
    template_id: str | None = None
    template_version: str | None = None
    template_label: str | None = None
    synthetic: bool = False
    evaluation_time: str = ""

    @property
    def outcome(self) -> Status:
        return self.status


def evaluate(
    facts: CaseFacts,
    template: ReleaseTemplate | None,
    at: datetime,
) -> ReleaseSchedule:
    """Evaluate the release and DO schedule."""
    eval_date = at.date()

    if not facts.upstream_present:
        return ReleaseSchedule(
            status=Status.INPUT_NOT_VERIFIED,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
        )
    if template is None:
        return ReleaseSchedule(
            status=Status.TEMPLATE_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
        )
    if template.valid_from > eval_date or template.valid_until < eval_date:
        return ReleaseSchedule(
            status=Status.TEMPLATE_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
        )
    if not facts.f03_clock_available:
        return ReleaseSchedule(
            status=Status.CLOCK_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
        )

    # Check for unresolved blockers
    unresolved = [b for b in facts.blockers if not b.resolved]
    case_blocked = facts.case_outcome in (CaseOutcome.HOLD, CaseOutcome.ESCALATE)

    # Build the schedule
    scheduled: list[ScheduledStep] = []
    current_day = 0
    blockers_list: list[dict[str, object]] = []

    # Add resolving steps for unresolved blockers
    for b in unresolved:
        blockers_list.append(
            {
                "capability": b.capability,
                "kind": b.kind,
                "description": b.description,
                "resolved": b.resolved,
            }
        )
        if not b.resolved:
            scheduled.append(
                ScheduledStep(
                    step_id=f"resolve-{b.capability}",
                    actor="ROLE-MANAGER",
                    start_day=current_day,
                    end_day=current_day + 1,
                    slack=0,
                )
            )
            current_day += 1

    # Schedule workflow steps — no release/delivery before blockers resolved
    for step in template.steps:
        if (step.is_release or step.is_delivery) and (unresolved or case_blocked):
            # Don't schedule release/delivery steps while blockers exist
            # or while case outcome is HOLD/ESCALATE
            blockers_list.append(
                {
                    "capability": "case",
                    "kind": "outcome",
                    "description": f"case outcome is {facts.case_outcome.value}",
                    "resolved": False,
                }
            )
            continue

        # Check prerequisites
        prereq_day = current_day
        for prereq in step.prerequisites:
            for s in scheduled:
                if s.step_id == prereq:
                    prereq_day = max(prereq_day, s.end_day)

        start = prereq_day
        end = start + step.duration
        slack = 0
        if step.cut_off is not None:
            slack = step.cut_off - end

        scheduled.append(
            ScheduledStep(
                step_id=step.step_id,
                actor=step.actor,
                start_day=start,
                end_day=end,
                slack=slack,
            )
        )
        current_day = end

    # Check cut-off feasibility
    for s in scheduled:
        for step in template.steps:
            if step.step_id == s.step_id and step.cut_off is not None and s.end_day > step.cut_off:
                return ReleaseSchedule(
                    status=Status.NO_FEASIBLE_SCHEDULE,
                    relaxation_set=(
                        {
                            "kind": "cut_off",
                            "step": step.step_id,
                            "cut_off": step.cut_off,
                            "actual": s.end_day,
                        },
                    ),
                    synthetic=facts.synthetic,
                    evaluation_time=at.isoformat(),
                    template_id=template.template_id,
                    template_version=template.version,
                    template_label=template.label,
                )

    # Determine status
    is_indicative = template.label not in ("DERIVED", "OFFICIAL")
    has_blockers = bool(unresolved) or case_blocked

    if is_indicative:
        status = Status.INDICATIVE
    elif has_blockers:
        status = Status.BLOCKED
    else:
        status = Status.PROVIDED

    # Optional inputs absent
    optional_absent: list[str] = []
    if not facts.f07_evaluated:
        optional_absent.append("F07")

    return ReleaseSchedule(
        status=status,
        steps=tuple(
            {
                "step_id": s.step_id,
                "actor": s.actor,
                "start_day": s.start_day,
                "end_day": s.end_day,
                "slack": s.slack,
            }
            for s in scheduled
        ),
        critical_path=tuple(s.step_id for s in scheduled if s.slack == 0),
        blockers=tuple(blockers_list),
        next_actions=tuple(
            {
                "actor": s.actor,
                "step_id": s.step_id,
                "start_day": s.start_day,
            }
            for s in scheduled
            if s.start_day <= 1
        ),
        optional_absent=tuple(optional_absent),
        synthetic=facts.synthetic,
        evaluation_time=at.isoformat(),
        template_id=template.template_id,
        template_version=template.version,
        template_label=template.label,
    )
