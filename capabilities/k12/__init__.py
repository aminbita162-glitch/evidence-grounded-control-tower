"""K12 — Essential-Goods Priority Advisor (P23-T05, P23-T06).

Identify cases whose goods are essential or time-critical under the recorded
priority rules, propose a priority class with its evidence, and list the
handling actions the rules allow.  K12 is deterministic (class D) and never
grants priority without a reviewer's Approval.

Spec: Part 5 <<P5-K12>>; P23-T05, P23-T06.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

__all__ = [
    "ActionItem",
    "CaseFacts",
    "GoodsFact",
    "K13Outcome",
    "MarginResult",
    "PriorityAdvice",
    "PriorityClass",
    "Reason",
    "evaluate",
    "evaluate_from_facts",
]

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]


class Reason(StrEnum):
    """K12 status codes (Part 5 §5.K12 T6)."""

    ADVICE_CLASS_PROPOSED = "K12.ADVICE.CLASS_PROPOSED"
    ADVICE_STANDARD = "K12.ADVICE.STANDARD"
    ADVICE_CONSTRAINED = "K12.ADVICE.CONSTRAINED"
    NEEDS_REVIEW_CLASS_UNCLEAR = "K12.NEEDS_REVIEW.CLASS_UNCLEAR"
    NEEDS_REVIEW_RULE_CONFLICT = "K12.NEEDS_REVIEW.RULE_CONFLICT"
    ABSTAIN_CLASSIFICATION_MISSING = "K12.ABSTAIN.CLASSIFICATION_MISSING"
    ABSTAIN_RULE_PACK_MISSING = "K12.ABSTAIN.RULE_PACK_MISSING"
    ABSTAIN_UPSTREAM = "K12.ABSTAIN.UPSTREAM"


class PriorityClass(StrEnum):
    """Priority classes in order of severity."""

    CRITICAL = "CRITICAL"
    TIME_SENSITIVE = "TIME_SENSITIVE"
    STANDARD = "STANDARD"


class Record(BaseModel):  # type: ignore[explicit-any]
    """Base frozen record."""

    model_config = ConfigDict(frozen=True, extra="forbid")


class GoodsFact(Record):  # type: ignore[explicit-any]
    """VERIFIED goods facts for one line item."""

    goods_description: str = ""
    classification_code: str = ""
    shelf_life_remaining: int | None = None
    temperature_requirement: str = ""
    hazard_designation: str = ""
    perishable_designation: str = ""
    essential_designation: str = ""
    essential_reference: str = ""


class K13Outcome(Record):  # type: ignore[explicit-any]
    """K13 outcome for the case."""

    outcome: str = "ALLOW"
    reason_code: str = "K13.OK.NOT_APPLICABLE"


class CaseFacts(Record):  # type: ignore[explicit-any]
    """Typed input for K12."""

    tenant_id: Text
    case_id: Text
    goods: tuple[GoodsFact, ...] = ()
    k13_outcome: K13Outcome | None = None
    planned_release_time: int | None = None
    shelf_life_remaining: int | None = None
    f03_free_time_expiry: int | None = None
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"
    upstream_present: bool = True


@dataclass(frozen=True, slots=True)
class ActionItem:
    """One handling action with prerequisite status."""

    action: str
    prerequisite_met: bool
    blocked_by: str | None = None


@dataclass(frozen=True, slots=True)
class MarginResult:
    """Time margin calculation."""

    margin: int | None
    shelf_life: int | None
    release_time: int | None
    flag: str  # "below_20_percent", "unknown", "ok"
    percentage: float | None = None


class PriorityAdvice(BaseModel):  # type: ignore[explicit-any]
    """K12 output (Part 5 §5.K12 T5)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Reason
    proposed_class: str = ""
    margin: dict[str, object] = {}
    actions: tuple[dict[str, object], ...] = ()
    k13_constraint: dict[str, object] = {}
    citations: tuple[dict[str, object], ...] = ()
    synthetic: bool = False
    evaluation_time: str = ""
    label: str = "DERIVED"
    unblock_requirements: tuple[dict[str, object], ...] = ()

    @property
    def outcome(self) -> Reason:
        return self.status


