# RB-07 Freeze and lift

Status: complete. Template: trigger, owner action, steps, verification, ledger record.
All data in the rehearsal is SYNTHETIC.

## Trigger

A suspected incident in one tenant, a key compromise, maintenance that must not see new commands, or an owner decision.

## Owner action

The administrator freezes the tenant; lifting the freeze needs the administrator after the cause is resolved.

## Steps

1. Freeze the tenant with the tenant freeze service (`kernel/tenancy/freeze.py`); every state-changing command of the tenant is refused with the problem code `ctc.tenant.frozen`.
2. Resolve the cause under the matching runbook.
3. Lift the freeze; commands are accepted again.

## Verification

A command while the tenant is frozen is refused with `ctc.tenant.frozen`; the same command after the lift is accepted.

Rehearsal on the demo stack (the docs gate runs this command and compares the output):

```text
$ python -m tools.docs.stack rb-07-freeze-lift
command while frozen: refused (ctc.tenant.frozen)
command after lift: accepted
```

## Ledger record

The freeze and the lift are both recorded on the tenant system chain with the acting principal.
