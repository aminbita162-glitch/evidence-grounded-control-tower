"""Evaluate credential requirements at explicit clearance and evaluation dates."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Context, Decimal, localcontext
from enum import StrEnum
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from capabilities.f01 import _normalized_name
from kernel.types.decision import DecisionValue
from kernel.types.label import LABELS, is_allow_eligible

type Text = Annotated[str, StringConstraints(min_length=1, max_length=512)]
type Amount = Annotated[Decimal, Field(ge=0, max_digits=24, decimal_places=12)]
type Code = Annotated[str, StringConstraints(pattern=r"^[0-9]{2,12}$")]


class Reason(StrEnum):
    VALID = "K02.OK.ALL_VALID"
    EXPIRING = "K02.OBS.EXPIRING_SOON"
    SHARED = "K02.OBS.QUANTITY_SHARED"
    MISSING = "K02.MISSING.REQUIRED"
    EXPIRED = "K02.EXPIRED.BEFORE_REQUIRED_DATE"
    SCOPE = "K02.SCOPE.GOODS_NOT_COVERED"
    QUANTITY = "K02.SCOPE.QUANTITY_EXCEEDED"
    NOT_ACTIVE = "K02.STATUS.NOT_ACTIVE"
    HOLDER = "K02.HOLDER.MISMATCH"
    AUTHORIZATION = "K02.HOLDER.AUTHORIZATION_INVALID"
    CONFLICT = "K02.RULE.CONFLICT"
    PACK = "K02.ABSTAIN.REQUIREMENTS_UNAVAILABLE"
    DATE = "K02.ABSTAIN.DATE_UNKNOWN"
    FACT = "K02.ABSTAIN.FACT_NOT_VERIFIED"
    UPSTREAM = "K02.ABSTAIN.UPSTREAM"
    LABEL = "K02.ABSTAIN.LABEL_INSUFFICIENT"

    @property
    def decision(self) -> DecisionValue:
        if self in {Reason.VALID, Reason.EXPIRING, Reason.SHARED}:
            return DecisionValue.ALLOW
        if self in {Reason.HOLDER, Reason.AUTHORIZATION, Reason.CONFLICT}:
            return DecisionValue.ESCALATE
        if self in {Reason.PACK, Reason.DATE, Reason.FACT, Reason.UPSTREAM, Reason.LABEL}:
            return DecisionValue.ABSTAIN
        return DecisionValue.HOLD


class Status(StrEnum):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"
    REVOKED = "REVOKED"


class Holder(StrEnum):
    IMPORTER = "IMPORTER"
    DECLARANT = "DECLARANT"


class Basis(StrEnum):
    QUANTITY = "QUANTITY"
    VALUE = "VALUE"


class Record(BaseModel):  # type: ignore[explicit-any]
    model_config = ConfigDict(frozen=True, extra="forbid")


class Need(Record):  # type: ignore[explicit-any]
    amount: Amount
    unit: Text


class Goods(Record):  # type: ignore[explicit-any]
    fact_id: Text
    category: Text
    code: Code | None = None
    quantity: Need | None = None
    value: Need | None = None


class Scope(Record):  # type: ignore[explicit-any]
    categories: tuple[Text, ...] = ()
    prefixes: tuple[Code, ...] = ()
    routes: tuple[Text, ...] = ()
    regimes: tuple[Text, ...] = ()

    def applies(self, good: Goods, route: str, regime: str) -> bool:
        return (
            (not self.categories or good.category in self.categories)
            and (not self.prefixes or good.code is not None and good.code.startswith(self.prefixes))
            and (not self.routes or route in self.routes)
            and (not self.regimes or regime in self.regimes)
        )


class Limit(Record):  # type: ignore[explicit-any]
    basis: Basis
    maximum: Amount
    used: Amount = Decimal(0)
    unit: Text

    def available(self) -> Decimal:
        with localcontext(Context(prec=64)):
            return max(Decimal(0), self.maximum - self.used)


class Credential(Record):  # type: ignore[explicit-any]
    fact_id: Text
    kind: Text
    number: Text
    issuer: Text
    holder: Text
    issued: date
    expires: date
    status: Status
    scope: Scope
    verified: bool
    label: Text = "DERIVED"
    representative: Text | None = None
    limit: Limit | None = None

    @model_validator(mode="after")
    def validate_record(self) -> Self:
        if self.expires < self.issued:
            raise ValueError("credential expiry precedes issue")
        if (self.kind == "AUTHORIZATION") != (self.representative is not None):
            raise ValueError("representation requires an authorization")
        if self.label not in LABELS:
            raise ValueError("invalid credential label")
        return self

    def valid_on(self, clearance: date, evaluation: date) -> bool:
        return (
            self.issued <= min(clearance, evaluation) <= max(clearance, evaluation) <= self.expires
        )

    def eligible(self, *, synthetic: bool) -> bool:
        return self.verified and (
            is_allow_eligible(self.label) or synthetic and self.label == "SYNTHETIC"
        )


class Requirement(Record):  # type: ignore[explicit-any]
    rule_id: Text
    credential_kind: Text
    holder: Holder = Holder.IMPORTER
    when: Scope
    representation: bool = False
    exclusive_slot: Text | None = None
    label: Text

    @model_validator(mode="after")
    def validate_rule(self) -> Self:
        if self.label not in LABELS:
            raise ValueError("invalid requirement label")
        return self


class RequirementPack(Record):  # type: ignore[explicit-any]
    pack_id: Text
    version: Text
    source_id: Text
    label: Text
    valid_from: date
    valid_until: date
    rules: tuple[Requirement, ...]

    @model_validator(mode="after")
    def validate_pack(self) -> Self:
        if self.valid_until <= self.valid_from or self.label not in LABELS:
            raise ValueError("invalid requirement pack interval or label")
        if len({rule.rule_id for rule in self.rules}) != len(self.rules):
            raise ValueError("duplicate requirement rule identifiers")
        return self


class PlannedUse(Record):  # type: ignore[explicit-any]
    tenant_id: Text
    case_id: Text
    credential_fact_id: Text
    amount: Amount
    unit: Text
    open: bool


class CaseFacts(Record):  # type: ignore[explicit-any]
    tenant_id: Text
    case_id: Text
    upstream_present: bool
    importer: Text | None = None
    declarant: Text | None = None
    clearance: date | None = None
    route: Text | None = None
    regime: Text | None = None
    goods: tuple[Goods, ...] = ()
    credentials: tuple[Credential, ...] = ()
    other_needs: tuple[PlannedUse, ...] = ()
    synthetic: bool = False

    @model_validator(mode="after")
    def validate_unique_records(self) -> Self:
        keys = {(row.kind, row.issuer, row.number) for row in self.credentials}
        ids = {row.fact_id for row in self.credentials}
        if len(keys) != len(self.credentials) or len(ids) != len(self.credentials):
            raise ValueError("duplicate credential identity")
        if len({good.fact_id for good in self.goods}) != len(self.goods):
            raise ValueError("duplicate goods reference")
        return self


@dataclass(frozen=True, slots=True)
class Check:
    good_fact_id: str
    rule_ids: tuple[str, ...]
    credential_kind: str
    reasons: tuple[Reason, ...]
    credential_fact_id: str | None = None
    credential_number: str | None = None
    authorization_fact_id: str | None = None
    authorization_number: str | None = None
    issued: date | None = None
    expires: date | None = None
    available: Decimal | None = None
    required: Decimal | None = None
    unit: str | None = None
    competing_cases: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class CredentialReport:
    decision: DecisionValue
    evaluated_at: datetime
    planned_clearance: date | None
    pack_id: str | None
    pack_version: str | None
    checks: tuple[Check, ...]
    reasons: tuple[Reason, ...]
    synthetic: bool

    @property
    def verified_authorizations(self) -> tuple[str, ...]:
        if self.decision != DecisionValue.ALLOW:
            return ()
        return tuple(
            sorted(
                {
                    value
                    for row in self.checks
                    for value in (
                        row.authorization_number,
                        row.credential_number if row.credential_kind == "AUTHORIZATION" else None,
                    )
                    if value and Reason.VALID in row.reasons
                }
            )
        )


def _eligible(label: str, synthetic: bool) -> bool:
    return is_allow_eligible(label) or synthetic and label == "SYNTHETIC"


def _same_holder(left: str, right: str) -> bool:
    normalized = _normalized_name(left)
    return bool(normalized) and normalized == _normalized_name(right)


def _limit_covers(limit: Limit | None, good: Goods) -> bool:
    if limit is None:
        return True
    need = good.quantity if limit.basis == Basis.QUANTITY else good.value
    return need is not None and need.unit == limit.unit and need.amount <= limit.available()


def _authorization(
    credential: Credential,
    decl: str,
    good: Goods,
    facts: CaseFacts,
    days: tuple[date, date],
    route: str,
    regime: str,
) -> tuple[Credential | None, bool]:
    related = [
        auth
        for auth in facts.credentials
        if auth.kind == "AUTHORIZATION"
        and auth.representative is not None
        and _same_holder(auth.holder, credential.holder)
        and _same_holder(auth.representative, decl)
        and not _same_holder(auth.holder, auth.representative)
    ]
    candidates = [
        auth
        for auth in related
        if auth.eligible(synthetic=facts.synthetic)
        and auth.status == Status.ACTIVE
        and auth.valid_on(*days)
        and auth.scope.applies(good, route, regime)
        and _limit_covers(auth.limit, good)
    ]
    return min(candidates, key=lambda row: row.fact_id, default=None), bool(related)


def _check_held(
    matched: Credential,
    authorization: Credential | None,
    rule: Requirement,
    rule_ids: tuple[str, ...],
    good: Goods,
    facts: CaseFacts,
    clearance: date,
    evaluation: date,
    route: str,
    regime: str,
    previous_needs: dict[tuple[str, str], Decimal],
) -> Check:
    reasons = []
    if matched.status != Status.ACTIVE:
        reasons.append(Reason.NOT_ACTIVE)
    if not matched.valid_on(clearance, evaluation):
        reasons.append(Reason.EXPIRED)
    if not matched.scope.applies(good, route, regime):
        reasons.append(Reason.SCOPE)
    available = required = None
    unit = None
    competing: tuple[str, ...] = ()
    limit = matched.limit
    if limit is not None:
        need = good.quantity if limit.basis == Basis.QUANTITY else good.value
        unit = limit.unit
        if need is None or need.unit != limit.unit:
            reasons.append(Reason.FACT)
        else:
            with localcontext(Context(prec=64)):
                assigned = sum(
                    (
                        amount
                        for (credential_id, good_id), amount in previous_needs.items()
                        if credential_id == matched.fact_id and good_id != good.fact_id
                    ),
                    start=Decimal(0),
                )
                available = max(Decimal(0), limit.available() - assigned)
                required = need.amount
                peers = [
                    row
                    for row in facts.other_needs
                    if row.tenant_id == facts.tenant_id
                    and row.case_id != facts.case_id
                    and row.credential_fact_id == matched.fact_id
                    and row.open
                    and row.unit == unit
                ]
                if required > available:
                    reasons.append(Reason.QUANTITY)
                elif required + sum((row.amount for row in peers), start=Decimal(0)) > available:
                    competing = tuple(sorted({row.case_id for row in peers}))
    if not reasons:
        reasons.append(Reason.VALID)
        if matched.expires - clearance <= timedelta(days=30):
            reasons.append(Reason.EXPIRING)
        if competing:
            reasons.append(Reason.SHARED)
    return Check(
        good.fact_id,
        rule_ids,
        rule.credential_kind,
        tuple(reasons),
        matched.fact_id,
        matched.number,
        authorization.fact_id if authorization else None,
        authorization.number if authorization else None,
        matched.issued,
        matched.expires,
        available,
        required,
        unit,
        competing,
    )


def _select(
    rule: Requirement,
    rule_ids: tuple[str, ...],
    good: Goods,
    facts: CaseFacts,
    clearance: date,
    evaluation: date,
    importer: str,
    decl: str,
    route: str,
    regime: str,
    previous_needs: dict[tuple[str, str], Decimal],
) -> Check:
    credentials = sorted(
        (row for row in facts.credentials if row.kind == rule.credential_kind),
        key=lambda row: row.fact_id,
    )
    checks = []
    rejected = set()
    for row in credentials:
        if not row.eligible(synthetic=facts.synthetic):
            rejected.add(Reason.FACT)
            continue
        authorization = None
        required_holder = importer if rule.holder == Holder.IMPORTER else decl
        direct = _same_holder(row.holder, required_holder) and _same_holder(row.holder, decl)
        if not direct:
            if not rule.representation or not _same_holder(row.holder, importer):
                rejected.add(Reason.HOLDER)
                continue
            authorization, related = _authorization(
                row, decl, good, facts, (clearance, evaluation), route, regime
            )
            if authorization is None:
                rejected.add(Reason.AUTHORIZATION if related else Reason.HOLDER)
                continue
        checks.append(
            _check_held(
                row,
                authorization,
                rule,
                rule_ids,
                good,
                facts,
                clearance,
                evaluation,
                route,
                regime,
                previous_needs,
            )
        )
    eligible = [check for check in checks if Reason.VALID in check.reasons]
    if eligible:
        selected = min(
            eligible,
            key=lambda check: (
                check.available is not None,
                -(check.available or Decimal(0)),
                check.credential_fact_id or "",
            ),
        )
        if selected.credential_fact_id is not None and selected.required is not None:
            previous_needs[(selected.credential_fact_id, good.fact_id)] = selected.required
        return selected
    if checks:
        return max(checks, key=lambda check: max(reason.decision for reason in check.reasons))
    return Check(
        good.fact_id, rule_ids, rule.credential_kind, tuple(sorted(rejected or {Reason.MISSING}))
    )


def evaluate(facts: CaseFacts, pack: RequirementPack | None, at: datetime) -> CredentialReport:
    """Check held credentials against the rules and the two required dates."""
    if at.utcoffset() is None:
        raise ValueError("evaluation time requires a time zone")
    day = at.date()
    reasons = set()
    if not facts.upstream_present:
        reasons.add(Reason.UPSTREAM)
    if facts.clearance is None:
        reasons.add(Reason.DATE)
    if pack is None or not pack.valid_from <= day < pack.valid_until:
        reasons.add(Reason.PACK)
    if (
        not facts.importer
        or not facts.declarant
        or not facts.route
        or not facts.regime
        or not facts.goods
    ):
        reasons.add(Reason.FACT)
    if pack is not None and not _eligible(pack.label, facts.synthetic):
        reasons.add(Reason.LABEL)

    checks = []
    importer, decl, route, regime, clearance = (
        facts.importer,
        facts.declarant,
        facts.route,
        facts.regime,
        facts.clearance,
    )
    if (
        not reasons
        and pack is not None
        and importer is not None
        and decl is not None
        and route is not None
        and regime is not None
        and clearance is not None
    ):
        used: dict[tuple[str, str], Decimal] = {}
        for good in sorted(facts.goods, key=lambda row: row.fact_id):
            groups: dict[str, list[Requirement]] = {}
            for rule in sorted(pack.rules, key=lambda row: row.rule_id):
                if rule.when.applies(good, route, regime):
                    slot = rule.exclusive_slot or rule.credential_kind
                    groups.setdefault(slot, []).append(rule)
                elif (
                    good.code is None
                    and rule.when.prefixes
                    and rule.when.model_copy(update={"prefixes": ()}).applies(good, route, regime)
                ):
                    reasons.add(Reason.FACT)
            for group in groups.values():
                representative = group[0]
                rule_ids = tuple(rule.rule_id for rule in group)
                distinct = {
                    (rule.credential_kind, rule.holder, rule.representation) for rule in group
                }
                if len(distinct) > 1:
                    checks.append(
                        Check(
                            good.fact_id,
                            rule_ids,
                            representative.credential_kind,
                            (Reason.CONFLICT,),
                        )
                    )
                elif any(not _eligible(rule.label, facts.synthetic) for rule in group):
                    checks.append(
                        Check(
                            good.fact_id, rule_ids, representative.credential_kind, (Reason.LABEL,)
                        )
                    )
                else:
                    checks.append(
                        _select(
                            representative,
                            rule_ids,
                            good,
                            facts,
                            clearance,
                            day,
                            importer,
                            decl,
                            route,
                            regime,
                            used,
                        )
                    )

    for check in checks:
        reasons.update(check.reasons)
    decision = max((reason.decision for reason in reasons), default=DecisionValue.ALLOW)
    if decision == DecisionValue.ALLOW:
        reasons.add(Reason.VALID)
    else:
        reasons.discard(Reason.VALID)
    return CredentialReport(
        decision,
        at,
        clearance,
        pack.pack_id if pack else None,
        pack.version if pack else None,
        tuple(checks),
        tuple(sorted(reasons)),
        facts.synthetic,
    )
