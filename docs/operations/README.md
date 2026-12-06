# Operations

This document indexes the runbooks and states the operating objectives and limits.
Every runbook follows the template of `risk-management/runbooks/_TEMPLATE.md`:
trigger, owner action, steps, verification and ledger record. Every command written
in the runbooks is run by the docs gate against the demo stack, and its output must
equal the documented output.

## Runbooks

| Id | Runbook | Trigger |
|---|---|---|
| RB-01 | [Start and stop](../runbook/RB-01-start-stop.md) | A planned start of the stack after installation, maintenance or a host restart, or a planned stop before maintenance. |
| RB-02 | [Deployment and rollback](../runbook/RB-02-deployment-rollback.md) | A new image digest is ready for release, or a released image exceeds its error budget or fails its canary. |
| RB-03 | [Key rotation](../runbook/RB-03-key-rotation.md) | The rotation period of the tenant key has passed, a person with key access leaves, or key compromise is suspected (RB-09). |
| RB-04 | [Crypto-erasure](../runbook/RB-04-crypto-erasure.md) | A tenant leaves, a retention period ends, or an erasure request for a tenant is accepted by the owner. |
| RB-05 | [Restore](../runbook/RB-05-restore.md) | Loss or corruption of the database, or the scheduled restore drill. |
| RB-06 | [Exit to a second host](../runbook/RB-06-exit-second-host.md) | The owner decides to move the service to a second host, or the scheduled exit drill. |
| RB-07 | [Freeze and lift](../runbook/RB-07-freeze-lift.md) | A suspected incident in one tenant, a key compromise, maintenance that must not see new commands, or an owner decision. |
| RB-08 | [Canary and objectives](../runbook/RB-08-canary-objectives.md) | The canary schedule (every 300 seconds), a start (RB-01), a release (RB-02) or a restore (RB-05). |
| RB-09 | [Incident checklist](../runbook/RB-09-incident-checklist.md) | Any alert, a missed objective, a failed verification, or a report from a user or reviewer. |
| RB-10 | [Limits and budgets](../runbook/RB-10-limits-budgets.md) | A budget breach event, a cost alert, or a planned change of the limits. |

## Objectives

The service objectives and error budgets are declared as data in `tools/canary/__init__.py`.

| Objective | Target | Window |
|---|---|---|
| availability | 0.999 | 28 days |
| latency at the 99th percentile | 0.5 seconds | 7 days |
| canary pass rate | 1.0 | 1 hour |

| Error budget | Budget | Window |
|---|---|---|
| api_errors | 0.001 | 28 days |
| canary_failures | 0.0 | 1 hour |

The canary runs every 300 seconds (RB-08).

## Limits and budgets

Per-case limits are the defaults of `CaseBudgetConfig` in `kernel/config/__init__.py`;
RB-10 prints them from the running code:

```text
$ python -m tools.docs.stack rb-10-limits-budgets
default model calls per case: 20
default tokens per case: 60000
default wall time per case in seconds: 120
default tool calls per case: 50
default workflow steps per case: 200
model calls allowed by the rehearsal budget: 3
fourth model call: refused (max_model_calls)
```

## Drills

The restore drill against PostgreSQL 18 runs in the `restore` gate and the image checks
run in the `image` gate on every phase run. The rehearsals in the runbooks use the
in-process demo stack so that the docs gate can run them on every change.
