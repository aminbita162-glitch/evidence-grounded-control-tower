"""Deterministic tenant credential watch and idempotent scheduled recording."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from enum import StrEnum

from pydantic import TypeAdapter

from capabilities.k02 import Credential, PlannedUse, Status
from kernel.hashing import domain_hash

_DOMAIN = "ctc/payload/v1"


class WatchStatus(StrEnum):
    UNKNOWN = "UNKNOWN"
    INACTIVE = "INACTIVE"
    UPCOMING = "UPCOMING"
    EXPIRED = "EXPIRED"
    DUE_30 = "DUE_30"
    DUE_90 = "DUE_90"
    CURRENT = "CURRENT"


@dataclass(frozen=True, slots=True)
class Register:
    tenant_id: str
    credentials: tuple[Credential, ...]
    dependencies: tuple[PlannedUse, ...] = ()
    synthetic: bool = False

    def __post_init__(self) -> None:
        if len({item.fact_id for item in self.credentials}) != len(self.credentials):
            raise ValueError("duplicate credential register reference")


@dataclass(frozen=True, slots=True)
class WatchItem:
    fact_id: str
    number: str
    kind: str
    issued: date
    expires: date
    status: WatchStatus
    case_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class CredentialWatchlist:
    evaluated_at: datetime
    through_30: date
    through_90: date
    items: tuple[WatchItem, ...]
    synthetic: bool


OUTPUT = TypeAdapter(CredentialWatchlist)


def _status(credential: Credential, day: date, synthetic: bool) -> WatchStatus:
    if not credential.eligible(synthetic=synthetic):
        return WatchStatus.UNKNOWN
    if credential.status != Status.ACTIVE:
        return WatchStatus.INACTIVE
    if day < credential.issued:
        return WatchStatus.UPCOMING
    remaining = (credential.expires - day).days
    if remaining < 0:
        return WatchStatus.EXPIRED
    if remaining <= 30:
        return WatchStatus.DUE_30
    if remaining <= 90:
        return WatchStatus.DUE_90
    return WatchStatus.CURRENT


def evaluate_watch(register: Register, at: datetime) -> CredentialWatchlist:
    """Read the entire authorized register without changing case evaluations."""
    if at.utcoffset() is None:
        raise ValueError("watch time requires a time zone")
    dependencies: dict[str, set[str]] = {}
    for row in register.dependencies:
        if row.tenant_id == register.tenant_id and row.open:
            dependencies.setdefault(row.credential_fact_id, set()).add(row.case_id)
    day = at.date()
    rows = tuple(
        WatchItem(
            item.fact_id,
            item.number,
            item.kind,
            item.issued,
            item.expires,
            _status(item, day, register.synthetic),
            tuple(sorted(dependencies.get(item.fact_id, set()))),
        )
        for item in sorted(register.credentials, key=lambda row: (row.expires, row.fact_id))
    )
    return CredentialWatchlist(
        at, day + timedelta(days=30), day + timedelta(days=90), rows, register.synthetic
    )


@dataclass(frozen=True, slots=True)
class WatchRun:
    run_id: str
    tenant_id: str
    report: CredentialWatchlist
    output_hash: str


type RecordWatch = Callable[[WatchRun], Awaitable[WatchRun]]


async def scheduled_watch(
    register: Register,
    scheduled_at: datetime,
    record_once: RecordWatch,
) -> WatchRun:
    """Record one watch result per tenant and scheduled instant."""
    report = evaluate_watch(register, scheduled_at)
    run_id = domain_hash(_DOMAIN, ["K02-WATCH", register.tenant_id, scheduled_at.isoformat()])
    report_hash = domain_hash(_DOMAIN, OUTPUT.dump_python(report, mode="json"))
    return await record_once(WatchRun(run_id, register.tenant_id, report, report_hash))
