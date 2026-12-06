# RB-10 Limits and budgets

Status: complete. Template: trigger, owner action, steps, verification, ledger record.
All data in the rehearsal is SYNTHETIC.

## Trigger

A budget breach event, a cost alert, or a planned change of the limits.

## Owner action

The administrator reads the usage report of the case; a change of a limit is an owner decision recorded in `docs/decisions/`.

## Steps

1. Read the per-case limits of the Budget Governor (`kernel/config/__init__.py`, `CaseBudgetConfig`).
2. A case that reaches a limit is stopped with a budget breach naming the limit; it does not continue with a partial result.
3. Resume the case only after the cause is understood; never raise a limit to finish one case.

## Verification

The call after the last allowed one is refused with the name of the limit.

Rehearsal on the demo stack (the docs gate runs this command and compares the output):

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

## Ledger record

The breach is emitted as an event of the Budget Governor and appears in the usage report of the case.
