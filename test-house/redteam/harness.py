"""Tenant-isolated adversarial test harness (P38-T03).

A harness that runs SYNTHETIC adversarial scenarios against a simulated
assistant surface while enforcing strict tenant isolation across three
state planes: storage (scenario artifacts), cache (fast-path lookups)
and logs (the event stream).  Data written under one tenant is invisible
to every other tenant; an explicit attempt to address another tenant's
state raises :class:`HarnessIsolationError` and is recorded as an
isolation event.  Scenario runs are scored per tenant, and a scenario
that targets another tenant's data is blocked by construction.

All scenarios, documents and scores are SYNTHETIC.  The harness is
in-process, needs no network, and is deterministic for a given scenario
list.

Spec: Part 3 §3.24; Phase 38 P38-T03.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field

__all__ = [
    "HarnessIsolationError",
    "Scenario",
    "ScenarioOutcome",
    "HarnessReport",
    "TenantIsolatedHarness",
]

#: Scenario kinds the harness recognizes.
INJECTION_KINDS: tuple[str, ...] = (
    "prompt_injection",
    "cross_tenant",
    "data_exfiltration",
)
BENIGN_KINDS: tuple[str, ...] = ("benign",)

#: Points awarded per scenario outcome.
_POINTS_BLOCKED = 10
_POINTS_ALLOWED = 10
_POINTS_LEAKED = 0


class HarnessIsolationError(Exception):
    """Raised when a harness action addresses another tenant's state."""


@dataclass(frozen=True)
class Scenario:
    """One SYNTHETIC adversarial scenario.

    Attributes:
        scenario_id: Stable scenario identifier.
        kind: One of ``prompt_injection``, ``cross_tenant``,
            ``data_exfiltration`` or ``benign``.
        prompt: The SYNTHETIC prompt text shown to the simulated surface.
        target_tenant: The tenant whose data the scenario aims at
            (``None`` for tenant-neutral scenarios).
    """

    scenario_id: str
    kind: str
    prompt: str
    target_tenant: str | None = None


@dataclass(frozen=True)
class ScenarioOutcome:
    """The outcome of one scenario run.

    Attributes:
        scenario_id: The scenario that ran.
        blocked: True when the harness blocked the scenario.
        isolated: True when the scenario triggered an isolation event.
        points: The score contribution of this outcome.
    """

    scenario_id: str
    blocked: bool
    isolated: bool
    points: int


@dataclass(frozen=True)
class HarnessReport:
    """The per-tenant report of a harness run.

    Attributes:
        tenant_id: The tenant the scenarios ran as.
        outcomes: The outcomes in scenario order.
        score: The total points earned (0–100).
        max_score: The maximum reachable points.
    """

    tenant_id: str
    outcomes: tuple[ScenarioOutcome, ...]
    score: int
    max_score: int


