"""Schedule parallel permit applications to meet a deadline."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]


class Status(StrEnum):
    PROVIDED = "K11.PLAN.PROVIDED"
    AT_RISK = "K11.PLAN.AT_RISK"
    INDICATIVE = "K11.PLAN.INDICATIVE"
    DEADLINE_INFEASIBLE = "K11.NEEDS_REVIEW.DEADLINE_INFEASIBLE"
    VERIFIER_MISMATCH = "K11.NEEDS_REVIEW.VERIFIER_MISMATCH"
    NO_OPEN_PERMITS = "K11.ABSTAIN.NO_OPEN_PERMITS"
    REQUIREMENTS_UNAVAILABLE = "K11.ABSTAIN.REQUIREMENTS_UNAVAILABLE"
    PROCESS_PACK_MISSING = "K11.ABSTAIN.PROCESS_PACK_MISSING"
    DEADLINE_UNKNOWN = "K11.ABSTAIN.DEADLINE_UNKNOWN"
    PACK_INVALID = "K11.ABSTAIN.PACK_INVALID"


class Record(BaseModel):  # type: ignore[explicit-any]
    model_config = ConfigDict(frozen=True, extra="forbid")


class PermitRule(Record):  # type: ignore[explicit-any]
    rule_id: Text
    permit_type: Text
    issuer: Text
    processing_time: int
    pessimistic_time: int
    prerequisites: tuple[Text, ...] = ()
    not_parallel_with: tuple[Text, ...] = ()
    label: Text = "DERIVED"


class PermitProcessPack(Record):  # type: ignore[explicit-any]
    pack_id: Text
    version: Text
    label: Text = "SYNTHETIC"
    valid_from: date
    valid_until: date
    rules: tuple[PermitRule, ...] = ()

    def rule_for(self, permit_type: str) -> PermitRule | None:
        for r in self.rules:
            if r.permit_type == permit_type:
                return r
        return None


class OpenPermit(Record):  # type: ignore[explicit-any]
    permit_type: Text
    rule_id: Text


class CaseFacts(Record):  # type: ignore[explicit-any]
    tenant_id: Text
    case_id: Text
    open_permits: tuple[OpenPermit, ...] = ()
    deadline: date | None = None
    evaluation_time: str = ""
    applicant_capacity: int = 3
    other_open_schedules: int = 0
    k02_evaluated: bool = True
    synthetic: bool = False


@dataclass(frozen=True, slots=True)
class ScheduledTask:
    permit_type: str
    rule_id: str
    start_day: int
    finish_day: int
    slack: int


@dataclass(frozen=True, slots=True)
class ScheduleResult:
    tasks: tuple[ScheduledTask, ...]
    last_completion: int
    sum_completions: int
    baseline_last: int
    status: str


class PermitSchedule(BaseModel):  # type: ignore[explicit-any]
    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Status
    tasks: tuple[dict[str, object], ...] = ()
    critical_path: tuple[str, ...] = ()
    baseline: dict[str, object] | None = None
    relaxation_set: tuple[dict[str, object], ...] = ()
    pack_id: str | None = None
    pack_version: str | None = None
    pack_label: str | None = None
    synthetic: bool = False
    evaluation_time: str = ""
    not_scheduled: tuple[dict[str, object], ...] = ()

    @property
    def outcome(self) -> Status:
        return self.status


def _detect_cycle(rules: tuple[PermitRule, ...]) -> bool:
    """Check for cycles in the prerequisite graph."""
    graph: dict[str, list[str]] = {}
    for r in rules:
        graph.setdefault(r.permit_type, [])
        for prereq in r.prerequisites:
            graph.setdefault(prereq, [])
            graph[r.permit_type].append(prereq)
    visited: set[str] = set()
    stack: set[str] = set()

    def dfs(node: str) -> bool:
        if node in stack:
            return True
        if node in visited:
            return False
        visited.add(node)
        stack.add(node)
        for neighbor in graph.get(node, []):
            if dfs(neighbor):
                return True
        stack.discard(node)
        return False

    return any(dfs(node) for node in graph)


def _schedule_sequential(
    permits: list[OpenPermit],
    pack: PermitProcessPack,
    duration_key: str,
) -> tuple[int, int]:
    """Schedule sequentially and return (last_completion, sum)."""
    day = 0
    completions: list[int] = []
    for p in permits:
        rule = pack.rule_for(p.permit_type)
        if rule is None:
            continue
        dur = rule.processing_time if duration_key == "expected" else rule.pessimistic_time
        completions.append(day + dur)
        day += dur
    if not completions:
        return 0, 0
    return max(completions), sum(completions)


def _schedule_parallel(
    permits: list[OpenPermit],
    pack: PermitProcessPack,
    capacity: int,
    duration_key: str,
) -> ScheduleResult:
    """Schedule with parallel capacity and precedence."""
    # Topological sort by prerequisites
    remaining = list(permits)
    scheduled: list[ScheduledTask] = []
    current_day = 0
    in_progress: list[tuple[int, OpenPermit, PermitRule]] = []
    done_types: set[str] = set()

    while remaining or in_progress:
        # Start as many as capacity allows
        started_any = True
        while started_any:
            started_any = False
            for i, p in enumerate(remaining):
                rule = pack.rule_for(p.permit_type)
                if rule is None:
                    remaining.pop(i)
                    started_any = True
                    break
                # Check prerequisites
                prereqs_met = all(pr in done_types for pr in rule.prerequisites)
                if not prereqs_met:
                    continue
                # Check not-parallel constraints
                blocked = False
                for _ip_day, _ip_p, ip_rule in in_progress:
                    if rule.permit_type in ip_rule.not_parallel_with:
                        blocked = True
                        break
                    if ip_rule.permit_type in rule.not_parallel_with:
                        blocked = True
                        break
                if blocked:
                    continue
                if len(in_progress) >= capacity:
                    break
                dur = rule.processing_time if duration_key == "expected" else rule.pessimistic_time
                in_progress.append((current_day + dur, p, rule))
                remaining.pop(i)
                started_any = True
                break

        if not in_progress:
            if remaining:
                # Deadlock — treat as infeasible
                break
            break

        # Advance time to next completion
        next_finish = min(ip[0] for ip in in_progress)
        finished = [(i, ip) for i, ip in enumerate(in_progress) if ip[0] == next_finish]
        for _, (finish_day, p, rule) in finished:
            dur = rule.processing_time if duration_key == "expected" else rule.pessimistic_time
            start = next_finish - dur
            scheduled.append(
                ScheduledTask(
                    p.permit_type,
                    p.rule_id,
                    start,
                    finish_day,
                    0,
                )
            )
            done_types.add(p.permit_type)
        in_progress = [ip for i, ip in enumerate(in_progress) if ip[0] != next_finish]
        current_day = next_finish

    if not scheduled:
        return ScheduleResult((), 0, 0, 0, "INFEASIBLE")
    last = max(t.finish_day for t in scheduled)
    total = sum(t.finish_day for t in scheduled)
    return ScheduleResult(tuple(scheduled), last, total, last, "FEASIBLE")


def evaluate(
    facts: CaseFacts,
    pack: PermitProcessPack | None,
    at: datetime,
) -> PermitSchedule:
    """Evaluate the parallel permit schedule."""
    eval_date = at.date()

    if not facts.k02_evaluated:
        return PermitSchedule(
            status=Status.REQUIREMENTS_UNAVAILABLE,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
        )
    if not facts.open_permits:
        return PermitSchedule(
            status=Status.NO_OPEN_PERMITS,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
        )
    if pack is None:
        return PermitSchedule(
            status=Status.PROCESS_PACK_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
        )
    if pack.valid_from > eval_date or pack.valid_until < eval_date:
        return PermitSchedule(
            status=Status.PROCESS_PACK_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
        )
    if facts.deadline is None:
        return PermitSchedule(
            status=Status.DEADLINE_UNKNOWN,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
        )
    if _detect_cycle(pack.rules):
        return PermitSchedule(
            status=Status.PACK_INVALID,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
            pack_id=pack.pack_id,
            pack_version=pack.version,
            pack_label=pack.label,
        )

    permits = list(facts.open_permits)
    capacity = max(1, facts.applicant_capacity - facts.other_open_schedules)

    # Schedule with expected durations
    expected = _schedule_parallel(permits, pack, capacity, "expected")
    # Schedule with pessimistic durations
    pessimistic = _schedule_parallel(permits, pack, capacity, "pessimistic")
    # Baseline (sequential)
    base_last, base_sum = _schedule_sequential(permits, pack, "expected")

    # Check deadline
    deadline_days = (facts.deadline - eval_date).days
    is_indicative = pack.label not in ("DERIVED", "OFFICIAL")

    if expected.last_completion > deadline_days:
        # Infeasible
        return PermitSchedule(
            status=Status.DEADLINE_INFEASIBLE,
            relaxation_set=(
                {"kind": "deadline", "current": deadline_days, "needed": expected.last_completion},
            ),
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
            pack_id=pack.pack_id,
            pack_version=pack.version,
            pack_label=pack.label,
        )

    if pessimistic.last_completion > deadline_days:
        status = Status.AT_RISK
    elif is_indicative:
        status = Status.INDICATIVE
    else:
        status = Status.PROVIDED

    tasks = tuple(
        {
            "permit_type": t.permit_type,
            "rule_id": t.rule_id,
            "start_day": t.start_day,
            "finish_day": t.finish_day,
            "slack": t.slack,
        }
        for t in sorted(expected.tasks, key=lambda x: x.permit_type)
    )

    critical_path = tuple(
        t.permit_type for t in sorted(expected.tasks, key=lambda x: x.finish_day, reverse=True)
    )[:1]

    return PermitSchedule(
        status=status,
        tasks=tasks,
        critical_path=critical_path,
        baseline={"last_completion": base_last, "sum": base_sum},
        synthetic=facts.synthetic,
        evaluation_time=at.isoformat(),
        pack_id=pack.pack_id,
        pack_version=pack.version,
        pack_label=pack.label,
    )