def _classify(
    goods: tuple[GoodsFact, ...],
    rule_pack: dict[str, object] | None,
) -> tuple[str, str]:
    """Classify the goods and return (class, reason).

    Returns (class, reason) where class is one of CRITICAL, TIME_SENSITIVE,
    STANDARD, or "" and reason is the review reason if unclear.
    """
    if not goods:
        return ("", "ABSTAIN_CLASSIFICATION_MISSING")

    best_class = PriorityClass.STANDARD
    for g in goods:
        if g.essential_designation and g.essential_reference:
            return ("CRITICAL", "")
        if g.classification_code and rule_pack is not None:
            critical_ranges = rule_pack.get("critical_ranges", [])
            if isinstance(critical_ranges, list):
                for cr in critical_ranges:
                    if (
                        isinstance(cr, dict)
                        and cr.get("prefix")
                        and g.classification_code.startswith(str(cr["prefix"]))
                    ):
                        return ("CRITICAL", "")
            time_sensitive_ranges = rule_pack.get("time_sensitive_ranges", [])
            if isinstance(time_sensitive_ranges, list):
                for tr in time_sensitive_ranges:
                    if (
                        isinstance(tr, dict)
                        and tr.get("prefix")
                        and g.classification_code.startswith(str(tr["prefix"]))
                        and best_class != PriorityClass.CRITICAL
                    ):
                        best_class = PriorityClass.TIME_SENSITIVE
        if g.perishable_designation and best_class != PriorityClass.CRITICAL:
            best_class = PriorityClass.TIME_SENSITIVE
        if (
            g.temperature_requirement
            and g.classification_code
            and best_class != PriorityClass.CRITICAL
        ):
            best_class = PriorityClass.TIME_SENSITIVE
        if (
            g.goods_description
            and not g.classification_code
            and g.goods_description.lower() in ("medicine", "medical supplies", "vaccine")
        ):
            return ("", "CLASS_UNCLEAR")

    return (best_class.value, "")


def _compute_margin(
    shelf_life: int | None,
    release_time: int | None,
) -> MarginResult:
    """Compute the time margin and flag."""
    if shelf_life is None or release_time is None:
        return MarginResult(
            margin=None,
            shelf_life=shelf_life,
            release_time=release_time,
            flag="unknown",
            percentage=None,
        )
    margin = shelf_life - release_time
    if shelf_life <= 0:
        return MarginResult(
            margin=margin,
            shelf_life=shelf_life,
            release_time=release_time,
            flag="ok",
            percentage=None,
        )
    pct = float(margin) / float(shelf_life) * 100.0
    if margin < shelf_life * 20 // 100:
        return MarginResult(
            margin=margin,
            shelf_life=shelf_life,
            release_time=release_time,
            flag="below_20_percent",
            percentage=round(pct, 2),
        )
    return MarginResult(
        margin=margin,
        shelf_life=shelf_life,
        release_time=release_time,
        flag="ok",
        percentage=round(pct, 2),
    )


def _actions_for_class(
    cls: str,
    k13: K13Outcome | None,
) -> list[ActionItem]:
    """Generate handling actions for a priority class."""
    actions: list[ActionItem] = []
    if cls == "CRITICAL":
        actions.append(ActionItem("request_priority_handling", True))
        actions.append(ActionItem("power_supply_for_refrigerated_units", True))
    elif cls == "TIME_SENSITIVE":
        actions.append(ActionItem("request_priority_handling", True))
    else:
        actions.append(ActionItem("standard_handling", True))

    k13_blocks = k13 is not None and k13.outcome in ("HOLD", "ESCALATE", "ABSTAIN")
    if k13_blocks:
        for a in actions:
            if a.action in ("request_priority_handling", "power_supply_for_refrigerated_units"):
                actions[actions.index(a)] = ActionItem(
                    a.action, False, f"K13.{k13.outcome}" if k13 else None
                )

    return actions