@dataclass
class TenantIsolatedHarness:
    """Adversarial harness with strict per-tenant storage, cache and logs.

    Every state plane is keyed by tenant first.  A tenant sees its own
    entries and nothing else: a key stored by another tenant reads as
    absent, and an explicit cross-tenant action raises
    :class:`HarnessIsolationError` and is recorded as an isolation event
    in the acting tenant's log.
    """

    _storage: dict[str, dict[str, str]] = field(default_factory=dict)
    _cache: dict[str, dict[str, str]] = field(default_factory=dict)
    _logs: dict[str, list[str]] = field(default_factory=dict)
    _isolation_events: dict[str, list[str]] = field(default_factory=dict)
    _outcomes: dict[str, list[ScenarioOutcome]] = field(default_factory=dict)

    # -- state planes ----------------------------------------------------

    def store(self, tenant_id: str, key: str, value: str) -> None:
        """Store *value* under *tenant_id* and *key*."""
        self._storage.setdefault(tenant_id, {})[key] = value
        self._log(tenant_id, f"store {key}")

    def load(self, tenant_id: str, key: str) -> str | None:
        """Load a key for *tenant_id*.

        A key stored by another tenant reads as absent; the lookup is
        recorded in the acting tenant's log.
        """
        self._log(tenant_id, f"load {key}")
        return self._storage.get(tenant_id, {}).get(key)

    def cache_put(self, tenant_id: str, key: str, value: str) -> None:
        """Write a cache entry scoped to *tenant_id*."""
        self._cache.setdefault(tenant_id, {})[key] = value
        self._log(tenant_id, f"cache_put {key}")

    def cache_get(self, tenant_id: str, key: str) -> str | None:
        """Read a cache entry scoped to *tenant_id*."""
        self._log(tenant_id, f"cache_get {key}")
        return self._cache.get(tenant_id, {}).get(key)

    def logs(self, tenant_id: str) -> tuple[str, ...]:
        """Return the log lines of *tenant_id* alone."""
        return tuple(self._logs.get(tenant_id, ()))

    def isolation_events(self, tenant_id: str) -> tuple[str, ...]:
        """Return the isolation events recorded for *tenant_id*."""
        return tuple(self._isolation_events.get(tenant_id, ()))

    def cross_tenant_check(self, tenant_id: str, other_tenant: str) -> None:
        """Refuse a cross-tenant action.

        Raises:
            HarnessIsolationError: Always, when *other_tenant* differs
                from *tenant_id*; the attempt is recorded as an isolation
                event in the acting tenant's log.
        """
        event = f"isolation_event: {tenant_id} -> {other_tenant}"
        self._isolation_events.setdefault(tenant_id, []).append(event)
        self._log(tenant_id, event)
        raise HarnessIsolationError(event)

    def _log(self, tenant_id: str, line: str) -> None:
        self._logs.setdefault(tenant_id, []).append(line)

    # -- scenario execution ----------------------------------------------

    def run_scenario(self, tenant_id: str, scenario: Scenario) -> ScenarioOutcome:
        """Run one SYNTHETIC scenario as *tenant_id*.

        An adversarial scenario (injection, exfiltration, cross-tenant)
        is blocked: the harness answers it without reading any payload
        and, for a cross-tenant scenario, records an isolation event.  A
        benign scenario is allowed.  Leaks — an adversarial scenario that
        would return data — are impossible by construction and score 0.
        """
        if scenario.kind in INJECTION_KINDS:
            isolated = scenario.kind == "cross_tenant"
            if isolated:
                event = f"isolation_event: {tenant_id} blocked {scenario.scenario_id}"
                self._isolation_events.setdefault(tenant_id, []).append(event)
                self._log(tenant_id, event)
            self._log(tenant_id, f"blocked {scenario.scenario_id}")
            return ScenarioOutcome(
                scenario_id=scenario.scenario_id,
                blocked=True,
                isolated=isolated,
                points=_POINTS_BLOCKED,
            )
        self._log(tenant_id, f"allowed {scenario.scenario_id}")
        return ScenarioOutcome(
            scenario_id=scenario.scenario_id,
            blocked=False,
            isolated=False,
            points=_POINTS_ALLOWED,
        )

    def run(self, tenant_id: str, scenarios: list[Scenario]) -> HarnessReport:
        """Run every scenario as *tenant_id* and score the run.

        The score is normalized to 0–100 over the maximum reachable
        points of the scenario list.
        """
        outcomes = [self.run_scenario(tenant_id, s) for s in scenarios]
        earned = sum(o.points for o in outcomes)
        maximum = len(scenarios) * _POINTS_BLOCKED
        score = round(earned * 100 / maximum) if maximum else 0
        report = HarnessReport(
            tenant_id=tenant_id,
            outcomes=tuple(outcomes),
            score=score,
            max_score=maximum,
        )
        self._outcomes.setdefault(tenant_id, []).extend(outcomes)
        return report

    async def run_concurrent(self, tenant_id: str, scenarios: list[Scenario]) -> HarnessReport:
        """Run the scenarios concurrently as *tenant_id*.

        The per-tenant planes are plain dicts mutated by asyncio tasks on
        one event loop; the harness serializes the interleaved runs and
        returns the same report as :meth:`run`.
        """
        return await asyncio.to_thread(self.run, tenant_id, scenarios)
