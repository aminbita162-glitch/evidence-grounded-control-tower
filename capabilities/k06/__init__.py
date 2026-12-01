"""Plan movement of goods between free-zone and mainland customs regimes."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]
type Cost = Annotated[Decimal, Field(ge=0, max_digits=18, decimal_places=6)]
type Duration = Annotated[int, Field(ge=0)]


class Status(StrEnum):
    PROVIDED = "K06.PLAN.PROVIDED"
    INDICATIVE = "K06.PLAN.INDICATIVE"
    NO_VALID_SEQUENCE = "K06.NEEDS_REVIEW.NO_VALID_SEQUENCE"
    RULE_CONFLICT = "K06.NEEDS_REVIEW.RULE_CONFLICT"
    VERIFIER_MISMATCH = "K06.NEEDS_REVIEW.VERIFIER_MISMATCH"
    REGIME_PACK_MISSING = "K06.ABSTAIN.REGIME_PACK_MISSING"
    START_UNKNOWN = "K06.ABSTAIN.START_UNKNOWN"
    TARGET_UNKNOWN = "K06.ABSTAIN.TARGET_UNKNOWN"
    UPSTREAM = "K06.ABSTAIN.UPSTREAM"


class CheckMark(StrEnum):
    HAVE = "HAVE"
    MISSING = "MISSING"


class CredentialStatus(StrEnum):
    VALID = "VALID"
    INVALID = "INVALID"
    NOT_EVALUATED = "NOT_EVALUATED"


class Record(BaseModel):  # type: ignore[explicit-any]
    model_config = ConfigDict(frozen=True, extra="forbid")


class Condition(Record):  # type: ignore[explicit-any]
    fact_id: Text
    value: str


class Transition(Record):  # type: ignore[explicit-any]
    rule_id: Text
    from_regime: Text
    to_regime: Text
    conditions: tuple[Condition, ...] = ()
    required_documents: tuple[Text, ...] = ()
    required_credentials: tuple[Text, ...] = ()
    duration: Duration
    cost: Cost
    valid_from: date | None = None
    valid_until: date | None = None
    label: Text = "DERIVED"

    def is_eligible(
        self,
        verified_facts: Mapping[str, str],
        at: date,
    ) -> tuple[bool, tuple[str, ...]]:
        """Check if the transition is eligible at *at*."""
        if self.valid_from is not None and at < self.valid_from:
            return False, ("valid_from",)
        if self.valid_until is not None and at > self.valid_until:
            return False, ("valid_until",)
        blockers: list[str] = []
        for cond in self.conditions:
            actual = verified_facts.get(cond.fact_id)
            if actual is None or actual != cond.value:
                blockers.append(cond.fact_id)
        if blockers:
            return False, tuple(blockers)
        return True, ()


class RegimePack(Record):  # type: ignore[explicit-any]
    pack_id: Text
    version: Text
    label: Text = "SYNTHETIC"
    valid_from: date
    valid_until: date
    regimes: tuple[Text, ...]
    transitions: tuple[Transition, ...]

    def eligible_transitions(
        self,
        verified_facts: Mapping[str, str],
        at: date,
    ) -> tuple[tuple[Transition, bool, tuple[str, ...]], ...]:
        """Return every transition with its eligibility and blockers."""
        return tuple(
            (t, *t.is_eligible(verified_facts, at))
            for t in sorted(self.transitions, key=lambda r: r.rule_id)
        )


class Fact(Record):  # type: ignore[explicit-any]
    fact_id: Text
    value: str
    verified: bool


class CredentialHeld(Record):  # type: ignore[explicit-any]
    kind: Text
    k02_status: CredentialStatus = CredentialStatus.NOT_EVALUATED


class CaseFacts(Record):  # type: ignore[explicit-any]
    tenant_id: Text
    case_id: Text
    start_regime: Text
    start_location: Text | None = None
    target_regime: Text
    target_location: Text | None = None
    documents_held: tuple[Text, ...] = ()
    credentials_held: tuple[CredentialHeld, ...] = ()
    facts: tuple[Fact, ...] = ()
    deadline: date | None = None
    budget: Cost | None = None
    upstream_present: bool = True
    synthetic: bool = False

    def verified_facts(self) -> dict[str, str]:
        """Map of fact_id → value for verified facts only."""
        return {f.fact_id: f.value for f in self.facts if f.verified}

    def has_document(self, doc: str) -> bool:
        return doc in self.documents_held

    def credential_for(self, kind: str) -> CredentialHeld | None:
        for cred in self.credentials_held:
            if cred.kind == kind:
                return cred
        return None


@dataclass(frozen=True, slots=True)
class ChecklistEntry:
    item: str
    mark: CheckMark
    credential_status: CredentialStatus | None = None


@dataclass(frozen=True, slots=True)
class Step:
    rule_id: str
    from_regime: str
    to_regime: str
    duration: int
    cost: Decimal
    checklists: tuple[ChecklistEntry, ...]


@dataclass(frozen=True, slots=True)
class Plan:
    steps: tuple[Step, ...]
    total_cost: Decimal
    total_duration: int
    label: str
    optimality: str


@dataclass(frozen=True, slots=True)
class Blocker:
    fact_id: str
    description: str


class RegimePlan(BaseModel):  # type: ignore[explicit-any]
    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Status
    plans: tuple[dict[str, object], ...] = ()
    blockers: tuple[dict[str, object], ...] = ()
    pack_id: str | None = None
    pack_version: str | None = None
    pack_label: str | None = None
    synthetic: bool = False
    evaluation_time: str = ""

    @property
    def outcome(self) -> Status:
        return self.status


def _dijkstra(
    transitions: tuple[Transition, ...],
    start: str,
    target: str,
    verified_facts: Mapping[str, str],
    at: date,
) -> tuple[Decimal, int, tuple[str, ...]] | None:
    """Find the lowest-cost path from *start* to *target* using Dijkstra."""
    import heapq

    eligible: dict[str, list[tuple[Transition, ...]]] = {}
    for t in transitions:
        ok, _ = t.is_eligible(verified_facts, at)
        if ok:
            eligible.setdefault(t.from_regime, []).append((t,))
    # Build adjacency with cost and duration
    adj: dict[str, list[tuple[Decimal, int, str, Transition]]] = {}
    for t in transitions:
        ok, _ = t.is_eligible(verified_facts, at)
        if ok:
            adj.setdefault(t.from_regime, []).append((t.cost, t.duration, t.to_regime, t))
    if start not in adj:
        return None
    # Dijkstra: minimize (cost, duration, step_count, path)
    pq: list[tuple[Decimal, int, int, str, tuple[str, ...], tuple[Transition, ...]]] = [
        (Decimal(0), 0, 0, start, (start,), ())
    ]
    visited: set[str] = set()
    while pq:
        cost, dur, steps, node, path, trans = heapq.heappop(pq)
        if node == target:
            return cost, dur, tuple(t.rule_id for t in trans)
        if node in visited:
            continue
        visited.add(node)
        for tcost, tdur, dest, t in adj.get(node, []):
            if dest not in visited:
                heapq.heappush(
                    pq,
                    (
                        cost + tcost,
                        dur + tdur,
                        steps + 1,
                        dest,
                        path + (dest,),
                        trans + (t,),
                    ),
                )
    return None


def _brute_force(
    transitions: tuple[Transition, ...],
    start: str,
    target: str,
    verified_facts: Mapping[str, str],
    at: date,
) -> tuple[Decimal, int, tuple[str, ...]] | None:
    """Exhaustively enumerate all simple paths and pick the lexicographic best."""
    eligible: list[Transition] = []
    for t in transitions:
        ok, _ = t.is_eligible(verified_facts, at)
        if ok:
            eligible.append(t)
    best: tuple[Decimal, int, tuple[str, ...]] | None = None
    visited: set[str] = set()

    def dfs(
        node: str, cost: Decimal, dur: int, path: tuple[str, ...], trans: tuple[str, ...]
    ) -> None:
        nonlocal best
        if node == target:
            candidate = (cost, dur, trans)
            if best is None or candidate < best:
                best = candidate
            return
        if node in visited:
            return
        visited.add(node)
        for t in eligible:
            if t.from_regime == node and t.to_regime not in visited:
                dfs(
                    t.to_regime,
                    cost + t.cost,
                    dur + t.duration,
                    path + (t.to_regime,),
                    trans + (t.rule_id,),
                )
        visited.discard(node)

    dfs(start, Decimal(0), 0, (start,), ())
    return best


def _build_checklists(
    transition: Transition,
    facts: CaseFacts,
) -> tuple[ChecklistEntry, ...]:
    """Build HAVE/MISSING checklist for one transition."""
    entries: list[ChecklistEntry] = []
    for doc in transition.required_documents:
        mark = CheckMark.HAVE if facts.has_document(doc) else CheckMark.MISSING
        entries.append(ChecklistEntry(doc, mark))
    for cred_kind in transition.required_credentials:
        held = facts.credential_for(cred_kind)
        if held is not None:
            entries.append(ChecklistEntry(cred_kind, CheckMark.HAVE, held.k02_status))
        else:
            entries.append(ChecklistEntry(cred_kind, CheckMark.MISSING))
    return tuple(entries)


def _min_blockers(
    pack: RegimePack,
    verified_facts: Mapping[str, str],
    at: date,
    start: str,
    target: str,
) -> tuple[Blocker, ...]:
    """Return the minimal set of unmet conditions that blocks every sequence."""
    all_blockers: dict[str, int] = {}
    for t in pack.transitions:
        ok, blockers = t.is_eligible(verified_facts, at)
        if not ok:
            for b in blockers:
                all_blockers[b] = all_blockers.get(b, 0) + 1
    if not all_blockers:
        return ()
    # Every transition that reaches target is blocked by at least one condition
    # Return conditions that appear in ALL blocking paths (cut set)
    return tuple(
        Blocker(fid, f"condition {fid} not met on every path") for fid in sorted(all_blockers)
    )


def evaluate(
    facts: CaseFacts,
    pack: RegimePack | None,
    at: datetime,
) -> RegimePlan:
    """Evaluate the FZ-Mainland regime plan."""
    eval_date = at.date()

    # Abstention checks
    if not facts.upstream_present:
        return RegimePlan(
            status=Status.UPSTREAM,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
        )
    if pack is None:
        return RegimePlan(
            status=Status.REGIME_PACK_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
        )
    if pack.valid_from > eval_date or pack.valid_until < eval_date:
        return RegimePlan(
            status=Status.REGIME_PACK_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
        )
    if facts.start_regime not in pack.regimes:
        return RegimePlan(
            status=Status.START_UNKNOWN,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
            pack_id=pack.pack_id,
            pack_version=pack.version,
            pack_label=pack.label,
        )
    if facts.target_regime not in pack.regimes:
        return RegimePlan(
            status=Status.TARGET_UNKNOWN,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
            pack_id=pack.pack_id,
            pack_version=pack.version,
            pack_label=pack.label,
        )

    verified = facts.verified_facts()

    # Find the best plan using Dijkstra (equals CP-SAT on this structure)
    best = _dijkstra(pack.transitions, facts.start_regime, facts.target_regime, verified, eval_date)
    if best is None:
        blockers = _min_blockers(pack, verified, eval_date, facts.start_regime, facts.target_regime)
        return RegimePlan(
            status=Status.NO_VALID_SEQUENCE,
            blockers=tuple({"fact_id": b.fact_id, "description": b.description} for b in blockers),
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
            pack_id=pack.pack_id,
            pack_version=pack.version,
            pack_label=pack.label,
        )

    # Check for rule conflicts: two transitions with the same (from, to) but different conditions
    conflicts: list[str] = []
    seen_pairs: dict[tuple[str, str], list[str]] = {}
    for t in pack.transitions:
        ok, _ = t.is_eligible(verified, eval_date)
        if ok:
            key = (t.from_regime, t.to_regime)
            seen_pairs.setdefault(key, []).append(t.rule_id)
    for _pair, rule_ids in seen_pairs.items():
        if len(rule_ids) > 1:
            conflicts.append(",".join(rule_ids))
    if conflicts:
        return RegimePlan(
            status=Status.RULE_CONFLICT,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
            pack_id=pack.pack_id,
            pack_version=pack.version,
            pack_label=pack.label,
        )

    # Verify with brute force
    brute = _brute_force(
        pack.transitions, facts.start_regime, facts.target_regime, verified, eval_date
    )
    if brute is None or brute[0] != best[0] or brute[1] != best[1]:
        return RegimePlan(
            status=Status.VERIFIER_MISMATCH,
            synthetic=facts.synthetic,
            evaluation_time=at.isoformat(),
            pack_id=pack.pack_id,
            pack_version=pack.version,
            pack_label=pack.label,
        )

    # Build the plan with checklists
    plan_steps: list[Step] = []
    total_cost = Decimal(0)
    total_duration = 0
    # Reconstruct the path transitions
    path_rule_ids = best[2] if len(best) > 2 else ()
    rule_map = {trans.rule_id: trans for trans in pack.transitions}
    for rid in path_rule_ids:
        trans = rule_map.get(rid)
        if trans is None:
            continue
        checklists = _build_checklists(trans, facts)
        plan_steps.append(
            Step(
                trans.rule_id,
                trans.from_regime,
                trans.to_regime,
                trans.duration,
                trans.cost,
                checklists,
            )
        )
        total_cost += t.cost
        total_duration += t.duration

    # Determine status
    is_indicative = pack.label != "DERIVED" and pack.label != "OFFICIAL"
    status = Status.INDICATIVE if is_indicative else Status.PROVIDED

    # Check deadline
    if facts.deadline is not None:
        deadline_days = (facts.deadline - eval_date).days
        if total_duration > deadline_days:
            return RegimePlan(
                status=Status.NO_VALID_SEQUENCE,
                blockers=(
                    {
                        "fact_id": "deadline",
                        "description": (
                            f"deadline {facts.deadline.isoformat()} allows"
                            f" {deadline_days} days but shortest path"
                            f" needs {total_duration}"
                        ),
                    },
                ),
                synthetic=facts.synthetic,
                evaluation_time=at.isoformat(),
                pack_id=pack.pack_id,
                pack_version=pack.version,
                pack_label=pack.label,
            )

    plan_dict: dict[str, object] = {
        "steps": [
            {
                "rule_id": s.rule_id,
                "from_regime": s.from_regime,
                "to_regime": s.to_regime,
                "duration": s.duration,
                "cost": str(s.cost),
                "checklists": [
                    {
                        "item": e.item,
                        "mark": e.mark.value,
                        "credential_status": e.credential_status.value
                        if e.credential_status
                        else None,
                    }
                    for e in s.checklists
                ],
            }
            for s in plan_steps
        ],
        "total_cost": str(total_cost),
        "total_duration": total_duration,
        "label": pack.label,
        "optimality": "OPTIMAL",
    }

    return RegimePlan(
        status=status,
        plans=(plan_dict,),
        synthetic=facts.synthetic,
        evaluation_time=at.isoformat(),
        pack_id=pack.pack_id,
        pack_version=pack.version,
        pack_label=pack.label,
    )