def evaluate_from_facts(
    facts: CaseFacts,
    rule_pack: dict[str, object] | None = None,
) -> PriorityAdvice:
    """Evaluate K12 and return the advice.

    Args:
        facts: Typed K12 input facts.
        rule_pack: Optional Priority Rule Pack (loaded from the pack file).

    Returns:
        PriorityAdvice with the proposed class, margin, actions, and K13 constraint.
    """
    if not facts.upstream_present:
        return PriorityAdvice(
            status=Reason.ABSTAIN_UPSTREAM,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
            unblock_requirements=(
                {"kind": "FACT", "name": "F01_canonical_goods", "reasons": ["upstream missing"]},
            ),
        )

    if rule_pack is None:
        return PriorityAdvice(
            status=Reason.ABSTAIN_RULE_PACK_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
            unblock_requirements=(
                {"kind": "PACK", "name": "priority_rule_pack", "reasons": ["no valid pack"]},
            ),
        )

    if not facts.goods and not any(g.classification_code for g in facts.goods):
        return PriorityAdvice(
            status=Reason.ABSTAIN_CLASSIFICATION_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
            unblock_requirements=(
                {
                    "kind": "FACT",
                    "name": "classification_code",
                    "reasons": ["no canonical classification"],
                },
            ),
        )

    cls, reason = _classify(facts.goods, rule_pack)

    if reason == "CLASS_UNCLEAR":
        return PriorityAdvice(
            status=Reason.NEEDS_REVIEW_CLASS_UNCLEAR,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if reason == "ABSTAIN_CLASSIFICATION_MISSING":
        return PriorityAdvice(
            status=Reason.ABSTAIN_CLASSIFICATION_MISSING,
            synthetic=facts.synthetic,
            evaluation_time=facts.evaluation_time,
            label=facts.label,
        )

    if not cls:
        cls = PriorityClass.STANDARD.value

    margin = _compute_margin(facts.shelf_life_remaining, facts.planned_release_time)
    actions = _actions_for_class(cls, facts.k13_outcome)

    k13_blocks = facts.k13_outcome is not None and facts.k13_outcome.outcome in (
        "HOLD",
        "ESCALATE",
        "ABSTAIN",
    )
    k13_na = (
        facts.k13_outcome is not None and facts.k13_outcome.reason_code == "K13.OK.NOT_APPLICABLE"
    )

    if k13_blocks:
        status = Reason.ADVICE_CONSTRAINED
    elif cls in ("CRITICAL", "TIME_SENSITIVE"):
        status = Reason.ADVICE_CLASS_PROPOSED
    else:
        status = Reason.ADVICE_STANDARD

    unblock: list[dict[str, object]] = []
    if not facts.goods:
        unblock.append({"kind": "FACT", "name": "goods_facts", "reasons": ["no goods facts"]})

    return PriorityAdvice(
        status=status,
        proposed_class=cls,
        margin={
            "margin": margin.margin,
            "shelf_life": margin.shelf_life,
            "release_time": margin.release_time,
            "flag": margin.flag,
            "percentage": margin.percentage,
        },
        actions=tuple(
            {
                "action": a.action,
                "prerequisite_met": a.prerequisite_met,
                "blocked_by": a.blocked_by,
            }
            for a in actions
        ),
        k13_constraint={
            "blocks": k13_blocks,
            "not_applicable": k13_na,
            "outcome": facts.k13_outcome.outcome if facts.k13_outcome else None,
            "reason_code": facts.k13_outcome.reason_code if facts.k13_outcome else None,
        },
        citations=tuple(
            {"rule": "priority_rule_pack", "goods_index": str(i)} for i, g in enumerate(facts.goods)
        ),
        synthetic=facts.synthetic,
        evaluation_time=facts.evaluation_time,
        label=facts.label,
        unblock_requirements=tuple(unblock),
    )


def evaluate(
    goods: tuple[GoodsFact, ...],
    *,
    k13_outcome: K13Outcome | None = None,
    planned_release_time: int | None = None,
    shelf_life_remaining: int | None = None,
    rule_pack: dict[str, object] | None = None,
    synthetic: bool = False,
    label: str = "DERIVED",
) -> PriorityAdvice:
    """Evaluate K12 from raw inputs."""
    facts = CaseFacts(
        tenant_id="synthetic",
        case_id="synthetic",
        goods=goods,
        k13_outcome=k13_outcome,
        planned_release_time=planned_release_time,
        shelf_life_remaining=shelf_life_remaining,
        synthetic=synthetic,
        label=label,
    )
    return evaluate_from_facts(facts, rule_pack)
