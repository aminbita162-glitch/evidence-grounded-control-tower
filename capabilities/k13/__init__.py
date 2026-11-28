"""Evaluate bonded and transit movement conditions against recorded rules."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from enum import StrEnum
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from kernel.lib.calctrace import (
    Calculation,
    DecimalSettings,
    Formula,
    Operand,
    Operation,
    calculate,
)
from kernel.lib.money import Money
from kernel.lib.text import comparison_form
from kernel.types.decision import DecisionValue
from kernel.types.label import LABELS, is_allow_eligible

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]
type Amount = Annotated[Decimal, Field(ge=0, max_digits=24, decimal_places=12)]
type Currency = Annotated[str, StringConstraints(pattern=r"^[A-Z]{3}$")]
type Code = Annotated[str, StringConstraints(pattern=r"^[0-9]{2,12}$")]
type CheckResult = tuple[str, Reason, tuple[str, ...]]


class Reason(StrEnum):
    MET = "K13.OK.CONDITIONS_MET"
    NOT_APPLICABLE = "K13.OK.NOT_APPLICABLE"
    DOCUMENT = "K13.DOC.REQUIRED_MISSING"
    PAIR = "K13.ROUTE.PAIR_NOT_PERMITTED"
    POINT = "K13.ROUTE.POINT_NOT_PERMITTED"
    GOODS = "K13.GOODS.NOT_PERMITTED"
    TIME = "K13.TIME.LIMIT_EXCEEDED"
    AMOUNT = "K13.GUARANTEE.AMOUNT_INSUFFICIENT"
    PERIOD = "K13.GUARANTEE.NOT_VALID_FOR_PERIOD"
    SCOPE = "K13.GUARANTEE.SCOPE_MISSING"
    CURRENCY = "K13.GUARANTEE.CURRENCY_REVIEW"
    SEALS = "K13.SEAL.MISMATCH"
    STORAGE = "K13.BOND.PERIOD_EXCEEDED"
    EXIT = "K13.BOND.EXIT_NOT_PERMITTED"
    AUTH = "K13.AUTH.NUMBER_MISMATCH"
    CONFLICT = "K13.RULE.CONFLICT"
    PACK = "K13.ABSTAIN.RULES_UNAVAILABLE"
    MOVEMENT = "K13.ABSTAIN.MOVEMENT_UNKNOWN"
    PRECISION = "K13.ABSTAIN.TIME_PRECISION"
    FACT = "K13.ABSTAIN.FACT_NOT_VERIFIED"
    UPSTREAM = "K13.ABSTAIN.UPSTREAM"
    LABEL = "K13.ABSTAIN.LABEL_INSUFFICIENT"

    @property
    def decision(self) -> DecisionValue:
        if self in {Reason.MET, Reason.NOT_APPLICABLE}:
            return DecisionValue.ALLOW
        if self in {Reason.CURRENCY, Reason.CONFLICT}:
            return DecisionValue.ESCALATE
        if self == Reason.DOCUMENT or self.value.startswith("K13.ABSTAIN."):
            return DecisionValue.ABSTAIN
        return DecisionValue.HOLD


class Movement(StrEnum):
    NONE = "NONE"
    TRANSIT = "TRANSIT"
    BONDED_STORAGE = "BONDED_STORAGE"
    BONDED_EXIT = "BONDED_EXIT"


class TimeUnit(StrEnum):
    HOURS = "HOURS"
    DAYS = "DAYS"


class FieldKey(StrEnum):
    ORIGIN = "origin"
    DESTINATION = "destination"
    ROUTE_POINTS = "route_points"
    CARRIER = "carrier"
    CARRIER_AUTHORIZATION = "carrier_authorization"
    DEPARTURE = "departure"
    ARRIVAL = "arrival"
    DOCUMENT_SEALS = "document_seals"
    CONTAINER_SEALS = "container_seals"
    CONTAINERS = "containers"
    GOODS = "goods_codes"
    GUARANTEE = "guarantee"
    WAREHOUSE_HOLDER = "warehouse_holder"
    WAREHOUSE_AUTHORIZATION = "warehouse_authorization"
    EXIT = "planned_exit"


class DocumentKind(StrEnum):
    TRANSIT = "TRANSIT_DOCUMENT"
    GUARANTEE = "GUARANTEE_DOCUMENT"
    WAREHOUSE = "WAREHOUSE_AUTHORIZATION"
    TRANSPORT = "TRANSPORT_DOCUMENT"


class AuthorizationKind(StrEnum):
    CARRIER = "CARRIER"
    WAREHOUSE = "WAREHOUSE"


class Record(BaseModel):  # type: ignore[explicit-any]
    model_config = ConfigDict(frozen=True, extra="forbid")


class Milestone(Record):  # type: ignore[explicit-any]
    fact_id: Text
    day: date
    instant: datetime | None = None

    @model_validator(mode="after")
    def validate_instant(self) -> Self:
        if self.instant is not None and (
            self.instant.utcoffset() is None or self.instant.date() != self.day
        ):
            raise ValueError("milestone requires an offset and its effective local day")
        return self


class Document(Record):  # type: ignore[explicit-any]
    fact_id: Text
    kind: DocumentKind
    verified: bool


class Guarantee(Record):  # type: ignore[explicit-any]
    fact_id: Text
    number: Text
    amount: Amount
    currency: Currency
    valid_from: date
    valid_until: date
    guarantor: Text | None = None
    scope: Text | None = None

    @model_validator(mode="after")
    def validate_interval(self) -> Self:
        if self.valid_until < self.valid_from:
            raise ValueError("guarantee validity ends before it begins")
        return self


class MoneyFact(Record):  # type: ignore[explicit-any]
    key: Text
    fact_id: Text
    amount: Amount
    currency: Currency
    verified: bool
    label: Text

    @model_validator(mode="after")
    def validate_label(self) -> Self:
        if self.label not in LABELS:
            raise ValueError("invalid operand label")
        return self


class Authorization(Record):  # type: ignore[explicit-any]
    kind: AuthorizationKind
    fact_id: Text
    number: Text
    holder: Text
    verified: bool


class FormulaTerm(Record):  # type: ignore[explicit-any]
    key: Text
    factor: Amount


class GuaranteeFormula(Record):  # type: ignore[explicit-any]
    currency: Currency
    fixed: Amount
    terms: Annotated[tuple[FormulaTerm, ...], Field(max_length=16)] = ()
    buffer_days: Annotated[int, Field(ge=0, le=365)] = 0

    @model_validator(mode="after")
    def validate_terms(self) -> Self:
        if len({term.key for term in self.terms}) != len(self.terms):
            raise ValueError("duplicate guarantee formula operand")
        return self


class CodeRange(Record):  # type: ignore[explicit-any]
    start: Code
    end: Code

    @model_validator(mode="after")
    def validate_range(self) -> Self:
        if len(self.start) != len(self.end) or self.start > self.end:
            raise ValueError("invalid classification range")
        return self

    def contains(self, code: str) -> bool:
        candidate = code[: len(self.start)]
        return len(candidate) == len(self.start) and self.start <= candidate <= self.end


class TimeLimit(Record):  # type: ignore[explicit-any]
    amount: Annotated[int, Field(ge=0, le=365_000)]
    unit: TimeUnit

    def duration(self) -> timedelta:
        if self.unit == TimeUnit.HOURS:
            return timedelta(hours=self.amount)
        return timedelta(days=self.amount)


class MovementRule(Record):  # type: ignore[explicit-any]
    rule_id: Text
    movement: Movement
    label: Text
    required_documents: tuple[DocumentKind, ...] = ()
    required_fields: tuple[FieldKey, ...] = ()
    permitted_pairs: tuple[tuple[Text, Text], ...] = ()
    permitted_points: tuple[Text, ...] = ()
    prohibited_goods: tuple[CodeRange, ...] = ()
    time_limit: TimeLimit | None = None
    guarantee: GuaranteeFormula | None = None
    check_seals: bool = False
    reconcile_seal_count: bool = False
    storage_limit: TimeLimit | None = None
    permitted_exits: tuple[Movement, ...] = ()
    authorization: AuthorizationKind | None = None

    @model_validator(mode="after")
    def validate_rule(self) -> Self:
        if self.movement == Movement.NONE or self.label not in LABELS:
            raise ValueError("invalid applicable movement rule")
        if self.reconcile_seal_count and not self.check_seals:
            raise ValueError("seal count requires seal reconciliation")
        return self


class MovementPack(Record):  # type: ignore[explicit-any]
    pack_id: Text
    version: Text
    source_id: Text
    label: Text
    valid_from: date
    valid_until: date
    rules: tuple[MovementRule, ...]

    @model_validator(mode="after")
    def validate_pack(self) -> Self:
        if self.valid_until <= self.valid_from or self.label not in LABELS:
            raise ValueError("invalid movement pack")
        if len({rule.rule_id for rule in self.rules}) != len(self.rules):
            raise ValueError("duplicate movement rule identifier")
        return self


class CaseFacts(Record):  # type: ignore[explicit-any]
    upstream_present: bool
    movement: Movement | None = None
    movement_verified: bool = False
    movement_fact_id: Text | None = None
    documents: tuple[Document, ...] = ()
    origin: Text | None = None
    destination: Text | None = None
    route_points: tuple[Text, ...] | None = None
    carrier: Text | None = None
    carrier_authorization: Text | None = None
    departure: Milestone | None = None
    arrival: Milestone | None = None
    document_seals: tuple[Text, ...] | None = None
    container_seals: tuple[Text, ...] | None = None
    containers: tuple[Text, ...] | None = None
    goods_codes: tuple[Code, ...] | None = None
    guarantee: Guarantee | None = None
    warehouse_holder: Text | None = None
    warehouse_authorization: Text | None = None
    planned_exit: Movement | None = None
    operands: tuple[MoneyFact, ...] = ()
    authorizations: tuple[Authorization, ...] = ()
    unverified: tuple[FieldKey, ...] = ()
    citations: dict[FieldKey, tuple[Text, ...]] = Field(default_factory=dict)
    synthetic: bool = False

    @model_validator(mode="after")
    def validate_operands(self) -> Self:
        if len({row.key for row in self.operands}) != len(self.operands):
            raise ValueError("duplicate movement operand")
        return self

    def has(self, *keys: FieldKey) -> bool:
        return all(
            key not in self.unverified and getattr(self, key.value) is not None for key in keys
        )

    def cite(self, *keys: FieldKey) -> tuple[str, ...]:
        return tuple(sorted({ref for key in keys for ref in self.citations.get(key, ())}))


@dataclass(frozen=True, slots=True)
class Check:
    check: str
    reason: Reason
    fact_ids: tuple[str, ...]
    rule_id: str | None = None


@dataclass(frozen=True, slots=True)
class ComputationStep:
    operation: str
    reference: str
    operand: Decimal
    factor: Decimal | None
    contribution: Decimal
    subtotal: Decimal


@dataclass(frozen=True, slots=True)
class GuaranteeCheck:
    supplied: Decimal
    required: Decimal
    currency: str
    steps: tuple[ComputationStep, ...]
    trace_hash: str | None
    valid_from: date
    valid_until: date
    required_through: date


@dataclass(frozen=True, slots=True)
class MovementReport:
    decision: DecisionValue
    movement: Movement | None
    evaluated_at: datetime
    rule_version: str | None
    checks: tuple[Check, ...]
    reasons: tuple[Reason, ...]
    guarantee: GuaranteeCheck | None
    departure: Milestone | None
    arrival: Milestone | None
    synthetic: bool


def _eligible(label: str, synthetic: bool) -> bool:
    return is_allow_eligible(label) or synthetic and label == "SYNTHETIC"


def _duration(facts: CaseFacts, limit: TimeLimit) -> tuple[timedelta | None, Reason | None]:
    if (
        facts.departure is None
        or facts.arrival is None
        or not facts.has(FieldKey.DEPARTURE, FieldKey.ARRIVAL)
    ):
        return None, Reason.FACT
    departure, arrival = facts.departure, facts.arrival
    if departure.instant is not None and arrival.instant is not None:
        return arrival.instant.astimezone(UTC) - departure.instant.astimezone(UTC), None
    if limit.unit == TimeUnit.HOURS:
        return None, Reason.PRECISION
    return arrival.day - departure.day, None


def _time_check(facts: CaseFacts, limit: TimeLimit, failed: Reason) -> Reason:
    elapsed, blocker = _duration(facts, limit)
    if blocker is not None:
        return blocker
    return (
        failed if elapsed is None or not timedelta() <= elapsed <= limit.duration() else Reason.MET
    )


def _guarantee(
    facts: CaseFacts, rule: MovementRule, formula: GuaranteeFormula
) -> tuple[GuaranteeCheck | None, tuple[CheckResult, ...]]:
    guarantee, departure, arrival = facts.guarantee, facts.departure, facts.arrival
    if (
        guarantee is None
        or departure is None
        or arrival is None
        or not facts.has(FieldKey.GUARANTEE, FieldKey.DEPARTURE, FieldKey.ARRIVAL)
    ):
        return None, (("guarantee", Reason.FACT, facts.cite(FieldKey.GUARANTEE)),)
    refs = (guarantee.fact_id, departure.fact_id, arrival.fact_id)
    if arrival.day > date.max - timedelta(days=formula.buffer_days):
        return None, (("guarantee period", Reason.PERIOD, refs),)
    required_through = arrival.day + timedelta(days=formula.buffer_days)
    interval_ok = guarantee.valid_from <= departure.day <= required_through <= guarantee.valid_until
    checks: list[CheckResult] = [
        (
            "guarantee scope",
            Reason.MET if guarantee.guarantor and guarantee.scope else Reason.SCOPE,
            refs,
        ),
        ("guarantee period", Reason.MET if interval_ok else Reason.PERIOD, refs),
    ]
    inputs = {row.key: row for row in facts.operands}
    terms = [(term, inputs.get(term.key)) for term in formula.terms]
    missing = any(
        row is None or not row.verified or not _eligible(row.label, facts.synthetic)
        for _, row in terms
    )
    verified = tuple((term, row) for term, row in terms if row is not None and row.verified)
    amount_refs = (guarantee.fact_id, *(row.fact_id for _, row in verified))
    currency_mismatch = guarantee.currency != formula.currency or any(
        row.currency != formula.currency for _, row in verified
    )
    if missing:
        checks.append(("guarantee operands", Reason.FACT, amount_refs))
    if currency_mismatch:
        checks.append(("guarantee currency", Reason.CURRENCY, amount_refs))
    if missing or currency_mismatch:
        return None, tuple(checks)

    settings = DecimalSettings(precision=96, rounding=ROUND_HALF_EVEN)
    running: Operand | Calculation = Operand(
        rule.rule_id, formula.fixed, formula.currency, rule.label
    )
    steps = [
        ComputationStep("FIXED", rule.rule_id, formula.fixed, None, formula.fixed, formula.fixed)
    ]
    for index, (term, row) in enumerate(verified, 1):
        component = calculate(
            Formula(f"{rule.rule_id}-term-{index}", 1, Operation.MULTIPLY, rule.rule_id),
            settings,
            Operand(row.fact_id, row.amount, row.currency, row.label),
            Operand(f"{rule.rule_id}:{row.key}", term.factor, "ratio", rule.label),
            unit=formula.currency,
        )
        running = calculate(
            Formula(f"{rule.rule_id}-sum-{index}", 1, Operation.ADD, rule.rule_id),
            settings,
            running,
            component,
            unit=formula.currency,
        )
        steps.append(
            ComputationStep(
                "ADD_PRODUCT",
                row.fact_id,
                row.amount,
                term.factor,
                component.result.value,
                running.result.value,
            )
        )

    required = running.result.value if isinstance(running, Calculation) else running.value
    supplied_money, required_money = (
        Money(guarantee.amount, guarantee.currency),
        Money(required, formula.currency),
    )
    reason = Reason.MET if supplied_money.amount >= required_money.amount else Reason.AMOUNT
    return GuaranteeCheck(
        supplied_money.amount,
        required_money.amount,
        formula.currency,
        tuple(steps),
        running.digest() if isinstance(running, Calculation) else None,
        guarantee.valid_from,
        guarantee.valid_until,
        required_through,
    ), (*checks, ("guarantee amount", reason, amount_refs))


def _seals(facts: CaseFacts, require_count: bool) -> Reason:
    keys: tuple[FieldKey, ...] = (FieldKey.DOCUMENT_SEALS, FieldKey.CONTAINER_SEALS)
    if require_count:
        keys = (*keys, FieldKey.CONTAINERS)
    if not facts.has(*keys):
        return Reason.FACT
    declared, recorded, containers = (
        facts.document_seals or (),
        facts.container_seals or (),
        facts.containers or (),
    )
    left, right = set(declared), set(recorded)
    valid = (
        bool(left) and left == right and len(left) == len(declared) and len(right) == len(recorded)
    )
    counts = bool(containers) and len(left) == len(containers) == len(set(containers))
    return Reason.MET if valid and (not require_count or counts) else Reason.SEALS


def _authorization(facts: CaseFacts, kind: AuthorizationKind) -> tuple[Reason, tuple[str, ...]]:
    if kind == AuthorizationKind.CARRIER:
        number, holder = facts.carrier_authorization, facts.carrier
        keys = (FieldKey.CARRIER_AUTHORIZATION, FieldKey.CARRIER)
    else:
        number, holder = facts.warehouse_authorization, facts.warehouse_holder
        keys = (FieldKey.WAREHOUSE_AUTHORIZATION, FieldKey.WAREHOUSE_HOLDER)
    refs = facts.cite(*keys)
    if number is None or holder is None or not facts.has(*keys):
        return Reason.FACT, refs
    verified = tuple(row for row in facts.authorizations if row.verified and row.kind == kind)
    if not verified:
        return Reason.FACT, refs
    match = any(
        row.number == number and comparison_form(row.holder) == comparison_form(holder)
        for row in verified
    )
    return (Reason.MET if match else Reason.AUTH), tuple(
        sorted(set(refs) | {row.fact_id for row in verified})
    )


def evaluate(facts: CaseFacts, pack: MovementPack | None, at: datetime) -> MovementReport:
    """Apply all applicable checks and retain their source rule and fact citations."""
    if at.utcoffset() is None:
        raise ValueError("evaluation time requires a time zone")
    movement = facts.movement if facts.movement_verified and facts.movement_fact_id else None
    movement_refs = (facts.movement_fact_id,) if facts.movement_fact_id else ()
    checks: list[Check] = []
    computation = None
    rule_version = None
    if movement == Movement.NONE:
        checks.append(Check("movement", Reason.NOT_APPLICABLE, movement_refs))
    elif not facts.upstream_present:
        checks.append(Check("intake", Reason.UPSTREAM, movement_refs))
    elif movement is None:
        checks.append(Check("movement", Reason.MOVEMENT, movement_refs))
    elif pack is None or not pack.valid_from <= at.date() < pack.valid_until:
        checks.append(Check("movement rules", Reason.PACK, movement_refs))
    else:
        rule_version = pack.version
        candidates = [rule for rule in pack.rules if rule.movement == movement]
        if not candidates:
            checks.append(Check("movement rules", Reason.PACK, movement_refs))
        elif len(candidates) > 1:
            checks.extend(
                Check("movement rules", Reason.CONFLICT, movement_refs, row.rule_id)
                for row in sorted(candidates, key=lambda value: value.rule_id)
            )
        elif not _eligible(pack.label, facts.synthetic) or not _eligible(
            candidates[0].label, facts.synthetic
        ):
            checks.append(
                Check("movement rules", Reason.LABEL, movement_refs, candidates[0].rule_id)
            )
        else:
            rule = candidates[0]
            computation, results = _checks(facts, rule)
            checks.extend(
                Check(name, reason, references, rule.rule_id)
                for name, reason, references in results
            )
    reasons: set[Reason] = {item.reason for item in checks if item.reason != Reason.MET}
    if not reasons:
        reasons.add(Reason.MET)
    return MovementReport(
        max(reason.decision for reason in reasons),
        movement,
        at,
        rule_version,
        tuple(checks),
        tuple(sorted(reasons)),
        computation,
        facts.departure
        if movement not in {None, Movement.NONE} and facts.has(FieldKey.DEPARTURE)
        else None,
        facts.arrival
        if movement not in {None, Movement.NONE} and facts.has(FieldKey.ARRIVAL)
        else None,
        facts.synthetic,
    )


def _checks(
    facts: CaseFacts, rule: MovementRule
) -> tuple[GuaranteeCheck | None, list[CheckResult]]:
    checks: list[CheckResult] = []
    for kind in sorted(set(rule.required_documents)):
        refs = tuple(
            sorted({doc.fact_id for doc in facts.documents if doc.verified and doc.kind == kind})
        )
        reason = Reason.MET if refs else Reason.DOCUMENT
        checks.append((f"document {kind.value}", reason, refs))
    for key in sorted(set(rule.required_fields)):
        checks.append(
            (
                f"field {key.value}",
                Reason.MET if facts.has(key) else Reason.DOCUMENT,
                facts.cite(key),
            )
        )

    if rule.permitted_pairs:
        keys = (FieldKey.ORIGIN, FieldKey.DESTINATION)
        if not facts.has(*keys):
            reason = Reason.FACT
        else:
            reason = (
                Reason.MET
                if (facts.origin, facts.destination) in rule.permitted_pairs
                else Reason.PAIR
            )
        checks.append(("office pair", reason, facts.cite(*keys)))
    if rule.permitted_points:
        reason = Reason.FACT
        if facts.has(FieldKey.ROUTE_POINTS):
            reason = (
                Reason.MET
                if set(facts.route_points or ()) <= set(rule.permitted_points)
                else Reason.POINT
            )
        checks.append(("route points", reason, facts.cite(FieldKey.ROUTE_POINTS)))
    if rule.prohibited_goods:
        reason = Reason.FACT
        if facts.has(FieldKey.GOODS) and facts.goods_codes:
            blocked = any(
                span.contains(code)
                for span in rule.prohibited_goods
                for code in facts.goods_codes or ()
            )
            reason = Reason.GOODS if blocked else Reason.MET
        checks.append(("goods range", reason, facts.cite(FieldKey.GOODS)))
    time_refs = tuple(item.fact_id for item in (facts.departure, facts.arrival) if item is not None)
    if rule.time_limit is not None:
        checks.append(
            ("transit duration", _time_check(facts, rule.time_limit, Reason.TIME), time_refs)
        )
    computation = None
    if rule.guarantee is not None:
        computation, guarantee_checks = _guarantee(facts, rule, rule.guarantee)
        checks.extend(guarantee_checks)
    if rule.check_seals:
        seal_refs = facts.cite(
            FieldKey.DOCUMENT_SEALS, FieldKey.CONTAINER_SEALS, FieldKey.CONTAINERS
        )
        checks.append(("seal reconciliation", _seals(facts, rule.reconcile_seal_count), seal_refs))
    if rule.storage_limit is not None:
        checks.append(
            ("bonded period", _time_check(facts, rule.storage_limit, Reason.STORAGE), time_refs)
        )
    if rule.permitted_exits:
        reason = Reason.FACT
        if facts.has(FieldKey.EXIT):
            reason = Reason.MET if facts.planned_exit in rule.permitted_exits else Reason.EXIT
        checks.append(("bonded exit", reason, facts.cite(FieldKey.EXIT)))
    if rule.authorization is not None:
        authorization, auth_refs = _authorization(facts, rule.authorization)
        checks.append(("authorization number", authorization, auth_refs))
    return computation, checks
